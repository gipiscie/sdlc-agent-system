"""
Pydantic models for agent communication messages.

Defines detailed message models for agent-to-agent communication
with execution metadata and context.
"""

import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any

from pydantic import BaseModel, Field, validator


class ArtifactReference(BaseModel):
    """Reference to an artifact."""
    
    artifact_id: str = Field(..., description="Unique artifact identifier")
    artifact_type: str = Field(..., description="Type of artifact")
    artifact_name: str = Field(..., description="Human-readable name")
    content_url: str = Field(..., description="URL or path to content")
    version: str = Field(default="1.0.0", description="Artifact version")
    content_hash: str = Field(..., description="SHA256 hash")
    size_bytes: int = Field(..., ge=0, description="Size in bytes")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "artifact_id": "art_abc123",
                "artifact_type": "CODE_FRONTEND",
                "artifact_name": "angular-app-v1",
                "content_url": "https://github.com/org/repo/tree/main",
                "version": "1.0.0",
                "content_hash": "sha256:abc123...",
                "size_bytes": 1048576,
                "metadata": {"language": "TypeScript", "framework": "Angular 17"}
            }
        }


class AgentContext(BaseModel):
    """
    Execution context for agent operations.
    
    Contains project information, priorities, deadlines, and
    stakeholder information needed for agent execution.
    """
    
    project_id: str = Field(..., description="Project identifier")
    project_name: str = Field(..., description="Project name")
    project_description: str = Field(..., description="Project description")
    current_phase: str = Field(..., description="Current SDLC phase")
    priority: str = Field(default="NORMAL", description="Priority level")
    deadline: Optional[datetime] = Field(None, description="Project deadline")
    stakeholders: List[Dict[str, str]] = Field(
        default_factory=list,
        description="Stakeholder information"
    )
    constraints: Dict[str, Any] = Field(
        default_factory=dict,
        description="Technical and business constraints"
    )
    previous_phase_artifacts: List[ArtifactReference] = Field(
        default_factory=list,
        description="Artifacts from previous phases"
    )
    configuration: Dict[str, Any] = Field(
        default_factory=dict,
        description="Agent-specific configuration"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional context metadata"
    )
    
    @validator('priority')
    def validate_priority(cls, v):
        """Validate priority level."""
        valid_priorities = ["LOW", "NORMAL", "HIGH", "CRITICAL"]
        if v.upper() not in valid_priorities:
            raise ValueError(f"Priority must be one of {valid_priorities}")
        return v.upper()
    
    @validator('current_phase')
    def validate_phase(cls, v):
        """Validate phase name."""
        valid_phases = [
            "DISCOVERY", "PLAN", "DESIGN", "BUILD", "TEST",
            "DOCUMENT", "DEPLOY", "MONITOR"
        ]
        # Allow more specific phase names like DESIGN_FRONTEND
        base_phase = v.split('_')[0].upper()
        if base_phase not in valid_phases:
            raise ValueError(f"Phase must start with one of {valid_phases}")
        return v.upper()
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ExecutionMetadata(BaseModel):
    """
    Metadata about agent execution.
    
    Tracks execution metrics, model usage, token consumption,
    and retry information.
    """
    
    execution_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Unique execution identifier"
    )
    agent_id: str = Field(..., description="Agent identifier")
    agent_version: str = Field(default="1.0.0", description="Agent version")
    started_at: datetime = Field(default_factory=datetime.utcnow, description="Execution start time")
    completed_at: Optional[datetime] = Field(None, description="Execution completion time")
    execution_time_ms: Optional[int] = Field(None, ge=0, description="Execution duration")
    model_used: Optional[str] = Field(None, description="AI model used (e.g., gpt-4, claude-3)")
    model_version: Optional[str] = Field(None, description="Model version")
    tokens_consumed: Optional[int] = Field(None, ge=0, description="Total tokens consumed")
    prompt_tokens: Optional[int] = Field(None, ge=0, description="Prompt tokens")
    completion_tokens: Optional[int] = Field(None, ge=0, description="Completion tokens")
    retry_count: int = Field(default=0, ge=0, description="Number of retries")
    error_count: int = Field(default=0, ge=0, description="Number of errors encountered")
    warnings: List[str] = Field(default_factory=list, description="Warning messages")
    performance_metrics: Dict[str, float] = Field(
        default_factory=dict,
        description="Performance metrics"
    )
    resource_usage: Dict[str, Any] = Field(
        default_factory=dict,
        description="Resource usage (CPU, memory, etc.)"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional execution metadata"
    )
    
    def mark_completed(self) -> None:
        """Mark execution as completed and calculate duration."""
        self.completed_at = datetime.utcnow()
        if self.started_at:
            delta = self.completed_at - self.started_at
            self.execution_time_ms = int(delta.total_seconds() * 1000)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class AgentMessage(BaseModel):
    """
    Base agent message with context and metadata.
    
    Extended version of HandoffMessage with richer context
    and execution information.
    """
    
    message_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Unique message identifier"
    )
    message_type: str = Field(..., description="Message type")
    from_agent: str = Field(..., description="Sender agent ID")
    to_agent: Optional[str] = Field(None, description="Target agent ID")
    project_id: str = Field(..., description="Project identifier")
    correlation_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Correlation ID for request tracking"
    )
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Message timestamp")
    
    # Rich context
    context: Optional[AgentContext] = Field(None, description="Execution context")
    execution_metadata: Optional[ExecutionMetadata] = Field(
        None,
        description="Execution metadata"
    )
    
    # Payload
    payload: Dict[str, Any] = Field(default_factory=dict, description="Message payload")
    
    # Artifacts
    input_artifacts: List[ArtifactReference] = Field(
        default_factory=list,
        description="Input artifacts"
    )
    output_artifacts: List[ArtifactReference] = Field(
        default_factory=list,
        description="Output artifacts"
    )
    
    # Status
    status: str = Field(default="SUCCESS", description="Message status")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    
    # Additional metadata
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    @validator('status')
    def validate_status(cls, v):
        """Validate message status."""
        valid_statuses = ["SUCCESS", "FAILED", "PENDING", "IN_PROGRESS", "CANCELLED"]
        if v.upper() not in valid_statuses:
            raise ValueError(f"Status must be one of {valid_statuses}")
        return v.upper()
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        json_schema_extra = {
            "example": {
                "message_id": "msg_abc123",
                "message_type": "PHASE_COMPLETE",
                "from_agent": "design-agent-frontend",
                "to_agent": "orchestrator",
                "project_id": "proj_xyz789",
                "correlation_id": "corr_def456",
                "status": "SUCCESS",
                "payload": {
                    "phase": "DESIGN_FRONTEND",
                    "completion_status": "COMPLETED"
                }
            }
        }


