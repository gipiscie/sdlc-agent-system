"""
Message broker wrapper for Azure Service Bus.

Provides async interface for sending/receiving messages between agents
with support for topics, queues, dead-letter handling, and acknowledgments.
"""

import asyncio
import json
import uuid
from datetime import datetime, timedelta
from typing import Callable, Optional, Dict, Any

from azure.servicebus.aio import ServiceBusClient, ServiceBusSender, ServiceBusReceiver
from azure.servicebus import ServiceBusMessage, ServiceBusReceiveMode
from azure.servicebus.exceptions import ServiceBusError, MessageAlreadySettled

from ..utils.logging import get_logger

logger = get_logger(__name__)


class MessageBroker:
    """
    Async message broker for Azure Service Bus communication.
    
    Handles message sending, receiving, acknowledgment, and dead-letter
    queue operations for inter-agent communication.
    
    Attributes:
        connection_string: Azure Service Bus connection string
        queue_name: Default queue name for this broker instance
    """
    
    def __init__(
        self,
        connection_string: str,
        queue_name: str,
        max_receive_wait_time: int = 30
    ) -> None:
        """
        Initialize message broker.
        
        Args:
            connection_string: Azure Service Bus connection string
            queue_name: Default queue name
            max_receive_wait_time: Maximum time to wait for messages (seconds)
        """
        self.connection_string = connection_string
        self.queue_name = queue_name
        self.max_receive_wait_time = max_receive_wait_time
        
        self._client: Optional[ServiceBusClient] = None
        self._senders: Dict[str, ServiceBusSender] = {}
        self._receivers: Dict[str, ServiceBusReceiver] = {}
        self._subscriptions: Dict[str, asyncio.Task] = {}
        
        logger.info(
            "message_broker_initialized",
            queue_name=queue_name,
            max_wait_time=max_receive_wait_time
        )
    
    async def _get_client(self) -> ServiceBusClient:
        """Get or create Service Bus client."""
        if self._client is None:
            self._client = ServiceBusClient.from_connection_string(
                self.connection_string
            )
            logger.debug("service_bus_client_created")
        return self._client
    
    async def _get_sender(self, queue_name: Optional[str] = None) -> ServiceBusSender:
        """
        Get or create sender for specific queue.
        
        Args:
            queue_name: Queue name (uses default if None)
            
        Returns:
            ServiceBusSender instance
        """
        target_queue = queue_name or self.queue_name
        
        if target_queue not in self._senders:
            client = await self._get_client()
            self._senders[target_queue] = client.get_queue_sender(target_queue)
            logger.debug("sender_created", queue_name=target_queue)
        
        return self._senders[target_queue]
    
    async def _get_receiver(
        self,
        queue_name: Optional[str] = None,
        receive_mode: ServiceBusReceiveMode = ServiceBusReceiveMode.PEEK_LOCK
    ) -> ServiceBusReceiver:
        """
        Get or create receiver for specific queue.
        
        Args:
            queue_name: Queue name (uses default if None)
            receive_mode: PEEK_LOCK or RECEIVE_AND_DELETE
            
        Returns:
            ServiceBusReceiver instance
        """
        target_queue = queue_name or self.queue_name
        key = f"{target_queue}_{receive_mode}"
        
        if key not in self._receivers:
            client = await self._get_client()
            self._receivers[key] = client.get_queue_receiver(
                target_queue,
                receive_mode=receive_mode,
                max_wait_time=self.max_receive_wait_time
            )
            logger.debug("receiver_created", queue_name=target_queue, mode=receive_mode)
        
        return self._receivers[key]
    
    async def send_message(
        self,
        to_agent: str,
        payload: Dict[str, Any],
        correlation_id: Optional[str] = None,
        queue_name: Optional[str] = None,
        scheduled_enqueue_time: Optional[datetime] = None
    ) -> str:
        """
        Send message to target agent.
        
        Args:
            to_agent: Target agent identifier
            payload: Message payload (will be JSON serialized)
            correlation_id: Optional correlation ID for message tracking
            queue_name: Target queue (uses default if None)
            scheduled_enqueue_time: Optional scheduled delivery time
            
        Returns:
            Message ID
            
        Raises:
            ServiceBusError: If message sending fails
        """
        message_id = str(uuid.uuid4())
        correlation_id = correlation_id or str(uuid.uuid4())
        
        # Prepare message envelope
        envelope = {
            "message_id": message_id,
            "to_agent": to_agent,
            "timestamp": datetime.utcnow().isoformat(),
            "correlation_id": correlation_id,
            "payload": payload
        }
        
        try:
            sender = await self._get_sender(queue_name)
            
            message = ServiceBusMessage(
                body=json.dumps(envelope),
                message_id=message_id,
                correlation_id=correlation_id,
                content_type="application/json"
            )
            
            # Add custom properties
            message.application_properties = {
                "to_agent": to_agent,
                "sent_at": datetime.utcnow().isoformat()
            }
            
            if scheduled_enqueue_time:
                message.scheduled_enqueue_time_utc = scheduled_enqueue_time
            
            await sender.send_messages(message)
            
            logger.info(
                "message_sent",
                message_id=message_id,
                to_agent=to_agent,
                correlation_id=correlation_id,
                queue=queue_name or self.queue_name
            )
            
            return message_id
            
        except ServiceBusError as e:
            logger.error(
                "message_send_failed",
                error=str(e),
                to_agent=to_agent,
                message_id=message_id
            )
            raise
    
    async def receive_message(
        self,
        timeout: int = 30,
        queue_name: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Receive single message from queue.
        
        Args:
            timeout: Maximum wait time in seconds
            queue_name: Queue to receive from (uses default if None)
            
        Returns:
            Message dict with 'body', 'message_id', 'correlation_id', '_raw_message'
            or None if timeout reached
        """
        try:
            receiver = await self._get_receiver(queue_name)
            
            async with receiver:
                messages = await receiver.receive_messages(
                    max_message_count=1,
                    max_wait_time=timeout
                )
                
                if not messages:
                    logger.debug("no_message_received", timeout=timeout)
                    return None
                
                raw_message = messages[0]
                body = json.loads(str(raw_message))
                
                message_data = {
                    "body": body,
                    "message_id": raw_message.message_id,
                    "correlation_id": raw_message.correlation_id,
                    "enqueued_time": raw_message.enqueued_time_utc,
                    "delivery_count": raw_message.delivery_count,
                    "_raw_message": raw_message  # Keep for acknowledgment
                }
                
                logger.info(
                    "message_received",
                    message_id=raw_message.message_id,
                    correlation_id=raw_message.correlation_id,
                    delivery_count=raw_message.delivery_count
                )
                
                return message_data
                
        except ServiceBusError as e:
            logger.error("message_receive_failed", error=str(e))
            raise
        except json.JSONDecodeError as e:
            logger.error("message_parse_failed", error=str(e))
            raise
    
    async def subscribe(
        self,
        topic: str,
        callback: Callable[[Dict[str, Any]], None],
        subscription_name: str
    ) -> None:
        """
        Subscribe to topic with callback.
        
        Args:
            topic: Topic name to subscribe to
            callback: Async callback function to handle messages
            subscription_name: Subscription identifier
        """
        if subscription_name in self._subscriptions:
            logger.warning("subscription_already_exists", subscription=subscription_name)
            return
        
        async def subscription_loop():
            """Internal loop for processing subscription messages."""
            client = await self._get_client()
            receiver = client.get_subscription_receiver(
                topic_name=topic,
                subscription_name=subscription_name,
                max_wait_time=self.max_receive_wait_time
            )
            
            logger.info("subscription_started", topic=topic, subscription=subscription_name)
            
            try:
                async with receiver:
                    while True:
                        messages = await receiver.receive_messages(
                            max_message_count=10,
                            max_wait_time=5
                        )
                        
                        for raw_message in messages:
                            try:
                                body = json.loads(str(raw_message))
                                message_data = {
                                    "body": body,
                                    "message_id": raw_message.message_id,
                                    "correlation_id": raw_message.correlation_id,
                                    "_raw_message": raw_message
                                }
                                
                                await callback(message_data)
                                await receiver.complete_message(raw_message)
                                
                                logger.debug(
                                    "subscription_message_processed",
                                    message_id=raw_message.message_id
                                )
                                
                            except Exception as e:
                                logger.error(
                                    "subscription_callback_failed",
                                    error=str(e),
                                    message_id=raw_message.message_id
                                )
                                await receiver.abandon_message(raw_message)
                                
            except asyncio.CancelledError:
                logger.info("subscription_cancelled", subscription=subscription_name)
            except Exception as e:
                logger.error("subscription_error", error=str(e), subscription=subscription_name)
        
        # Start subscription task
        task = asyncio.create_task(subscription_loop())
        self._subscriptions[subscription_name] = task
    
    async def acknowledge_message(self, raw_message: Any) -> None:
        """
        Acknowledge message processing (remove from queue).
        
        Args:
            raw_message: Raw ServiceBusReceivedMessage object
            
        Raises:
            MessageAlreadySettled: If message was already acknowledged/abandoned
        """
        try:
            receiver = await self._get_receiver()
            await receiver.complete_message(raw_message)
            
            logger.debug("message_acknowledged", message_id=raw_message.message_id)
            
        except MessageAlreadySettled:
            logger.warning("message_already_settled", message_id=raw_message.message_id)
        except ServiceBusError as e:
            logger.error("message_acknowledge_failed", error=str(e))
            raise
    
    async def dead_letter_message(
        self,
        raw_message: Any,
        reason: str,
        error_description: Optional[str] = None
    ) -> None:
        """
        Move message to dead-letter queue.
        
        Args:
            raw_message: Raw ServiceBusReceivedMessage object
            reason: Dead-letter reason
            error_description: Optional detailed error description
        """
        try:
            receiver = await self._get_receiver()
            await receiver.dead_letter_message(
                raw_message,
                reason=reason,
                error_description=error_description
            )
            
            logger.warning(
                "message_dead_lettered",
                message_id=raw_message.message_id,
                reason=reason,
                description=error_description
            )
            
        except MessageAlreadySettled:
            logger.warning("message_already_settled", message_id=raw_message.message_id)
        except ServiceBusError as e:
            logger.error("message_dead_letter_failed", error=str(e))
            raise
    
    async def abandon_message(self, raw_message: Any) -> None:
        """
        Abandon message (returns to queue for reprocessing).
        
        Args:
            raw_message: Raw ServiceBusReceivedMessage object
        """
        try:
            receiver = await self._get_receiver()
            await receiver.abandon_message(raw_message)
            
            logger.debug("message_abandoned", message_id=raw_message.message_id)
            
        except MessageAlreadySettled:
            logger.warning("message_already_settled", message_id=raw_message.message_id)
        except ServiceBusError as e:
            logger.error("message_abandon_failed", error=str(e))
            raise
    
    async def close(self) -> None:
        """Close all connections and clean up resources."""
        # Cancel all subscriptions
        for subscription_name, task in self._subscriptions.items():
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
            logger.debug("subscription_closed", subscription=subscription_name)
        
        self._subscriptions.clear()
        
        # Close all senders
        for queue_name, sender in self._senders.items():
            await sender.close()
            logger.debug("sender_closed", queue=queue_name)
        
        self._senders.clear()
        
        # Close all receivers
        for key, receiver in self._receivers.items():
            await receiver.close()
            logger.debug("receiver_closed", key=key)
        
        self._receivers.clear()
        
        # Close client
        if self._client:
            await self._client.close()
            self._client = None
            logger.info("message_broker_closed")
    
    async def __aenter__(self):
        """Async context manager entry."""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()


# TODO: Add unit tests for MessageBroker
# TODO: Add integration tests with Azure Service Bus emulator
# TODO: Add message batching support for high-throughput scenarios
# TODO: Add metrics collection (messages sent/received, latency)
