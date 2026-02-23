# ?? Quick Start Guide - Common Libraries

## ? Installation (5 minutes)

### 1. Install Dependencies

```bash
cd c:\Projects\sdlc-agent-system

# Create virtual environment (recommended)
python -m venv venv
.\venv\Scripts\activate

# Install common library dependencies
pip install -r common\requirements.txt

# Verify installation
python -c "import asyncpg, redis, structlog, pydantic; print('? All dependencies installed')"
```

### 2. Setup PostgreSQL

```bash
# Start PostgreSQL (if using Docker)
docker run --name sdlc-postgres -e POSTGRES_PASSWORD=password -e POSTGRES_DB=sdlc_agents -p 5432:5432 -d postgres:15

# Initialize schema
psql -U postgres -h localhost -d sdlc_agents -f common\schema.sql

# Or on Windows with pgAdmin, execute common\schema.sql
```

### 3. Setup Redis

```bash
# Start Redis (if using Docker)
docker run --name sdlc-redis -p 6379:6379 -d redis:7

# Verify Redis is running
redis-cli ping
# Should return: PONG
```

### 4. Setup Azure Service Bus

**Option A: Use Azure Portal**
1. Go to [Azure Portal](https://portal.azure.com)
2. Create Service Bus Namespace
3. Create queues: `orchestrator-queue`, `design-queue`, `build-queue`, `test-queue`
4. Copy connection string from "Shared access policies"

**Option B: Use Azure CLI**
```bash
# Login
az login

# Create resource group
az group create --name sdlc-agents-rg --location eastus

# Create Service Bus namespace
az servicebus namespace create --name sdlc-agents-sb --resource-group sdlc-agents-rg --location eastus --sku Standard

# Create queues
az servicebus queue create --name orchestrator-queue --namespace-name sdlc-agents-sb --resource-group sdlc-agents-rg
az servicebus queue create --name design-queue --namespace-name sdlc-agents-sb --resource-group sdlc-agents-rg

# Get connection string
az servicebus namespace authorization-rule keys list --name RootManageSharedAccessKey --namespace-name sdlc-agents-sb --resource-group sdlc-agents-rg --query primaryConnectionString -o tsv
```

### 5. Configure Environment

```bash
# Copy example config
copy common\.env.example .env

# Edit .env with your values
notepad .env
```

**Minimum required configuration:**
```env
AZURE_SERVICE_BUS_CONNECTION_STRING="Endpoint=sb://..."
POSTGRES_HOST="localhost"
POSTGRES_PORT="5432"
POSTGRES_DATABASE="sdlc_agents"
POSTGRES_USER="postgres"
POSTGRES_PASSWORD="password"
REDIS_HOST="localhost"
REDIS_PORT="6379"
LOG_LEVEL="INFO"
```

### 6. Test Installation

```bash
# Run example
python common\example_usage.py
```

**Expected output:**
```
????????????????????????????????????????????????????????????????????????
?          SDLC AGENT SYSTEM - COMMON LIBRARIES EXAMPLE                ?
????????????????????????????????????????????????????????????????????????

========================================================================
STEP 1: Setup Logging
========================================================================
? Logging configured

========================================================================
STEP 2: Initialize Communication (MessageBroker + ContextStore)
========================================================================
? Context store connected

...

? All common libraries demonstrated:
   1. Structured logging (structlog)
   2. Message broker (Azure Service Bus)
   3. Context store (PostgreSQL + Redis)
   ...
```

---

## ?? Quick Usage Examples

### Send a Message

```python
from common.communication import MessageBroker
import asyncio
import os

async def send_example():
    async with MessageBroker(
        os.getenv("AZURE_SERVICE_BUS_CONNECTION_STRING"),
        "design-queue"
    ) as broker:
        await broker.send_message(
            to_agent="design-agent",
            payload={"action": "start", "project_id": "proj_123"}
        )
        print("? Message sent")

asyncio.run(send_example())
```

### Store Artifact

```python
from common.communication import ContextStore
import asyncio
import os

async def store_example():
    config = {
        "postgres_config": {
            "host": os.getenv("POSTGRES_HOST"),
            "port": 5432,
            "database": "sdlc_agents",
            "user": "postgres",
            "password": os.getenv("POSTGRES_PASSWORD")
        },
        "redis_config": {
            "host": os.getenv("REDIS_HOST"),
            "port": 6379
        }
    }
    
    async with ContextStore(**config) as store:
        artifact_id = await store.store_artifact(
            project_id="proj_123",
            phase="DESIGN",
            agent_id="design-agent",
            artifact_name="design.json",
            content_url="s3://bucket/design.json",
            artifact_type="DESIGN_FRONTEND",
            version="1.0.0",
            content_hash="sha256:abc...",
            size_bytes=1024
        )
        print(f"? Artifact stored: {artifact_id}")

asyncio.run(store_example())
```

### Log with Context

```python
from common.utils import setup_logging, get_logger, LoggerContext

# Setup once
logger = setup_logging("INFO")

# Use with context
with LoggerContext(project_id="proj_123", agent_id="design-agent"):
    logger.info("design_started", components=5)
    # {"event": "design_started", "project_id": "proj_123", "agent_id": "design-agent", "components": 5}
```

---

## ?? Troubleshooting

### Error: "Import 'azure.servicebus' could not be resolved"

**Solution:**
```bash
pip install azure-servicebus==7.11.4
```

### Error: "Connection to PostgreSQL failed"

**Solution:**
```bash
# Check PostgreSQL is running
docker ps | findstr postgres

# Check credentials in .env
notepad .env

# Test connection
psql -U postgres -h localhost -d sdlc_agents -c "SELECT 1;"
```

### Error: "Redis connection refused"

**Solution:**
```bash
# Check Redis is running
docker ps | findstr redis

# Or start Redis
docker start sdlc-redis

# Test connection
redis-cli -h localhost -p 6379 ping
```

### Error: "Module 'common' not found"

**Solution:**
```bash
# Make sure you're in project root
cd c:\Projects\sdlc-agent-system

# Run from project root
python common\example_usage.py

# Or add to PYTHONPATH
set PYTHONPATH=%CD%
python common\example_usage.py
```

---

## ?? Verify Installation

Run this verification script:

```python
# verify_installation.py
import asyncio
import os

async def verify():
    print("Checking dependencies...")
    
    try:
        import asyncpg
        print("? asyncpg")
    except ImportError:
        print("? asyncpg - Run: pip install asyncpg")
    
    try:
        import redis.asyncio
        print("? redis")
    except ImportError:
        print("? redis - Run: pip install redis[hiredis]")
    
    try:
        import structlog
        print("? structlog")
    except ImportError:
        print("? structlog - Run: pip install structlog")
    
    try:
        import pydantic
        print("? pydantic")
    except ImportError:
        print("? pydantic - Run: pip install pydantic")
    
    try:
        from azure.servicebus.aio import ServiceBusClient
        print("? azure-servicebus")
    except ImportError:
        print("? azure-servicebus - Run: pip install azure-servicebus")
    
    print("\nChecking services...")
    
    # Check PostgreSQL
    try:
        conn = await asyncpg.connect(
            host=os.getenv("POSTGRES_HOST", "localhost"),
            port=int(os.getenv("POSTGRES_PORT", "5432")),
            database=os.getenv("POSTGRES_DATABASE", "sdlc_agents"),
            user=os.getenv("POSTGRES_USER", "postgres"),
            password=os.getenv("POSTGRES_PASSWORD", "password"),
            timeout=5
        )
        await conn.close()
        print("? PostgreSQL connected")
    except Exception as e:
        print(f"? PostgreSQL - {e}")
    
    # Check Redis
    try:
        r = redis.Redis(
            host=os.getenv("REDIS_HOST", "localhost"),
            port=int(os.getenv("REDIS_PORT", "6379"))
        )
        await r.ping()
        await r.close()
        print("? Redis connected")
    except Exception as e:
        print(f"? Redis - {e}")
    
    print("\n? Installation verification complete")

if __name__ == "__main__":
    asyncio.run(verify())
```

Save as `verify_installation.py` and run:
```bash
python verify_installation.py
```

---

## ?? Next Steps

1. ? **Installation Complete** - All dependencies installed
2. ?? **Configure Services** - PostgreSQL, Redis, Azure Service Bus ready
3. ?? **Review Documentation** - Read `common/README.md`
4. ?? **Build First Agent** - Use common libraries in your agent
5. ?? **Run Tests** - `pytest common/tests/` (once tests are written)

---

## ?? Documentation

- **Full API docs**: `common/README.md`
- **Architecture**: `docs/MANIFESTO_GLOBALE.md`
- **Agent Registry**: `AGENT_REGISTRY.md`
- **Examples**: `common/example_usage.py`

---

## ?? Need Help?

Check existing documentation:
- `common/README.md` - Full API reference
- `PROJECT_STATUS.md` - Project status
- `IMPLEMENTATION_LOG.md` - Implementation notes

---

**Ready to build agents!** ??