class AgentRequest(AgentMessage):
    """
    Agent request message.
    
    Sent when requesting another agent to perform work.
    """
    
    message_type: str = Field(default="REQUEST", const=True)
    requested_action: str = Field(..., description="Action requested")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Action parameters")
    timeout_seconds: Optional[int] = Field(None, ge=0, description="Request timeout")
    priority: str = Field(default="NORMAL", description="Request priority")


class AgentResponse(AgentMessage):
    """
    Agent response message.
    
    Sent in response to an agent request.
    """
    
    message_type: str = Field(default="RESPONSE", const=True)
    request_message_id: str = Field(..., description="Original request message ID")
    result: Dict[str, Any] = Field(default_factory=dict, description="Response result")
    success: bool = Field(default=True, description="Whether request succeeded")


class AgentNotification(AgentMessage):
    """
    Agent notification message.
    
    Sent to notify about events or status changes.
    """
    
    message_type: str = Field(default="NOTIFICATION", const=True)
    notification_type: str = Field(..., description="Type of notification")
    severity: str = Field(default="INFO", description="Notification severity")
    title: str = Field(..., description="Notification title")
    description: str = Field(..., description="Notification description")
    action_required: bool = Field(default=False, description="Whether action is required")
    action_url: Optional[str] = Field(None, description="URL for action if required")
    
    @validator('severity')
    def validate_severity(cls, v):
        """Validate notification severity."""
        valid_severities = ["INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_severities:
            raise ValueError(f"Severity must be one of {valid_severities}")
        return v.upper()


class AgentHeartbeat(BaseModel):
    """
    Agent heartbeat message for health monitoring.
    
    Periodically sent to indicate agent is alive and healthy.
    """
    
    agent_id: str = Field(..., description="Agent identifier")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Heartbeat timestamp")
    status: str = Field(default="HEALTHY", description="Agent health status")
    current_project_id: Optional[str] = Field(None, description="Current project")
    current_phase: Optional[str] = Field(None, description="Current phase")
    load_percent: Optional[float] = Field(None, ge=0, le=100, description="Current load percentage")
    memory_mb: Optional[int] = Field(None, ge=0, description="Memory usage in MB")
    uptime_seconds: Optional[int] = Field(None, ge=0, description="Uptime in seconds")
    last_activity: Optional[datetime] = Field(None, description="Last activity timestamp")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional health data")
    
    @validator('status')
    def validate_status(cls, v):
        """Validate health status."""
        valid_statuses = ["HEALTHY", "DEGRADED", "UNHEALTHY", "IDLE", "BUSY"]
        if v.upper() not in valid_statuses:
            raise ValueError(f"Status must be one of {valid_statuses}")
        return v.upper()
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


# Convenience factory functions

def create_agent_request(
    from_agent: str,
    to_agent: str,
    project_id: str,
    requested_action: str,
    parameters: Dict[str, Any],
    context: Optional[AgentContext] = None,
    priority: str = "NORMAL"
) -> AgentRequest:
    """
    Create agent request message.
    
    Args:
        from_agent: Sender agent ID
        to_agent: Target agent ID
        project_id: Project identifier
        requested_action: Action to perform
        parameters: Action parameters
        context: Optional execution context
        priority: Request priority
        
    Returns:
        AgentRequest instance
    """
    return AgentRequest(
        from_agent=from_agent,
        to_agent=to_agent,
        project_id=project_id,
        requested_action=requested_action,
        parameters=parameters,
        context=context,
        priority=priority
    )


def create_agent_response(
    request: AgentRequest,
    from_agent: str,
    result: Dict[str, Any],
    success: bool = True,
    execution_metadata: Optional[ExecutionMetadata] = None,
    error_message: Optional[str] = None
) -> AgentResponse:
    """
    Create agent response message.
    
    Args:
        request: Original request message
        from_agent: Responder agent ID
        result: Response result
        success: Whether request succeeded
        execution_metadata: Optional execution metadata
        error_message: Optional error message
        
    Returns:
        AgentResponse instance
    """
    return AgentResponse(
        from_agent=from_agent,
        to_agent=request.from_agent,
        project_id=request.project_id,
        correlation_id=request.correlation_id,
        request_message_id=request.message_id,
        result=result,
        success=success,
        execution_metadata=execution_metadata,
        status="SUCCESS" if success else "FAILED",
        error_message=error_message
    )


def create_agent_notification(
    from_agent: str,
    project_id: str,
    notification_type: str,
    title: str,
    description: str,
    severity: str = "INFO",
    action_required: bool = False
) -> AgentNotification:
    """
    Create agent notification message.
    
    Args:
        from_agent: Sender agent ID
        project_id: Project identifier
        notification_type: Type of notification
        title: Notification title
        description: Notification description
        severity: Severity level
        action_required: Whether action is required
        
    Returns:
        AgentNotification instance
    """
    return AgentNotification(
        from_agent=from_agent,
        to_agent=None,  # Broadcast
        project_id=project_id,
        notification_type=notification_type,
        title=title,
        description=description,
        severity=severity,
        action_required=action_required
    )


# TODO: Add unit tests for all message models
# TODO: Add message validation utilities
# TODO: Add message routing utilities
# TODO: Add message persistence layer
# TODO: Add message analytics and metrics
