# Common Libraries for SDLC Agent System

Production-ready common libraries for the multi-agent SDLC automation system.

## ?? Components

### 1. Communication Layer (`common/communication/`)

#### **MessageBroker**
Async wrapper for Azure Service Bus with support for:
- Send/receive messages
- Topic subscriptions
- Message acknowledgment
- Dead-letter queue handling
- Connection pooling

**Usage:**
```python
from common.communication import MessageBroker

async with MessageBroker(connection_string, "agent-queue") as broker:
    # Send message
    await broker.send_message(
        to_agent="design-agent",
        payload={"action": "start_design", "layer": "frontend"}
    )
    
    # Receive message
    message = await broker.receive_message(timeout=30)
    if message:
        await broker.acknowledge_message(message["_raw_message"])
```

#### **ContextStore**
Unified facade for PostgreSQL (durable) + Redis (ephemeral) storage:
- Project and artifact management
- Agent status tracking
- Distributed locking
- Caching layer

**Usage:**
```python
from common.communication import ContextStore

async with ContextStore(postgres_config, redis_config) as store:
    # Create project
    project = await store.create_project("proj_123", "TODO App", "Simple todo application")
    
    # Store artifact
    artifact_id = await store.store_artifact(
        project_id="proj_123",
        phase="DESIGN",
        agent_id="design-agent",
        artifact_name="frontend-design.json",
        content_url="s3://bucket/design.json",
        artifact_type="DESIGN_FRONTEND",
        version="1.0.0",
        content_hash="sha256:abc...",
        size_bytes=1024
    )
    
    # Acquire distributed lock
    acquired, lock = await store.acquire_lock("design-lock")
    if acquired:
        # ... critical section ...
        await store.release_lock(lock)
```

---

### 2. Protocol Layer (`common/protocols/`)

#### **HandoffProtocol**
Standardized message protocol with Pydantic validation:
- Phase start/complete messages
- Error messages
- Approval requests
- Message validation

**Usage:**
```python
from common.protocols import HandoffProtocol, PhaseStatus

# Create phase complete message
message = HandoffProtocol.create_phase_complete_message(
    from_agent="design-agent-frontend",
    to_agent="orchestrator",
    project_id="proj_123",
    phase="DESIGN_FRONTEND",
    status=PhaseStatus.COMPLETED,
    artifacts=[{
        "artifact_id": "art_123",
        "artifact_type": "DESIGN_FRONTEND",
        "artifact_name": "frontend-design.json",
        "content_url": "s3://...",
        "version": "1.0.0",
        "content_hash": "sha256:...",
        "size_bytes": 1024
    }],
    context={"components": 15, "pages": 8},
    next_actions=["BUILD_FRONTEND"],
    execution_time_ms=45000
)

# Serialize to JSON
message_json = message.json()

# Parse and validate
parsed = HandoffProtocol.parse_message(message_json)
```

#### **Error Handling**
Production-ready error handling patterns:
- **RetryPolicy**: Exponential backoff with jitter
- **CircuitBreaker**: Prevent cascading failures
- **ErrorEscalator**: Classify and escalate errors

**Usage:**
```python
from common.protocols import RetryPolicy, CircuitBreaker, ErrorEscalator

# Retry with exponential backoff
retry_policy = RetryPolicy(max_retries=3, base_delay=5.0)

async def unreliable_operation():
    # ... may fail ...
    pass

result = await retry_policy.execute(unreliable_operation)

# Circuit breaker
breaker = CircuitBreaker(failure_threshold=5, timeout=30)

@breaker
async def external_api_call():
    # ... may fail repeatedly ...
    pass

# Error classification
escalator = ErrorEscalator()
severity = escalator.classify_error(error)
if escalator.should_escalate(severity, retry_count=3):
    await escalator.escalate(project_id, agent_id, error, severity, context)
```

---

### 3. Data Models (`common/models/`)

#### **SDLC Artifacts**
Pydantic models for all artifact types:
- `Requirement`, `RequirementsDocument`
- `ProjectPlan`, `Milestone`, `TaskBreakdown`
- `DesignArtifact` (per layer)
- `CodeArtifact` (per layer)
- `TestResult`, `TestCase`

**Usage:**
```python
from common.models import RequirementsDocument, Requirement, Priority

# Create requirements document
req_doc = RequirementsDocument(
    project_name="TODO App",
    project_description="Simple todo application with Angular frontend",
    requirements=[
        Requirement(
            title="User Authentication",
            description="Users must be able to register and log in",
            priority=Priority.HIGH,
            category="FUNCTIONAL",
            acceptance_criteria=[
                "Email/password authentication",
                "JWT token-based sessions"
            ]
        )
    ],
    technical_constraints={
        "frontend": "Angular 17+",
        "backend": ".NET 8",
        "database": "PostgreSQL 15+"
    }
)

# Validate and serialize
doc_json = req_doc.json()
```

#### **Agent Messages**
Rich message models with execution metadata:
- `AgentContext`: Execution context
- `ExecutionMetadata`: Timing, model usage, tokens
- `AgentRequest/Response/Notification`

---

