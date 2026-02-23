"""
Structured logging setup for SDLC agent system.

Provides consistent logging across all agents with structured
logging support using structlog.
"""

import logging
import sys
from pathlib import Path
from typing import Optional, Dict, Any

import structlog
from structlog.processors import (
    JSONRenderer,
    TimeStamper,
    StackInfoRenderer,
    format_exc_info,
    UnicodeDecoder,
)
from structlog.stdlib import (
    add_logger_name,
    add_log_level,
    BoundLogger,
    ProcessorFormatter,
)


# Global logger configuration state
_configured = False
_default_log_level = logging.INFO


def setup_logging(
    log_level: str = "INFO",
    log_file: Optional[str] = None,
    json_format: bool = True,
    include_timestamp: bool = True,
    include_caller: bool = True
) -> BoundLogger:
    """
    Setup structured logging for the application.
    
    Configures structlog with appropriate processors for both
    console and file output with structured data support.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional path to log file
        json_format: If True, output JSON format; otherwise key=value format
        include_timestamp: Include timestamps in log entries
        include_caller: Include caller information (file, function, line)
        
    Returns:
        Configured structlog BoundLogger instance
        
    Example:
        >>> logger = setup_logging("INFO", log_file="app.log")
        >>> logger.info("application_started", version="1.0.0")
    """
    global _configured, _default_log_level
    
    # Parse log level
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)
    _default_log_level = numeric_level
    
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=numeric_level,
    )
    
    # Build processor chain
    shared_processors = [
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]
    
    if include_timestamp:
        shared_processors.insert(0, structlog.processors.TimeStamper(fmt="iso"))
    
    if include_caller:
        shared_processors.append(structlog.processors.CallsiteParameterAdder(
            {
                structlog.processors.CallsiteParameter.FILENAME,
                structlog.processors.CallsiteParameter.FUNC_NAME,
                structlog.processors.CallsiteParameter.LINENO,
            }
        ))
    
    # Configure structlog
    if json_format:
        # JSON output for production
        renderer = structlog.processors.JSONRenderer()
    else:
        # Console-friendly output for development
        renderer = structlog.dev.ConsoleRenderer()
    
    structlog.configure(
        processors=shared_processors + [
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Configure formatter for stdlib integration
    formatter = ProcessorFormatter(
        processor=renderer,
        foreign_pre_chain=shared_processors,
    )
    
    # Setup console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(numeric_level)
    
    # Get root logger and configure
    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(console_handler)
    root_logger.setLevel(numeric_level)
    
    # Setup file handler if requested
    if log_file:
        file_path = Path(log_file)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        file_handler.setLevel(numeric_level)
        root_logger.addHandler(file_handler)
    
    _configured = True
    
    # Create and return logger
    logger = structlog.get_logger()
    logger.info(
        "logging_configured",
        log_level=log_level,
        log_file=log_file,
        json_format=json_format
    )
    
    return logger


def get_logger(name: Optional[str] = None) -> BoundLogger:
    """
    Get a configured logger instance.
    
    If logging hasn't been configured yet, sets up with defaults.
    
    Args:
        name: Optional logger name (typically __name__)
        
    Returns:
        Configured BoundLogger instance
        
    Example:
        >>> logger = get_logger(__name__)
        >>> logger.info("processing_started", item_count=100)
    """
    global _configured
    
    if not _configured:
        # Configure with defaults if not already done
        setup_logging()
    
    # Get logger with optional name binding
    logger = structlog.get_logger(name)
    
    if name:
        logger = logger.bind(logger_name=name)
    
    return logger


def bind_context(**kwargs: Any) -> None:
    """
    Bind context variables to all subsequent log entries.
    
    Useful for adding request ID, user ID, project ID, etc.
    to all logs in a specific context.
    
    Args:
        **kwargs: Key-value pairs to bind to logger context
        
    Example:
        >>> bind_context(project_id="proj_123", agent_id="design-agent")
        >>> logger.info("processing_started")  # Will include project_id and agent_id
    """
    structlog.contextvars.bind_contextvars(**kwargs)


def unbind_context(*keys: str) -> None:
    """
    Unbind context variables.
    
    Args:
        *keys: Keys to unbind from context
        
    Example:
        >>> unbind_context("project_id", "agent_id")
    """
    structlog.contextvars.unbind_contextvars(*keys)


def clear_context() -> None:
    """
    Clear all context variables.
    
    Example:
        >>> clear_context()
    """
    structlog.contextvars.clear_contextvars()


class LoggerContext:
    """
    Context manager for temporary logger context binding.
    
    Automatically binds context on entry and unbinds on exit.
    
    Example:
        >>> with LoggerContext(project_id="proj_123", agent_id="agent_1"):
        ...     logger.info("processing")  # Includes project_id and agent_id
        >>> logger.info("done")  # Context removed
    """
    
    def __init__(self, **kwargs: Any):
        """
        Initialize context manager.
        
        Args:
            **kwargs: Context variables to bind
        """
        self.context = kwargs
        self.keys = list(kwargs.keys())
    
    def __enter__(self):
        """Bind context on entry."""
        bind_context(**self.context)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Unbind context on exit."""
        unbind_context(*self.keys)


# Pre-configured logger instances for common use cases

def get_agent_logger(agent_id: str, project_id: Optional[str] = None) -> BoundLogger:
    """
    Get logger configured for agent context.
    
    Args:
        agent_id: Agent identifier
        project_id: Optional project identifier
        
    Returns:
        Logger with agent context bound
        
    Example:
        >>> logger = get_agent_logger("design-agent", "proj_123")
        >>> logger.info("design_started")
    """
    logger = get_logger(agent_id)
    logger = logger.bind(agent_id=agent_id)
    
    if project_id:
        logger = logger.bind(project_id=project_id)
    
    return logger


def get_project_logger(project_id: str) -> BoundLogger:
    """
    Get logger configured for project context.
    
    Args:
        project_id: Project identifier
        
    Returns:
        Logger with project context bound
        
    Example:
        >>> logger = get_project_logger("proj_123")
        >>> logger.info("phase_started", phase="DESIGN")
    """
    logger = get_logger()
    return logger.bind(project_id=project_id)


def log_execution_time(logger: BoundLogger, operation: str):
    """
    Decorator to log execution time of a function.
    
    Args:
        logger: Logger instance to use
        operation: Operation name for logging
        
    Example:
        >>> @log_execution_time(logger, "data_processing")
        >>> def process_data():
        ...     # processing logic
        ...     pass
    """
    import time
    from functools import wraps
    
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            
            logger.debug(
                "operation_started",
                operation=operation,
                function=func.__name__
            )
            
            try:
                result = func(*args, **kwargs)
                
                execution_time_ms = int((time.time() - start_time) * 1000)
                
                logger.info(
                    "operation_completed",
                    operation=operation,
                    function=func.__name__,
                    execution_time_ms=execution_time_ms
                )
                
                return result
                
            except Exception as e:
                execution_time_ms = int((time.time() - start_time) * 1000)
                
                logger.error(
                    "operation_failed",
                    operation=operation,
                    function=func.__name__,
                    execution_time_ms=execution_time_ms,
                    error=str(e),
                    error_type=type(e).__name__
                )
                raise
        
        return wrapper
    return decorator


def log_async_execution_time(logger: BoundLogger, operation: str):
    """
    Decorator to log execution time of an async function.
    
    Args:
        logger: Logger instance to use
        operation: Operation name for logging
        
    Example:
        >>> @log_async_execution_time(logger, "async_processing")
        >>> async def process_data():
        ...     # async processing logic
        ...     pass
    """
    import time
    from functools import wraps
    import asyncio
    
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            
            logger.debug(
                "async_operation_started",
                operation=operation,
                function=func.__name__
            )
            
            try:
                result = await func(*args, **kwargs)
                
                execution_time_ms = int((time.time() - start_time) * 1000)
                
                logger.info(
                    "async_operation_completed",
                    operation=operation,
                    function=func.__name__,
                    execution_time_ms=execution_time_ms
                )
                
                return result
                
            except Exception as e:
                execution_time_ms = int((time.time() - start_time) * 1000)
                
                logger.error(
                    "async_operation_failed",
                    operation=operation,
                    function=func.__name__,
                    execution_time_ms=execution_time_ms,
                    error=str(e),
                    error_type=type(e).__name__
                )
                raise
        
        return wrapper
    return decorator


# Example usage and configuration templates

def configure_for_production() -> BoundLogger:
    """
    Configure logging for production environment.
    
    Returns:
        Production-configured logger
    """
    return setup_logging(
        log_level="INFO",
        log_file="logs/production.log",
        json_format=True,
        include_timestamp=True,
        include_caller=False
    )


def configure_for_development() -> BoundLogger:
    """
    Configure logging for development environment.
    
    Returns:
        Development-configured logger
    """
    return setup_logging(
        log_level="DEBUG",
        log_file=None,
        json_format=False,
        include_timestamp=True,
        include_caller=True
    )


def configure_for_testing() -> BoundLogger:
    """
    Configure logging for testing environment.
    
    Returns:
        Test-configured logger
    """
    return setup_logging(
        log_level="WARNING",
        log_file=None,
        json_format=False,
        include_timestamp=False,
        include_caller=False
    )


# TODO: Add log aggregation support (e.g., to Azure Monitor, CloudWatch)
# TODO: Add log sampling for high-volume scenarios
# TODO: Add sensitive data masking/redaction
# TODO: Add log compression for file outputs
# TODO: Add log rotation configuration
# TODO: Add correlation ID propagation utilities
# TODO: Add metrics extraction from logs
