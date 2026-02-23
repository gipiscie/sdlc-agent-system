"""
Handoff protocol for standardized agent-to-agent communication.

Defines message schemas, validation rules, and factory methods for
creating protocol-compliant messages.
"""

import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from enum import Enum

from pydantic import BaseModel, Field, validator, root_validator

from ..utils.logging import get_logger

logger = get_logger(__name__)


class MessageType(str, Enum):
    """Message type enumeration."""
    PHASE_START = "PHASE_START"
    PHASE_COMPLETE = "PHASE_COMPLETE"
    ERROR = "ERROR"
    APPROVAL_REQUEST = "APPROVAL_REQUEST"
    APPROVAL_RESPONSE = "APPROVAL_RESPONSE"
    STATUS_UPDATE = "STATUS_UPDATE"


class PhaseStatus(str, Enum):
    """Phase execution status."""
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"
    CANCELLED = "CANCELLED"


class ArtifactReference(BaseModel):
    """Reference to an artifact in the context store."""
    
    artifact_id: str = Field(..., description="Unique artifact identifier")
    artifact_type: str = Field(..., description="Type of artifact")
    artifact_name: str = Field(..., description="Human-readable name")
    content_url: str = Field(..., description="URL or path to artifact content")
    version: str = Field(default="1.0.0", description="Artifact version")
    content_hash: str = Field(..., description="SHA256 hash of content")
    size_bytes: int = Field(..., ge=0, description="Artifact size in bytes")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "artifact_id": "art_123456",
                "artifact_type": "REQUIREMENTS_DOC",
                "artifact_name": "requirements_v1.md",
                "content_url": "s3://bucket/project/requirements_v1.md",
                "version": "1.0.0",
                "content_hash": "a3b5c7d9...",
                "size_bytes": 45678,
                "metadata": {"format": "markdown"}
            }
        }


class HandoffMessage(BaseModel):
    """Base class for all handoff messages."""
    
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique message ID")
    message_type: MessageType = Field(..., description="Type of message")
    from_agent: str = Field(..., description="Sender agent ID")
    to_agent: Optional[str] = Field(None, description="Target agent ID (None for broadcast)")
    project_id: str = Field(..., description="Project identifier")
    correlation_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Correlation ID for tracking")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Message timestamp")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class PhaseStartMessage(HandoffMessage):
    """Message to initiate a new phase."""
    
    message_type: MessageType = Field(default=MessageType.PHASE_START, const=True)
    phase: str = Field(..., description="Phase name (DISCOVERY, DESIGN, BUILD, TEST, etc.)")
    assigned_agents: List[str] = Field(..., description="List of agent IDs assigned to phase")
    context_refs: List[str] = Field(default_factory=list, description="References to context artifacts")
    priority: str = Field(default="NORMAL", description="Priority level (LOW, NORMAL, HIGH, CRITICAL)")
    deadline: Optional[datetime] = Field(None, description="Optional phase deadline")
    requirements: Dict[str, Any] = Field(default_factory=dict, description="Phase-specific requirements")
    
    @validator('phase')
    def validate_phase(cls, v):
        """Validate phase name."""
        valid_phases = [
            "DISCOVERY", "PLAN", "DESIGN_FRONTEND", "DESIGN_BACKEND",
            "DESIGN_DATABASE", "DESIGN_MOBILE", "BUILD_FRONTEND", "BUILD_BACKEND",
            "BUILD_DATABASE", "BUILD_MOBILE", "TEST_FRONTEND", "TEST_BACKEND",
            "TEST_DATABASE", "TEST_MOBILE", "DOCUMENT", "CICD", "MONITOR"
        ]
        if v.upper() not in valid_phases:
            logger.warning("unknown_phase", phase=v)
        return v.upper()