### 4. Utilities (`common/utils/`)

#### **Structured Logging**
Production-grade logging with structlog:

**Usage:**
```python
from common.utils import setup_logging, get_logger, LoggerContext

# Setup (call once at startup)
setup_logging(log_level="INFO", log_file="logs/agent.log", json_format=True)

# Get logger
logger = get_logger(__name__)

# Structured logging
logger.info(
    "phase_started",
    project_id="proj_123",
    phase="DESIGN",
    agent_id="design-agent"
)

# Context binding
with LoggerContext(project_id="proj_123", agent_id="design-agent"):
    logger.info("processing")  # Automatically includes context
```

#### **Validation**
Data integrity and state validation:

**Usage:**
```python
from common.utils import calculate_hash, verify_integrity, validate_state_transition

# Calculate hash
content = "Hello, World!"
hash_value = calculate_hash(content, algorithm="sha256")

# Verify integrity
is_valid = verify_integrity(content, expected_hash, algorithm="sha256")

# Validate state transitions
validate_state_transition("CREATED", "IN_PROGRESS")  # OK
validate_state_transition("COMPLETED", "IN_PROGRESS")  # Raises ValidationError
```

---

## ?? Installation

```bash
# Install dependencies
pip install -r common/requirements.txt

# Or install in development mode
pip install -e .
```

---

## ?? Configuration

All libraries use environment variables for configuration:

```bash
# Azure Service Bus
AZURE_SERVICE_BUS_CONNECTION_STRING="Endpoint=sb://..."

# PostgreSQL
POSTGRES_HOST="localhost"
POSTGRES_PORT="5432"
POSTGRES_DATABASE="sdlc_agents"
POSTGRES_USER="agent_user"
POSTGRES_PASSWORD="secure_password"

# Redis
REDIS_HOST="localhost"
REDIS_PORT="6379"
REDIS_PASSWORD=""  # Optional

# Logging
LOG_LEVEL="INFO"
LOG_FILE="logs/agent.log"
LOG_FORMAT="json"  # or "console"
```

**Example `.env` file:**
```bash
# See .env.template in project root
```

---

## ??? Database Schema

Initialize PostgreSQL with the schema in `common/schema.sql`:

```bash
psql -U agent_user -d sdlc_agents -f common/schema.sql
```

---

## ?? Testing

```bash
# Run unit tests
pytest common/tests/ -v

# With coverage
pytest common/tests/ --cov=common --cov-report=html

# Run specific test
pytest common/tests/test_message_broker.py -v
```

---

## ?? Architecture

```
Communication Flow:
???????????????      ????????????????????      ???????????????
?   Agent A   ????????  MessageBroker   ????????   Agent B   ?
???????????????      ? (Azure Service   ?      ???????????????
                     ?      Bus)         ?
                     ????????????????????
                              ?
                              ?
                     ????????????????????
                     ?  ContextStore    ?
                     ?  ????????????    ?
                     ?  ?PostgreSQL?    ?
                     ?  ????????????    ?
                     ?  ????????????    ?
                     ?  ?  Redis   ?    ?
                     ?  ????????????    ?
                     ????????????????????

Data Flow:
Agent generates artifact ? Store in PostgreSQL ? Publish ArtifactReference via message ? Next agent retrieves
```

---

## ?? Security

- All sensitive credentials via environment variables
- Content integrity verification with SHA256
- Distributed locks for critical sections
- Message acknowledgment prevents data loss
- Circuit breaker prevents resource exhaustion

---

## ? Performance

- Async/await throughout for high concurrency
- Connection pooling (PostgreSQL: 5-20, Service Bus: managed)
- Redis caching reduces database load
- Message batching support (TODO)
- Efficient file hashing with streaming

---

## ?? Development Guidelines

1. **Type hints everywhere** - Enable mypy strict mode
2. **Docstrings** - Google style for all public APIs
3. **Logging** - Use structured logging, avoid print()
4. **Error handling** - Always use try/except with specific exceptions
5. **Testing** - Aim for 80%+ coverage
6. **Async** - Use async/await for all I/O operations

---

## ?? Troubleshooting

**Connection errors to Azure Service Bus:**
- Check `AZURE_SERVICE_BUS_CONNECTION_STRING`
- Verify network connectivity
- Check queue/topic exists

**PostgreSQL connection failed:**
- Verify database exists: `psql -U agent_user -d sdlc_agents`
- Check schema initialized: `\dt` in psql
- Verify connection string

**Redis connection failed:**
- Check Redis is running: `redis-cli ping`
- Verify host/port configuration

**Import errors:**
- Install dependencies: `pip install -r common/requirements.txt`
- Check Python version: `python --version` (requires 3.11+)

---

## ?? Additional Resources

- [Azure Service Bus Documentation](https://learn.microsoft.com/en-us/azure/service-bus-messaging/)
- [asyncpg Documentation](https://magicstack.github.io/asyncpg/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [structlog Documentation](https://www.structlog.org/)

---

## ?? Contributing

See `../docs/CONTRIBUTING.md` for development guidelines.

---

## ?? License

Internal use only - Part of SDLC Agent System
