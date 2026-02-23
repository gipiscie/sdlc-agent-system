"""Protocol definitions for agent communication."""

from .handoff_protocol import (
    HandoffProtocol,
    HandoffMessage,
    PhaseCompleteMessage,
    PhaseStartMessage,
    ErrorMessage,
    ApprovalRequest,
    ArtifactReference,
)
from .error_handling import (
    RetryPolicy,
    CircuitBreaker,
    ErrorEscalator,
    CircuitBreakerState,
    ErrorSeverity,
)

__all__ = [
    "HandoffProtocol",
    "HandoffMessage",
    "PhaseCompleteMessage",
    "PhaseStartMessage",
    "ErrorMessage",
    "ApprovalRequest",
    "ArtifactReference",
    "RetryPolicy",
    "CircuitBreaker",
    "ErrorEscalator",
    "CircuitBreakerState",
    "ErrorSeverity",
]