class PhaseCompleteMessage(HandoffMessage):
    """Message to signal phase completion."""
    
    message_type: MessageType = Field(default=MessageType.PHASE_COMPLETE, const=True)
    phase: str = Field(..., description="Completed phase name")
    status: PhaseStatus = Field(..., description="Phase completion status")
    artifacts: List[ArtifactReference] = Field(default_factory=list, description="Artifacts produced")
    context: Dict[str, Any] = Field(default_factory=dict, description="Execution context and results")
    next_actions: List[str] = Field(default_factory=list, description="Recommended next actions")
    execution_time_ms: int = Field(..., ge=0, description="Phase execution time in milliseconds")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    retry_count: int = Field(default=0, ge=0, description="Number of retries attempted")
    
    @validator('status')
    def validate_completion_status(cls, v, values):
        """Validate status consistency."""
        if v == PhaseStatus.FAILED and 'error_message' in values and not values.get('error_message'):
            raise ValueError("FAILED status requires error_message")
        return v


class ErrorMessage(HandoffMessage):
    """Message to report errors."""
    
    message_type: MessageType = Field(default=MessageType.ERROR, const=True)
    error_code: str = Field(..., description="Error code")
    error_type: str = Field(..., description="Error type (VALIDATION, TIMEOUT, INTEGRATION, etc.)")
    error_message: str = Field(..., description="Human-readable error description")
    severity: str = Field(..., description="Error severity (P0, P1, P2, P3)")
    phase: Optional[str] = Field(None, description="Phase where error occurred")
    retry_count: int = Field(default=0, ge=0, description="Number of retries attempted")
    is_retryable: bool = Field(default=True, description="Whether error is retryable")
    stack_trace: Optional[str] = Field(None, description="Stack trace if available")
    context: Dict[str, Any] = Field(default_factory=dict, description="Error context")
    
    @validator('severity')
    def validate_severity(cls, v):
        """Validate severity level."""
        valid_severities = ["P0", "P1", "P2", "P3"]
        if v.upper() not in valid_severities:
            raise ValueError(f"Severity must be one of {valid_severities}")
        return v.upper()


class ApprovalRequest(HandoffMessage):
    """Message requesting human approval."""
    
    message_type: MessageType = Field(default=MessageType.APPROVAL_REQUEST, const=True)
    phase: str = Field(..., description="Phase requiring approval")
    approval_type: str = Field(..., description="Type of approval (PHASE_START, PHASE_COMPLETE, ARTIFACT_REVIEW)")
    artifacts_for_review: List[ArtifactReference] = Field(default_factory=list, description="Artifacts to review")
    review_context: Dict[str, Any] = Field(default_factory=dict, description="Context for review")
    deadline: Optional[datetime] = Field(None, description="Approval deadline")
    approvers: List[str] = Field(default_factory=list, description="List of required approvers")
    approval_url: Optional[str] = Field(None, description="URL for approval interface")
    
    @validator('deadline')
    def validate_deadline(cls, v):
        """Ensure deadline is in future."""
        if v and v <= datetime.utcnow():
            raise ValueError("Deadline must be in the future")
        return v


class ApprovalResponse(HandoffMessage):
    """Message containing approval decision."""
    
    message_type: MessageType = Field(default=MessageType.APPROVAL_RESPONSE, const=True)
    request_message_id: str = Field(..., description="ID of original approval request")
    approved: bool = Field(..., description="Approval decision")
    approver: str = Field(..., description="Approver identifier")
    comments: Optional[str] = Field(None, description="Approval comments")
    conditions: List[str] = Field(default_factory=list, description="Conditional requirements if approved")


class StatusUpdate(HandoffMessage):
    """Message for status updates."""
    
    message_type: MessageType = Field(default=MessageType.STATUS_UPDATE, const=True)
    phase: Optional[str] = Field(None, description="Current phase")
    status: str = Field(..., description="Current status")
    progress_percent: int = Field(..., ge=0, le=100, description="Progress percentage")
    current_activity: str = Field(..., description="Description of current activity")
    estimated_completion: Optional[datetime] = Field(None, description="Estimated completion time")


