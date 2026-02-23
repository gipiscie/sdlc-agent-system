"""
Error handling patterns for resilient agent communication.

Implements retry logic, circuit breaker pattern, and error escalation
for robust distributed system operation.
"""

import asyncio
import time
from datetime import datetime, timedelta
from enum import Enum
from typing import Callable, Optional, Any, Dict
from functools import wraps

from ..utils.logging import get_logger

logger = get_logger(__name__)


class ErrorSeverity(str, Enum):
    """Error severity levels."""
    P0 = "P0"  # Critical - immediate escalation
    P1 = "P1"  # High - escalate after 1 retry
    P2 = "P2"  # Medium - escalate after 3 retries
    P3 = "P3"  # Low - escalate after 5 retries


class CircuitBreakerState(str, Enum):
    """Circuit breaker states."""
    CLOSED = "CLOSED"      # Normal operation
    OPEN = "OPEN"          # Failing, reject requests
    HALF_OPEN = "HALF_OPEN"  # Testing recovery


class RetryPolicy:
    """
    Retry policy with exponential backoff.
    
    Implements configurable retry logic with exponential backoff,
    jitter, and maximum retry limits.
    
    Attributes:
        max_retries: Maximum number of retry attempts
        base_delay: Base delay in seconds
        max_delay: Maximum delay cap in seconds
        backoff_factor: Exponential backoff multiplier
        jitter: Whether to add random jitter
    """
    
    def __init__(
        self,
        max_retries: int = 3,
        base_delay: float = 5.0,
        max_delay: float = 300.0,
        backoff_factor: float = 2.0,
        jitter: bool = True
    ) -> None:
        """
        Initialize retry policy.
        
        Args:
            max_retries: Maximum retry attempts
            base_delay: Base delay in seconds
            max_delay: Maximum delay cap in seconds
            backoff_factor: Exponential backoff multiplier
            jitter: Add random jitter to delay
        """
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.backoff_factor = backoff_factor
        self.jitter = jitter
        
        logger.info(
            "retry_policy_initialized",
            max_retries=max_retries,
            base_delay=base_delay,
            max_delay=max_delay
        )
    
    def calculate_delay(self, retry_count: int) -> float:
        """
        Calculate delay for given retry count.
        
        Args:
            retry_count: Current retry attempt number (0-indexed)
            
        Returns:
            Delay in seconds
        """
        # Exponential backoff: base_delay * (backoff_factor ^ retry_count)
        delay = min(self.base_delay * (self.backoff_factor ** retry_count), self.max_delay)
        
        # Add jitter (±25%)
        if self.jitter:
            import random
            jitter_range = delay * 0.25
            delay += random.uniform(-jitter_range, jitter_range)
        
        return max(0, delay)
    
    async def execute(
        self,
        func: Callable,
        *args,
        retryable_exceptions: tuple = (Exception,),
        **kwargs
    ) -> Any:
        """
        Execute function with retry logic.
        
        Args:
            func: Async function to execute
            *args: Function positional arguments
            retryable_exceptions: Tuple of exceptions to retry on
            **kwargs: Function keyword arguments
            
        Returns:
            Function result
            
        Raises:
            Exception: If all retries exhausted
        """
        last_exception = None
        
        for retry_count in range(self.max_retries + 1):
            try:
                if retry_count > 0:
                    logger.info(
                        "retry_attempt",
                        retry_count=retry_count,
                        max_retries=self.max_retries,
                        function=func.__name__
                    )
                
                # Execute function
                if asyncio.iscoroutinefunction(func):
                    result = await func(*args, **kwargs)
                else:
                    result = func(*args, **kwargs)
                
                if retry_count > 0:
                    logger.info(
                        "retry_succeeded",
                        retry_count=retry_count,
                        function=func.__name__
                    )
                
                return result
                
            except retryable_exceptions as e:
                last_exception = e
                
                if retry_count < self.max_retries:
                    delay = self.calculate_delay(retry_count)
                    
                    logger.warning(
                        "retry_scheduled",
                        retry_count=retry_count,
                        delay_seconds=delay,
                        error=str(e),
                        function=func.__name__
                    )
                    
                    await asyncio.sleep(delay)
                else:
                    logger.error(
                        "retry_exhausted",
                        max_retries=self.max_retries,
                        error=str(e),
                        function=func.__name__
                    )
        
        # All retries exhausted
        raise last_exception
    
    def __call__(self, retryable_exceptions: tuple = (Exception,)):
        """
        Decorator for automatic retry.
        
        Usage:
            @retry_policy(retryable_exceptions=(TimeoutError, ConnectionError))
            async def my_function():
                ...
        """
        def decorator(func: Callable):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                return await self.execute(
                    func,
                    *args,
                    retryable_exceptions=retryable_exceptions,
                    **kwargs
                )
            return wrapper
        return decorator


