"""
Validation utilities for data integrity and state management.

Provides functions for hash calculation, integrity verification,
and state transition validation.
"""

import hashlib
from typing import Optional, Dict, Any, List, Tuple
from enum import Enum

from .logging import get_logger

logger = get_logger(__name__)


class ValidationError(Exception):
    """Custom exception for validation errors."""
    
    def __init__(
        self,
        message: str,
        error_code: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize validation error.
        
        Args:
            message: Error message
            error_code: Optional error code
            context: Optional error context
        """
        super().__init__(message)
        self.error_code = error_code or "VALIDATION_ERROR"
        self.context = context or {}


class ProjectStatus(str, Enum):
    """Project status enumeration."""
    CREATED = "CREATED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"
    CANCELLED = "CANCELLED"


class PhaseStatus(str, Enum):
    """Phase status enumeration."""
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    BLOCKED = "BLOCKED"
    CANCELLED = "CANCELLED"


class AgentStatus(str, Enum):
    """Agent status enumeration."""
    IDLE = "IDLE"
    BUSY = "BUSY"
    ERROR = "ERROR"
    OFFLINE = "OFFLINE"
    MAINTENANCE = "MAINTENANCE"


def calculate_hash(content: str, algorithm: str = "sha256") -> str:
    """
    Calculate cryptographic hash of content.
    
    Args:
        content: Content to hash
        algorithm: Hash algorithm (sha256, sha512, md5)
        
    Returns:
        Hex-encoded hash string
        
    Raises:
        ValueError: If algorithm is not supported
        
    Example:
        >>> hash_value = calculate_hash("Hello, World!")
        >>> print(hash_value)
        'dffd6021bb2bd5b0af676290809ec3a53191dd81c7f70a4b28688a362182986f'
    """
    # Validate algorithm
    supported_algorithms = {"sha256", "sha512", "md5", "sha1"}
    if algorithm.lower() not in supported_algorithms:
        raise ValueError(f"Unsupported algorithm: {algorithm}. Use one of {supported_algorithms}")
    
    # Encode content
    content_bytes = content.encode("utf-8")
    
    # Calculate hash
    if algorithm.lower() == "sha256":
        hash_obj = hashlib.sha256(content_bytes)
    elif algorithm.lower() == "sha512":
        hash_obj = hashlib.sha512(content_bytes)
    elif algorithm.lower() == "md5":
        hash_obj = hashlib.md5(content_bytes)
    elif algorithm.lower() == "sha1":
        hash_obj = hashlib.sha1(content_bytes)
    
    hash_value = hash_obj.hexdigest()
    
    logger.debug(
        "hash_calculated",
        algorithm=algorithm,
        content_length=len(content),
        hash=hash_value[:16] + "..."  # Log truncated hash
    )
    
    return hash_value


def calculate_file_hash(file_path: str, algorithm: str = "sha256", chunk_size: int = 8192) -> str:
    """
    Calculate hash of file contents.
    
    Reads file in chunks to handle large files efficiently.
    
    Args:
        file_path: Path to file
        algorithm: Hash algorithm
        chunk_size: Chunk size for reading file (bytes)
        
    Returns:
        Hex-encoded hash string
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If algorithm is not supported
    """
    # Validate algorithm
    supported_algorithms = {"sha256", "sha512", "md5", "sha1"}
    if algorithm.lower() not in supported_algorithms:
        raise ValueError(f"Unsupported algorithm: {algorithm}")
    
    # Create hash object
    if algorithm.lower() == "sha256":
        hash_obj = hashlib.sha256()
    elif algorithm.lower() == "sha512":
        hash_obj = hashlib.sha512()
    elif algorithm.lower() == "md5":
        hash_obj = hashlib.md5()
    elif algorithm.lower() == "sha1":
        hash_obj = hashlib.sha1()
    
    # Read and hash file in chunks
    try:
        with open(file_path, "rb") as f:
            while chunk := f.read(chunk_size):
                hash_obj.update(chunk)
        
        hash_value = hash_obj.hexdigest()
        
        logger.debug(
            "file_hash_calculated",
            file_path=file_path,
            algorithm=algorithm,
            hash=hash_value[:16] + "..."
        )
        
        return hash_value
        
    except FileNotFoundError:
        logger.error("file_not_found", file_path=file_path)
        raise
    except Exception as e:
        logger.error("file_hash_failed", file_path=file_path, error=str(e))
        raise


def verify_integrity(
    content: str,
    expected_hash: str,
    algorithm: str = "sha256"
) -> bool:
    """
    Verify content integrity against expected hash.
    
    Args:
        content: Content to verify
        expected_hash: Expected hash value
        algorithm: Hash algorithm used
        
    Returns:
        True if hash matches, False otherwise
        
    Example:
        >>> content = "Hello, World!"
        >>> hash_value = calculate_hash(content)
        >>> verify_integrity(content, hash_value)
        True
    """
    try:
        actual_hash = calculate_hash(content, algorithm)
        matches = actual_hash.lower() == expected_hash.lower()
        
        if matches:
            logger.debug("integrity_verified", algorithm=algorithm)
        else:
            logger.warning(
                "integrity_verification_failed",
                algorithm=algorithm,
                expected=expected_hash[:16] + "...",
                actual=actual_hash[:16] + "..."
            )
        
        return matches
        
    except Exception as e:
        logger.error("integrity_verification_error", error=str(e))
        return False


def verify_file_integrity(
    file_path: str,
    expected_hash: str,
    algorithm: str = "sha256"
) -> bool:
    """
    Verify file integrity against expected hash.
    
    Args:
        file_path: Path to file
        expected_hash: Expected hash value
        algorithm: Hash algorithm used
        
    Returns:
        True if hash matches, False otherwise
    """
    try:
        actual_hash = calculate_file_hash(file_path, algorithm)
        matches = actual_hash.lower() == expected_hash.lower()
        
        if matches:
            logger.debug("file_integrity_verified", file_path=file_path)
        else:
            logger.warning(
                "file_integrity_verification_failed",
                file_path=file_path,
                expected=expected_hash[:16] + "...",
                actual=actual_hash[:16] + "..."
            )
        
        return matches
        
    except Exception as e:
        logger.error("file_integrity_verification_error", file_path=file_path, error=str(e))
        return False


# State transition validation

# Define valid state transitions
PROJECT_STATE_TRANSITIONS: Dict[str, List[str]] = {
    ProjectStatus.CREATED: [ProjectStatus.IN_PROGRESS, ProjectStatus.CANCELLED],
    ProjectStatus.IN_PROGRESS: [
        ProjectStatus.COMPLETED,
        ProjectStatus.FAILED,
        ProjectStatus.BLOCKED,
        ProjectStatus.CANCELLED
    ],
    ProjectStatus.BLOCKED: [ProjectStatus.IN_PROGRESS, ProjectStatus.CANCELLED],
    ProjectStatus.FAILED: [ProjectStatus.IN_PROGRESS, ProjectStatus.CANCELLED],
    ProjectStatus.COMPLETED: [],  # Terminal state
    ProjectStatus.CANCELLED: [],  # Terminal state
}

PHASE_STATE_TRANSITIONS: Dict[str, List[str]] = {
    PhaseStatus.PENDING: [PhaseStatus.IN_PROGRESS, PhaseStatus.CANCELLED],
    PhaseStatus.IN_PROGRESS: [
        PhaseStatus.COMPLETED,
        PhaseStatus.FAILED,
        PhaseStatus.BLOCKED,
        PhaseStatus.CANCELLED
    ],
    PhaseStatus.BLOCKED: [PhaseStatus.IN_PROGRESS, PhaseStatus.CANCELLED],
    PhaseStatus.FAILED: [PhaseStatus.IN_PROGRESS, PhaseStatus.CANCELLED],
    PhaseStatus.COMPLETED: [],  # Terminal state
    PhaseStatus.CANCELLED: [],  # Terminal state
}

AGENT_STATE_TRANSITIONS: Dict[str, List[str]] = {
    AgentStatus.IDLE: [AgentStatus.BUSY, AgentStatus.OFFLINE, AgentStatus.MAINTENANCE],
    AgentStatus.BUSY: [AgentStatus.IDLE, AgentStatus.ERROR, AgentStatus.OFFLINE],
    AgentStatus.ERROR: [AgentStatus.IDLE, AgentStatus.OFFLINE, AgentStatus.MAINTENANCE],
    AgentStatus.OFFLINE: [AgentStatus.IDLE, AgentStatus.MAINTENANCE],
    AgentStatus.MAINTENANCE: [AgentStatus.IDLE, AgentStatus.OFFLINE],
}


def validate_state_transition(
    from_state: str,
    to_state: str,
    transition_map: Optional[Dict[str, List[str]]] = None
) -> bool:
    """
    Validate state transition is allowed.
    
    Args:
        from_state: Current state
        to_state: Target state
        transition_map: Optional custom transition map (uses PROJECT_STATE_TRANSITIONS by default)
        
    Returns:
        True if transition is valid, False otherwise
        
    Raises:
        ValidationError: If transition is invalid
        
    Example:
        >>> validate_state_transition("CREATED", "IN_PROGRESS")
        True
        >>> validate_state_transition("COMPLETED", "IN_PROGRESS")
        False
    """
    if transition_map is None:
        transition_map = PROJECT_STATE_TRANSITIONS
    
    # Normalize states
    from_state = from_state.upper()
    to_state = to_state.upper()
    
    # Check if from_state exists
    if from_state not in transition_map:
        logger.error("unknown_from_state", from_state=from_state)
        raise ValidationError(
            f"Unknown from_state: {from_state}",
            error_code="INVALID_STATE",
            context={"from_state": from_state}
        )
    
    # Get valid transitions
    valid_transitions = [s.upper() if hasattr(s, 'upper') else s.value for s in transition_map[from_state]]
    
    # Check if transition is valid
    is_valid = to_state in valid_transitions
    
    if is_valid:
        logger.debug(
            "state_transition_valid",
            from_state=from_state,
            to_state=to_state
        )
    else:
        logger.warning(
            "state_transition_invalid",
            from_state=from_state,
            to_state=to_state,
            valid_transitions=valid_transitions
        )
        raise ValidationError(
            f"Invalid state transition: {from_state} -> {to_state}. "
            f"Valid transitions from {from_state}: {valid_transitions}",
            error_code="INVALID_TRANSITION",
            context={
                "from_state": from_state,
                "to_state": to_state,
                "valid_transitions": valid_transitions
            }
        )
    
    return is_valid


def validate_project_transition(from_state: str, to_state: str) -> bool:
    """
    Validate project state transition.
    
    Args:
        from_state: Current project state
        to_state: Target project state
        
    Returns:
        True if valid
        
    Raises:
        ValidationError: If invalid
    """
    return validate_state_transition(from_state, to_state, PROJECT_STATE_TRANSITIONS)


def validate_phase_transition(from_state: str, to_state: str) -> bool:
    """
    Validate phase state transition.
    
    Args:
        from_state: Current phase state
        to_state: Target phase state
        
    Returns:
        True if valid
        
    Raises:
        ValidationError: If invalid
    """
    return validate_state_transition(from_state, to_state, PHASE_STATE_TRANSITIONS)


def validate_agent_transition(from_state: str, to_state: str) -> bool:
    """
    Validate agent state transition.
    
    Args:
        from_state: Current agent state
        to_state: Target agent state
        
    Returns:
        True if valid
        
    Raises:
        ValidationError: If invalid
    """
    return validate_state_transition(from_state, to_state, AGENT_STATE_TRANSITIONS)


def validate_artifact_metadata(
    artifact_name: str,
    content_hash: str,
    size_bytes: int,
    artifact_type: str
) -> Tuple[bool, Optional[str]]:
    """
    Validate artifact metadata.
    
    Args:
        artifact_name: Artifact name
        content_hash: Content hash
        size_bytes: Size in bytes
        artifact_type: Artifact type
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Validate name
    if not artifact_name or len(artifact_name) < 1:
        return False, "Artifact name cannot be empty"
    
    if len(artifact_name) > 255:
        return False, "Artifact name too long (max 255 characters)"
    
    # Validate hash
    if not content_hash or len(content_hash) < 32:
        return False, "Invalid content hash"
    
    # Validate size
    if size_bytes < 0:
        return False, "Size cannot be negative"
    
    # Validate type
    valid_types = [
        "REQUIREMENTS_DOC", "PROJECT_PLAN", "DESIGN_FRONTEND", "DESIGN_BACKEND",
        "DESIGN_DATABASE", "DESIGN_MOBILE", "CODE_FRONTEND", "CODE_BACKEND",
        "CODE_DATABASE", "CODE_MOBILE", "TEST_RESULTS", "DOCUMENTATION",
        "DEPLOYMENT_CONFIG", "MONITORING_CONFIG"
    ]
    
    if artifact_type.upper() not in valid_types:
        return False, f"Invalid artifact type. Must be one of {valid_types}"
    
    logger.debug("artifact_metadata_validated", artifact_name=artifact_name)
    return True, None


def validate_required_fields(
    data: Dict[str, Any],
    required_fields: List[str]
) -> Tuple[bool, Optional[str]]:
    """
    Validate that required fields are present.
    
    Args:
        data: Data dictionary to validate
        required_fields: List of required field names
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    missing_fields = [field for field in required_fields if field not in data]
    
    if missing_fields:
        error_msg = f"Missing required fields: {', '.join(missing_fields)}"
        logger.warning("validation_failed_missing_fields", missing_fields=missing_fields)
        return False, error_msg
    
    # Check for None values
    none_fields = [field for field in required_fields if data.get(field) is None]
    
    if none_fields:
        error_msg = f"Required fields cannot be None: {', '.join(none_fields)}"
        logger.warning("validation_failed_none_values", none_fields=none_fields)
        return False, error_msg
    
    logger.debug("required_fields_validated", field_count=len(required_fields))
    return True, None


def validate_json_schema(data: Dict[str, Any], schema: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
    """
    Validate data against JSON schema.
    
    Args:
        data: Data to validate
        schema: JSON schema
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        import jsonschema
        
        jsonschema.validate(instance=data, schema=schema)
        logger.debug("json_schema_validated")
        return True, None
        
    except jsonschema.exceptions.ValidationError as e:
        error_msg = f"Schema validation failed: {e.message}"
        logger.warning("json_schema_validation_failed", error=e.message, path=list(e.path))
        return False, error_msg
        
    except ImportError:
        logger.warning("jsonschema_not_installed")
        return True, None  # Skip validation if jsonschema not available


# TODO: Add unit tests for all validation functions
# TODO: Add custom validation rule engine
# TODO: Add validation caching for performance
# TODO: Add bulk validation support
# TODO: Add validation metrics collection
# TODO: Add async validation support for I/O operations