class HandoffProtocol:
    """
    Protocol handler for creating and validating handoff messages.
    
    Provides factory methods for creating protocol-compliant messages
    and validation utilities.
    """
    
    @staticmethod
    def create_phase_complete_message(
        from_agent: str,
        to_agent: Optional[str],
        project_id: str,
        phase: str,
        status: PhaseStatus,
        artifacts: List[Dict[str, Any]],
        context: Dict[str, Any],
        next_actions: List[str],
        execution_time_ms: int,
        error_message: Optional[str] = None,
        retry_count: int = 0,
        correlation_id: Optional[str] = None
    ) -> PhaseCompleteMessage:
        """
        Create phase completion message.
        
        Args:
            from_agent: Sender agent ID
            to_agent: Target agent ID
            project_id: Project identifier
            phase: Phase name
            status: Completion status
            artifacts: List of artifact dicts
            context: Execution context
            next_actions: Recommended next actions
            execution_time_ms: Execution time
            error_message: Optional error message
            retry_count: Number of retries
            correlation_id: Optional correlation ID
            
        Returns:
            PhaseCompleteMessage instance
        """
        artifact_refs = [ArtifactReference(**art) for art in artifacts]
        
        message = PhaseCompleteMessage(
            from_agent=from_agent,
            to_agent=to_agent,
            project_id=project_id,
            phase=phase,
            status=status,
            artifacts=artifact_refs,
            context=context,
            next_actions=next_actions,
            execution_time_ms=execution_time_ms,
            error_message=error_message,
            retry_count=retry_count,
            correlation_id=correlation_id or str(uuid.uuid4())
        )
        
        logger.info(
            "phase_complete_message_created",
            message_id=message.message_id,
            phase=phase,
            status=status.value,
            artifacts_count=len(artifact_refs)
        )
        
        return message
    
    @staticmethod
    def create_phase_start_message(
        from_agent: str,
        project_id: str,
        phase: str,
        assigned_agents: List[str],
        context_refs: List[str] = None,
        priority: str = "NORMAL",
        deadline: Optional[datetime] = None,
        requirements: Dict[str, Any] = None,
        correlation_id: Optional[str] = None
    ) -> PhaseStartMessage:
        """
        Create phase start message.
        
        Args:
            from_agent: Sender agent ID (usually orchestrator)
            project_id: Project identifier
            phase: Phase to start
            assigned_agents: List of assigned agent IDs
            context_refs: References to context artifacts
            priority: Priority level
            deadline: Optional deadline
            requirements: Phase-specific requirements
            correlation_id: Optional correlation ID
            
        Returns:
            PhaseStartMessage instance
        """
        message = PhaseStartMessage(
            from_agent=from_agent,
            to_agent=None,  # Broadcast to assigned agents
            project_id=project_id,
            phase=phase,
            assigned_agents=assigned_agents,
            context_refs=context_refs or [],
            priority=priority,
            deadline=deadline,
            requirements=requirements or {},
            correlation_id=correlation_id or str(uuid.uuid4())
        )
        
        logger.info(
            "phase_start_message_created",
            message_id=message.message_id,
            phase=phase,
            agents_count=len(assigned_agents)
        )
        
        return message
    
    @staticmethod
    def create_error_message(
        from_agent: str,
        project_id: str,
        error_code: str,
        error_type: str,
        error_message: str,
        severity: str,
        phase: Optional[str] = None,
        retry_count: int = 0,
        is_retryable: bool = True,
        stack_trace: Optional[str] = None,
        context: Dict[str, Any] = None,
        correlation_id: Optional[str] = None
    ) -> ErrorMessage:
        """
        Create error message.
        
        Args:
            from_agent: Agent reporting error
            project_id: Project identifier
            error_code: Error code
            error_type: Error type
            error_message: Error description
            severity: Error severity (P0-P3)
            phase: Optional phase where error occurred
            retry_count: Number of retries
            is_retryable: Whether error is retryable
            stack_trace: Optional stack trace
            context: Error context
            correlation_id: Optional correlation ID
            
        Returns:
            ErrorMessage instance
        """
        message = ErrorMessage(
            from_agent=from_agent,
            to_agent="orchestrator",  # Errors go to orchestrator
            project_id=project_id,
            error_code=error_code,
            error_type=error_type,
            error_message=error_message,
            severity=severity,
            phase=phase,
            retry_count=retry_count,
            is_retryable=is_retryable,
            stack_trace=stack_trace,
            context=context or {},
            correlation_id=correlation_id or str(uuid.uuid4())
        )
        
        logger.error(
            "error_message_created",
            message_id=message.message_id,
            error_code=error_code,
            severity=severity,
            phase=phase
        )
        
        return message
    
    @staticmethod
    def create_approval_request(
        from_agent: str,
        project_id: str,
        phase: str,
        approval_type: str,
        artifacts_for_review: List[Dict[str, Any]],
        review_context: Dict[str, Any],
        deadline: Optional[datetime] = None,
        approvers: List[str] = None,
        approval_url: Optional[str] = None,
        correlation_id: Optional[str] = None
    ) -> ApprovalRequest:
        """
        Create approval request message.
        
        Args:
            from_agent: Agent requesting approval
            project_id: Project identifier
            phase: Phase requiring approval
            approval_type: Type of approval
            artifacts_for_review: Artifacts to review
            review_context: Review context
            deadline: Optional approval deadline
            approvers: List of required approvers
            approval_url: Optional approval interface URL
            correlation_id: Optional correlation ID
            
        Returns:
            ApprovalRequest instance
        """
        artifact_refs = [ArtifactReference(**art) for art in artifacts_for_review]
        
        message = ApprovalRequest(
            from_agent=from_agent,
            to_agent="human",  # Approval requests go to human interface
            project_id=project_id,
            phase=phase,
            approval_type=approval_type,
            artifacts_for_review=artifact_refs,
            review_context=review_context,
            deadline=deadline,
            approvers=approvers or [],
            approval_url=approval_url,
            correlation_id=correlation_id or str(uuid.uuid4())
        )
        
        logger.info(
            "approval_request_created",
            message_id=message.message_id,
            phase=phase,
            approval_type=approval_type,
            artifacts_count=len(artifact_refs)
        )
        
        return message
    
    @staticmethod
    def validate_message(message_dict: Dict[str, Any]) -> bool:
        """
        Validate message against protocol schema.
        
        Args:
            message_dict: Message dictionary to validate
            
        Returns:
            True if valid, raises ValidationError otherwise
        """
        try:
            message_type = message_dict.get("message_type")
            
            if not message_type:
                raise ValueError("message_type is required")
            
            # Map message type to model
            type_map = {
                MessageType.PHASE_START: PhaseStartMessage,
                MessageType.PHASE_COMPLETE: PhaseCompleteMessage,
                MessageType.ERROR: ErrorMessage,
                MessageType.APPROVAL_REQUEST: ApprovalRequest,
                MessageType.APPROVAL_RESPONSE: ApprovalResponse,
                MessageType.STATUS_UPDATE: StatusUpdate,
            }
            
            model_class = type_map.get(MessageType(message_type))
            if not model_class:
                raise ValueError(f"Unknown message type: {message_type}")
            
            # Validate using Pydantic
            model_class(**message_dict)
            
            logger.debug("message_validated", message_type=message_type)
            return True
            
        except Exception as e:
            logger.error("message_validation_failed", error=str(e), message_type=message_type)
            raise
    
    @staticmethod
    def parse_message(message_json: str) -> HandoffMessage:
        """
        Parse JSON message into appropriate model.
        
        Args:
            message_json: JSON string
            
        Returns:
            Parsed message model
            
        Raises:
            ValueError: If message cannot be parsed
        """
        import json
        
        try:
            message_dict = json.loads(message_json)
            message_type = message_dict.get("message_type")
            
            if not message_type:
                raise ValueError("message_type is required")
            
            type_map = {
                MessageType.PHASE_START: PhaseStartMessage,
                MessageType.PHASE_COMPLETE: PhaseCompleteMessage,
                MessageType.ERROR: ErrorMessage,
                MessageType.APPROVAL_REQUEST: ApprovalRequest,
                MessageType.APPROVAL_RESPONSE: ApprovalResponse,
                MessageType.STATUS_UPDATE: StatusUpdate,
            }
            
            model_class = type_map.get(MessageType(message_type))
            if not model_class:
                raise ValueError(f"Unknown message type: {message_type}")
            
            message = model_class(**message_dict)
            
            logger.debug("message_parsed", message_type=message_type, message_id=message.message_id)
            return message
            
        except json.JSONDecodeError as e:
            logger.error("message_parse_failed", error=str(e))
            raise ValueError(f"Invalid JSON: {e}")
        except Exception as e:
            logger.error("message_parse_failed", error=str(e))
            raise


# TODO: Add unit tests for all message types
# TODO: Add schema versioning support
# TODO: Add message compression for large payloads
# TODO: Add message encryption support
# TODO: Add backward compatibility layer for schema evolution