class CircuitBreaker:
    """
    Circuit breaker pattern implementation.
    
    Prevents cascading failures by temporarily blocking requests
    to failing services. Implements three states: CLOSED (normal),
    OPEN (failing), and HALF_OPEN (testing recovery).
    
    Attributes:
        failure_threshold: Number of failures to open circuit
        timeout: Time to wait before half-open attempt (seconds)
        half_open_attempts: Number of successful attempts to close circuit
    """
    
    def __init__(
        self,
        failure_threshold: int = 5,
        timeout: float = 30.0,
        half_open_attempts: int = 1
    ) -> None:
        """
        Initialize circuit breaker.
        
        Args:
            failure_threshold: Failures before opening circuit
            timeout: Timeout before half-open attempt (seconds)
            half_open_attempts: Successes needed to close circuit
        """
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.half_open_attempts = half_open_attempts
        
        self._state = CircuitBreakerState.CLOSED
        self._failure_count = 0
        self._success_count = 0
        self._last_failure_time: Optional[datetime] = None
        self._lock = asyncio.Lock()
        
        logger.info(
            "circuit_breaker_initialized",
            failure_threshold=failure_threshold,
            timeout=timeout
        )
    
    @property
    def state(self) -> CircuitBreakerState:
        """Get current circuit breaker state."""
        return self._state
    
    async def call(self, func: Callable, *args, **kwargs) -> Any:
        """
        Execute function through circuit breaker.
        
        Args:
            func: Async function to execute
            *args: Function arguments
            **kwargs: Function keyword arguments
            
        Returns:
            Function result
            
        Raises:
            Exception: If circuit is open or function fails
        """
        async with self._lock:
            # Check if we should attempt half-open
            if self._state == CircuitBreakerState.OPEN:
                if self._should_attempt_reset():
                    logger.info("circuit_breaker_half_open")
                    self._state = CircuitBreakerState.HALF_OPEN
                    self._success_count = 0
                else:
                    logger.warning("circuit_breaker_open_rejected")
                    raise Exception("Circuit breaker is OPEN")
        
        try:
            # Execute function
            if asyncio.iscoroutinefunction(func):
                result = await func(*args, **kwargs)
            else:
                result = func(*args, **kwargs)
            
            await self._on_success()
            return result
            
        except Exception as e:
            await self._on_failure()
            raise
    
    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to attempt reset."""
        if self._last_failure_time is None:
            return True
        
        elapsed = (datetime.utcnow() - self._last_failure_time).total_seconds()
        return elapsed >= self.timeout
    
    async def _on_success(self) -> None:
        """Handle successful execution."""
        async with self._lock:
            self._failure_count = 0
            
            if self._state == CircuitBreakerState.HALF_OPEN:
                self._success_count += 1
                
                if self._success_count >= self.half_open_attempts:
                    logger.info("circuit_breaker_closed")
                    self._state = CircuitBreakerState.CLOSED
                    self._success_count = 0
    
    async def _on_failure(self) -> None:
        """Handle failed execution."""
        async with self._lock:
            self._failure_count += 1
            self._last_failure_time = datetime.utcnow()
            
            if self._state == CircuitBreakerState.HALF_OPEN:
                logger.warning("circuit_breaker_opened_after_half_open_failure")
                self._state = CircuitBreakerState.OPEN
                self._success_count = 0
            
            elif self._failure_count >= self.failure_threshold:
                logger.error(
                    "circuit_breaker_opened",
                    failure_count=self._failure_count,
                    threshold=self.failure_threshold
                )
                self._state = CircuitBreakerState.OPEN
    
    def __call__(self, func: Callable):
        """
        Decorator for automatic circuit breaker.
        
        Usage:
            @circuit_breaker
            async def my_function():
                ...
        """
        @wraps(func)
        async def wrapper(*args, **kwargs):
            return await self.call(func, *args, **kwargs)
        return wrapper
    
    async def reset(self) -> None:
        """Manually reset circuit breaker."""
        async with self._lock:
            logger.info("circuit_breaker_manually_reset")
            self._state = CircuitBreakerState.CLOSED
            self._failure_count = 0
            self._success_count = 0
            self._last_failure_time = None


class ErrorEscalator:
    """
    Error escalation manager.
    
    Classifies errors by severity and determines when to escalate
    to human operators or orchestrator.
    """
    
    # Error classification rules
    CRITICAL_KEYWORDS = [
        "fatal", "critical", "security", "corrupt", "data loss",
        "authentication", "authorization", "invalid credentials"
    ]
    
    HIGH_KEYWORDS = [
        "timeout", "connection", "network", "unavailable",
        "rate limit", "quota exceeded"
    ]
    
    MEDIUM_KEYWORDS = [
        "validation", "parse", "format", "schema",
        "missing", "not found"
    ]
    
    def __init__(
        self,
        escalation_callback: Optional[Callable] = None
    ) -> None:
        """
        Initialize error escalator.
        
        Args:
            escalation_callback: Optional async callback for escalations
        """
        self.escalation_callback = escalation_callback
        logger.info("error_escalator_initialized")
    
    def classify_error(
        self,
        error: Exception,
        context: Optional[Dict[str, Any]] = None
    ) -> ErrorSeverity:
        """
        Classify error by severity.
        
        Args:
            error: Exception to classify
            context: Optional error context
            
        Returns:
            ErrorSeverity level
        """
        error_msg = str(error).lower()
        error_type = type(error).__name__.lower()
        
        # Check for critical errors
        if any(keyword in error_msg for keyword in self.CRITICAL_KEYWORDS):
            severity = ErrorSeverity.P0
        # Check for high severity
        elif any(keyword in error_msg for keyword in self.HIGH_KEYWORDS):
            severity = ErrorSeverity.P1
        # Check for medium severity
        elif any(keyword in error_msg for keyword in self.MEDIUM_KEYWORDS):
            severity = ErrorSeverity.P2
        # Default to low severity
        else:
            severity = ErrorSeverity.P3
        
        logger.info(
            "error_classified",
            error_type=error_type,
            severity=severity.value,
            error_message=str(error)
        )
        
        return severity
    
    def should_escalate(
        self,
        severity: ErrorSeverity,
        retry_count: int
    ) -> bool:
        """
        Determine if error should be escalated.
        
        Args:
            severity: Error severity level
            retry_count: Number of retries attempted
            
        Returns:
            True if should escalate
        """
        # Escalation thresholds by severity
        thresholds = {
            ErrorSeverity.P0: 0,  # Immediate escalation
            ErrorSeverity.P1: 1,  # After 1 retry
            ErrorSeverity.P2: 3,  # After 3 retries
            ErrorSeverity.P3: 5,  # After 5 retries
        }
        
        threshold = thresholds.get(severity, 3)
        should_escalate = retry_count >= threshold
        
        if should_escalate:
            logger.warning(
                "error_escalation_triggered",
                severity=severity.value,
                retry_count=retry_count,
                threshold=threshold
            )
        
        return should_escalate
    
    async def escalate(
        self,
        project_id: str,
        agent_id: str,
        error: Exception,
        severity: ErrorSeverity,
        context: Dict[str, Any]
    ) -> None:
        """
        Escalate error to appropriate handler.
        
        Args:
            project_id: Project identifier
            agent_id: Agent reporting error
            error: Exception that occurred
            severity: Error severity
            context: Error context
        """
        escalation_data = {
            "project_id": project_id,
            "agent_id": agent_id,
            "error_type": type(error).__name__,
            "error_message": str(error),
            "severity": severity.value,
            "context": context,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        logger.error(
            "error_escalated",
            **escalation_data
        )
        
        # Call escalation callback if provided
        if self.escalation_callback:
            try:
                if asyncio.iscoroutinefunction(self.escalation_callback):
                    await self.escalation_callback(escalation_data)
                else:
                    self.escalation_callback(escalation_data)
            except Exception as e:
                logger.error(
                    "escalation_callback_failed",
                    error=str(e)
                )
    
    def is_retryable(self, error: Exception) -> bool:
        """
        Determine if error is retryable.
        
        Args:
            error: Exception to check
            
        Returns:
            True if error is retryable
        """
        error_type = type(error).__name__
        error_msg = str(error).lower()
        
        # Non-retryable error types
        non_retryable_types = [
            "ValueError",
            "TypeError",
            "ValidationError",
            "AuthenticationError",
            "PermissionError"
        ]
        
        # Non-retryable keywords
        non_retryable_keywords = [
            "invalid credentials",
            "unauthorized",
            "forbidden",
            "not found",
            "does not exist"
        ]
        
        is_retryable = (
            error_type not in non_retryable_types and
            not any(keyword in error_msg for keyword in non_retryable_keywords)
        )
        
        logger.debug(
            "error_retryability_checked",
            error_type=error_type,
            is_retryable=is_retryable
        )
        
        return is_retryable


# Convenience functions for common patterns

async def with_retry(
    func: Callable,
    *args,
    max_retries: int = 3,
    base_delay: float = 5.0,
    **kwargs
) -> Any:
    """
    Execute function with retry policy.
    
    Convenience function for one-off retry logic.
    
    Args:
        func: Async function to execute
        *args: Function arguments
        max_retries: Maximum retries
        base_delay: Base delay in seconds
        **kwargs: Function keyword arguments
        
    Returns:
        Function result
    """
    policy = RetryPolicy(max_retries=max_retries, base_delay=base_delay)
    return await policy.execute(func, *args, **kwargs)


async def with_circuit_breaker(
    func: Callable,
    *args,
    failure_threshold: int = 5,
    timeout: float = 30.0,
    **kwargs
) -> Any:
    """
    Execute function with circuit breaker.
    
    Convenience function for one-off circuit breaker logic.
    
    Args:
        func: Async function to execute
        *args: Function arguments
        failure_threshold: Failures before opening
        timeout: Timeout before retry
        **kwargs: Function keyword arguments
        
    Returns:
        Function result
    """
    breaker = CircuitBreaker(failure_threshold=failure_threshold, timeout=timeout)
    return await breaker.call(func, *args, **kwargs)


# TODO: Add unit tests for RetryPolicy
# TODO: Add unit tests for CircuitBreaker
# TODO: Add unit tests for ErrorEscalator
# TODO: Add metrics collection (retry counts, circuit breaker state changes)
# TODO: Add adaptive retry delays based on error patterns
# TODO: Add bulkhead pattern for resource isolation
# TODO: Add timeout decorator
