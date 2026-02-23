"""
Context store for persistent and ephemeral state management.

Combines PostgreSQL for durable storage and Redis for caching and
ephemeral state management.
"""

import asyncio
import hashlib
import json
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any, Tuple

import asyncpg
import redis.asyncio as redis
from redis.asyncio.lock import Lock as RedisLock

from ..utils.logging import get_logger

logger = get_logger(__name__)


class PostgreSQLStore:
    """
    PostgreSQL store for durable artifacts and project state.
    
    Manages projects, artifacts, phase history, and agent status with
    full ACID guarantees.
    """
    
    def __init__(
        self,
        host: str,
        port: int,
        database: str,
        user: str,
        password: str,
        min_pool_size: int = 5,
        max_pool_size: int = 20
    ) -> None:
        """
        Initialize PostgreSQL store.
        
        Args:
            host: PostgreSQL host
            port: PostgreSQL port
            database: Database name
            user: Database user
            password: Database password
            min_pool_size: Minimum connection pool size
            max_pool_size: Maximum connection pool size
        """
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.min_pool_size = min_pool_size
        self.max_pool_size = max_pool_size
        
        self._pool: Optional[asyncpg.Pool] = None
        
        logger.info("postgresql_store_initialized", database=database, host=host)
    
    async def connect(self) -> None:
        """Establish connection pool."""
        if self._pool is None:
            self._pool = await asyncpg.create_pool(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password,
                min_size=self.min_pool_size,
                max_size=self.max_pool_size
            )
            logger.info("postgresql_pool_created", database=self.database)
    
    async def close(self) -> None:
        """Close connection pool."""
        if self._pool:
            await self._pool.close()
            self._pool = None
            logger.info("postgresql_pool_closed")
    
    async def _execute(self, query: str, *args) -> str:
        """Execute query without returning results."""
        if not self._pool:
            await self.connect()
        
        async with self._pool.acquire() as conn:
            return await conn.execute(query, *args)
    
    async def _fetch(self, query: str, *args) -> List[Dict[str, Any]]:
        """Execute query and return all results."""
        if not self._pool:
            await self.connect()
        
        async with self._pool.acquire() as conn:
            rows = await conn.fetch(query, *args)
            return [dict(row) for row in rows]
    
    async def _fetchrow(self, query: str, *args) -> Optional[Dict[str, Any]]:
        """Execute query and return single result."""
        if not self._pool:
            await self.connect()
        
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(query, *args)
            return dict(row) if row else None
    
    async def _fetchval(self, query: str, *args) -> Any:
        """Execute query and return single value."""
        if not self._pool:
            await self.connect()
        
        async with self._pool.acquire() as conn:
            return await conn.fetchval(query, *args)
    
    async def create_project(
        self,
        project_id: str,
        name: str,
        description: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create new project.
        
        Args:
            project_id: Unique project identifier
            name: Project name
            description: Project description
            metadata: Optional project metadata
            
        Returns:
            Created project dict
        """
        query = """
            INSERT INTO projects (project_id, name, description, status, current_phase, metadata, created_at, updated_at)
            VALUES ($1, $2, $3, 'CREATED', 'DISCOVERY', $4, NOW(), NOW())
            RETURNING project_id, name, description, status, current_phase, metadata, created_at, updated_at
        """
        
        try:
            result = await self._fetchrow(
                query,
                project_id,
                name,
                description,
                json.dumps(metadata or {})
            )
            
            logger.info("project_created", project_id=project_id, name=name)
            return result
            
        except asyncpg.UniqueViolationError:
            logger.error("project_already_exists", project_id=project_id)
            raise ValueError(f"Project {project_id} already exists")
        except Exception as e:
            logger.error("project_creation_failed", error=str(e), project_id=project_id)
            raise
    
    async def get_project(self, project_id: str) -> Optional[Dict[str, Any]]:
        """
        Get project by ID.
        
        Args:
            project_id: Project identifier
            
        Returns:
            Project dict or None if not found
        """
        query = """
            SELECT project_id, name, description, status, current_phase, metadata, created_at, updated_at
            FROM projects
            WHERE project_id = $1
        """
        
        result = await self._fetchrow(query, project_id)
        
        if result:
            logger.debug("project_retrieved", project_id=project_id)
        else:
            logger.warning("project_not_found", project_id=project_id)
        
        return result
    
    async def update_project_status(
        self,
        project_id: str,
        status: str,
        phase: Optional[str] = None
    ) -> None:
        """
        Update project status and phase.
        
        Args:
            project_id: Project identifier
            status: New status (CREATED, IN_PROGRESS, COMPLETED, FAILED, etc.)
            phase: Optional new phase
        """
        if phase:
            query = """
                UPDATE projects
                SET status = $2, current_phase = $3, updated_at = NOW()
                WHERE project_id = $1
            """
            await self._execute(query, project_id, status, phase)
        else:
            query = """
                UPDATE projects
                SET status = $2, updated_at = NOW()
                WHERE project_id = $1
            """
            await self._execute(query, project_id, status)
        
        logger.info(
            "project_status_updated",
            project_id=project_id,
            status=status,
            phase=phase
        )
    
    async def store_artifact(
        self,
        project_id: str,
        phase: str,
        agent_id: str,
        artifact_name: str,
        content_url: str,
        artifact_type: str,
        version: str,
        content_hash: str,
        size_bytes: int,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Store artifact metadata.
        
        Args:
            project_id: Project identifier
            phase: SDLC phase
            agent_id: Agent that created artifact
            artifact_name: Artifact name
            content_url: URL or path to artifact content
            artifact_type: Type (REQUIREMENTS, DESIGN, CODE, etc.)
            version: Artifact version
            content_hash: SHA256 hash of content
            size_bytes: Artifact size in bytes
            metadata: Optional metadata
            
        Returns:
            Generated artifact_id
        """
        query = """
            INSERT INTO artifacts (
                project_id, phase, agent_id, artifact_name, artifact_type,
                content_url, version, content_hash, size_bytes, metadata, created_at
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, NOW())
            RETURNING artifact_id
        """
        
        try:
            artifact_id = await self._fetchval(
                query,
                project_id,
                phase,
                agent_id,
                artifact_name,
                artifact_type,
                content_url,
                version,
                content_hash,
                size_bytes,
                json.dumps(metadata or {})
            )
            
            logger.info(
                "artifact_stored",
                artifact_id=artifact_id,
                project_id=project_id,
                artifact_name=artifact_name,
                phase=phase
            )
            
            return str(artifact_id)
            
        except Exception as e:
            logger.error(
                "artifact_storage_failed",
                error=str(e),
                project_id=project_id,
                artifact_name=artifact_name
            )
            raise
    
    async def get_artifact(self, artifact_id: str) -> Optional[Dict[str, Any]]:
        """
        Get artifact by ID.
        
        Args:
            artifact_id: Artifact identifier
            
        Returns:
            Artifact dict or None if not found
        """
        query = """
            SELECT artifact_id, project_id, phase, agent_id, artifact_name,
                   artifact_type, content_url, version, content_hash,
                   size_bytes, metadata, created_at
            FROM artifacts
            WHERE artifact_id = $1
        """
        
        result = await self._fetchrow(query, int(artifact_id))
        
        if result:
            logger.debug("artifact_retrieved", artifact_id=artifact_id)
        else:
            logger.warning("artifact_not_found", artifact_id=artifact_id)
        
        return result
    
    async def get_artifacts_by_phase(
        self,
        project_id: str,
        phase: str
    ) -> List[Dict[str, Any]]:
        """
        Get all artifacts for project phase.
        
        Args:
            project_id: Project identifier
            phase: SDLC phase
            
        Returns:
            List of artifact dicts
        """
        query = """
            SELECT artifact_id, project_id, phase, agent_id, artifact_name,
                   artifact_type, content_url, version, content_hash,
                   size_bytes, metadata, created_at
            FROM artifacts
            WHERE project_id = $1 AND phase = $2
            ORDER BY created_at DESC
        """
        
        results = await self._fetch(query, project_id, phase)
        
        logger.debug(
            "artifacts_retrieved_by_phase",
            project_id=project_id,
            phase=phase,
            count=len(results)
        )
        
        return results
    
    async def store_phase_history(
        self,
        project_id: str,
        phase: str,
        status: str,
        started_at: datetime,
        completed_at: Optional[datetime] = None,
        agent_ids: Optional[List[str]] = None,
        error_message: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Store phase execution history.
        
        Args:
            project_id: Project identifier
            phase: SDLC phase name
            status: Phase status (STARTED, COMPLETED, FAILED)
            started_at: Phase start timestamp
            completed_at: Optional phase completion timestamp
            agent_ids: List of agents involved
            error_message: Optional error message if failed
            metadata: Optional phase metadata
        """
        query = """
            INSERT INTO phase_history (
                project_id, phase, status, started_at, completed_at,
                agent_ids, error_message, metadata
            )
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
        """
        
        await self._execute(
            query,
            project_id,
            phase,
            status,
            started_at,
            completed_at,
            agent_ids or [],
            error_message,
            json.dumps(metadata or {})
        )
        
        logger.info(
            "phase_history_stored",
            project_id=project_id,
            phase=phase,
            status=status
        )
    
    async def get_phase_history(self, project_id: str) -> List[Dict[str, Any]]:
        """
        Get phase execution history for project.
        
        Args:
            project_id: Project identifier
            
        Returns:
            List of phase history entries
        """
        query = """
            SELECT history_id, project_id, phase, status, started_at, completed_at,
                   agent_ids, error_message, metadata
            FROM phase_history
            WHERE project_id = $1
            ORDER BY started_at DESC
        """
        
        results = await self._fetch(query, project_id)
        
        logger.debug(
            "phase_history_retrieved",
            project_id=project_id,
            count=len(results)
        )
        
        return results
    
    async def update_agent_status(
        self,
        agent_id: str,
        status: str,
        current_project_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Update agent status.
        
        Args:
            agent_id: Agent identifier
            status: Agent status (IDLE, BUSY, ERROR, OFFLINE)
            current_project_id: Optional current project
            metadata: Optional agent metadata
        """
        query = """
            INSERT INTO agent_status (agent_id, status, current_project_id, metadata, updated_at)
            VALUES ($1, $2, $3, $4, NOW())
            ON CONFLICT (agent_id)
            DO UPDATE SET
                status = EXCLUDED.status,
                current_project_id = EXCLUDED.current_project_id,
                metadata = EXCLUDED.metadata,
                updated_at = NOW()
        """
        
        await self._execute(
            query,
            agent_id,
            status,
            current_project_id,
            json.dumps(metadata or {})
        )
        
        logger.debug(
            "agent_status_updated",
            agent_id=agent_id,
            status=status,
            project_id=current_project_id
        )
    
    async def get_agent_status(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """
        Get agent status.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Agent status dict or None if not found
        """
        query = """
            SELECT agent_id, status, current_project_id, metadata, updated_at
            FROM agent_status
            WHERE agent_id = $1
        """
        
        result = await self._fetchrow(query, agent_id)
        
        if result:
            logger.debug("agent_status_retrieved", agent_id=agent_id)
        else:
            logger.warning("agent_status_not_found", agent_id=agent_id)
        
        return result


class RedisStore:
    """
    Redis store for ephemeral state and caching.
    
    Provides fast access to temporary state, distributed locks,
    and caching layer.
    """
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 6379,
        db: int = 0,
        password: Optional[str] = None,
        default_ttl: int = 3600
    ) -> None:
        """
        Initialize Redis store.
        
        Args:
            host: Redis host
            port: Redis port
            db: Redis database number
            password: Optional Redis password
            default_ttl: Default TTL for keys (seconds)
        """
        self.host = host
        self.port = port
        self.db = db
        self.password = password
        self.default_ttl = default_ttl
        
        self._client: Optional[redis.Redis] = None
        
        logger.info("redis_store_initialized", host=host, port=port, db=db)
    
    async def connect(self) -> None:
        """Establish Redis connection."""
        if self._client is None:
            self._client = redis.Redis(
                host=self.host,
                port=self.port,
                db=self.db,
                password=self.password,
                decode_responses=True
            )
            # Test connection
            await self._client.ping()
            logger.info("redis_connected")
    
    async def close(self) -> None:
        """Close Redis connection."""
        if self._client:
            await self._client.close()
            self._client = None
            logger.info("redis_closed")
    
    async def set_project_state(
        self,
        project_id: str,
        key: str,
        value: Any,
        ttl: Optional[int] = None
    ) -> None:
        """
        Set project-specific state.
        
        Args:
            project_id: Project identifier
            key: State key
            value: State value (will be JSON serialized)
            ttl: Time to live in seconds (uses default if None)
        """
        if not self._client:
            await self.connect()
        
        redis_key = f"project:{project_id}:state:{key}"
        ttl = ttl or self.default_ttl
        
        await self._client.setex(
            redis_key,
            ttl,
            json.dumps(value)
        )
        
        logger.debug(
            "project_state_set",
            project_id=project_id,
            key=key,
            ttl=ttl
        )
    
    async def get_project_state(
        self,
        project_id: str,
        key: str
    ) -> Optional[Any]:
        """
        Get project-specific state.
        
        Args:
            project_id: Project identifier
            key: State key
            
        Returns:
            State value or None if not found
        """
        if not self._client:
            await self.connect()
        
        redis_key = f"project:{project_id}:state:{key}"
        value = await self._client.get(redis_key)
        
        if value:
            logger.debug("project_state_retrieved", project_id=project_id, key=key)
            return json.loads(value)
        else:
            logger.debug("project_state_not_found", project_id=project_id, key=key)
            return None
    
    async def set_agent_state(
        self,
        agent_id: str,
        status: str,
        current_project: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Set agent ephemeral state.
        
        Args:
            agent_id: Agent identifier
            status: Agent status
            current_project: Optional current project
            metadata: Optional metadata
        """
        if not self._client:
            await self.connect()
        
        redis_key = f"agent:{agent_id}:state"
        state = {
            "status": status,
            "current_project": current_project,
            "metadata": metadata or {},
            "updated_at": datetime.utcnow().isoformat()
        }
        
        await self._client.setex(
            redis_key,
            self.default_ttl,
            json.dumps(state)
        )
        
        logger.debug("agent_state_set", agent_id=agent_id, status=status)
    
    async def get_agent_state(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """
        Get agent ephemeral state.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Agent state dict or None if not found
        """
        if not self._client:
            await self.connect()
        
        redis_key = f"agent:{agent_id}:state"
        value = await self._client.get(redis_key)
        
        if value:
            logger.debug("agent_state_retrieved", agent_id=agent_id)
            return json.loads(value)
        else:
            logger.debug("agent_state_not_found", agent_id=agent_id)
            return None
    
    async def acquire_lock(
        self,
        lock_name: str,
        timeout: int = 60,
        blocking_timeout: int = 10
    ) -> Tuple[bool, Optional[RedisLock]]:
        """
        Acquire distributed lock.
        
        Args:
            lock_name: Lock identifier
            timeout: Lock timeout (seconds)
            blocking_timeout: Max time to wait for lock (seconds)
            
        Returns:
            Tuple of (acquired: bool, lock: Optional[RedisLock])
        """
        if not self._client:
            await self.connect()
        
        lock = self._client.lock(
            f"lock:{lock_name}",
            timeout=timeout,
            blocking_timeout=blocking_timeout
        )
        
        try:
            acquired = await lock.acquire(blocking=True, blocking_timeout=blocking_timeout)
            
            if acquired:
                logger.debug("lock_acquired", lock_name=lock_name)
                return True, lock
            else:
                logger.warning("lock_acquisition_failed", lock_name=lock_name)
                return False, None
                
        except redis.LockError as e:
            logger.error("lock_error", error=str(e), lock_name=lock_name)
            return False, None
    
    async def release_lock(self, lock: RedisLock) -> None:
        """
        Release distributed lock.
        
        Args:
            lock: RedisLock instance
        """
        try:
            await lock.release()
            logger.debug("lock_released")
        except redis.LockError as e:
            logger.warning("lock_release_failed", error=str(e))
    
    async def cache_set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None
    ) -> None:
        """
        Set cache value.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live (seconds)
        """
        if not self._client:
            await self.connect()
        
        redis_key = f"cache:{key}"
        ttl = ttl or self.default_ttl
        
        await self._client.setex(redis_key, ttl, json.dumps(value))
        logger.debug("cache_set", key=key, ttl=ttl)
    
    async def cache_get(self, key: str) -> Optional[Any]:
        """
        Get cache value.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found/expired
        """
        if not self._client:
            await self.connect()
        
        redis_key = f"cache:{key}"
        value = await self._client.get(redis_key)
        
        if value:
            logger.debug("cache_hit", key=key)
            return json.loads(value)
        else:
            logger.debug("cache_miss", key=key)
            return None


class ContextStore:
    """
    Unified context store facade.
    
    Combines PostgreSQL for durable storage and Redis for ephemeral state
    with a single unified interface.
    """
    
    def __init__(
        self,
        postgres_config: Dict[str, Any],
        redis_config: Dict[str, Any]
    ) -> None:
        """
        Initialize context store.
        
        Args:
            postgres_config: PostgreSQL configuration dict
            redis_config: Redis configuration dict
        """
        self.postgres = PostgreSQLStore(**postgres_config)
        self.redis = RedisStore(**redis_config)
        
        logger.info("context_store_initialized")
    
    async def connect(self) -> None:
        """Connect to both stores."""
        await asyncio.gather(
            self.postgres.connect(),
            self.redis.connect()
        )
        logger.info("context_store_connected")
    
    async def close(self) -> None:
        """Close both stores."""
        await asyncio.gather(
            self.postgres.close(),
            self.redis.close()
        )
        logger.info("context_store_closed")
    
    # Delegate methods to appropriate store
    create_project = lambda self, *args, **kwargs: self.postgres.create_project(*args, **kwargs)
    get_project = lambda self, *args, **kwargs: self.postgres.get_project(*args, **kwargs)
    update_project_status = lambda self, *args, **kwargs: self.postgres.update_project_status(*args, **kwargs)
    store_artifact = lambda self, *args, **kwargs: self.postgres.store_artifact(*args, **kwargs)
    get_artifact = lambda self, *args, **kwargs: self.postgres.get_artifact(*args, **kwargs)
    get_artifacts_by_phase = lambda self, *args, **kwargs: self.postgres.get_artifacts_by_phase(*args, **kwargs)
    store_phase_history = lambda self, *args, **kwargs: self.postgres.store_phase_history(*args, **kwargs)
    get_phase_history = lambda self, *args, **kwargs: self.postgres.get_phase_history(*args, **kwargs)
    update_agent_status = lambda self, *args, **kwargs: self.postgres.update_agent_status(*args, **kwargs)
    get_agent_status = lambda self, *args, **kwargs: self.postgres.get_agent_status(*args, **kwargs)
    
    set_project_state = lambda self, *args, **kwargs: self.redis.set_project_state(*args, **kwargs)
    get_project_state = lambda self, *args, **kwargs: self.redis.get_project_state(*args, **kwargs)
    set_agent_state = lambda self, *args, **kwargs: self.redis.set_agent_state(*args, **kwargs)
    get_agent_state = lambda self, *args, **kwargs: self.redis.get_agent_state(*args, **kwargs)
    acquire_lock = lambda self, *args, **kwargs: self.redis.acquire_lock(*args, **kwargs)
    release_lock = lambda self, *args, **kwargs: self.redis.release_lock(*args, **kwargs)
    cache_set = lambda self, *args, **kwargs: self.redis.cache_set(*args, **kwargs)
    cache_get = lambda self, *args, **kwargs: self.redis.cache_get(*args, **kwargs)
    
    async def __aenter__(self):
        """Async context manager entry."""
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()


# TODO: Add unit tests for PostgreSQLStore
# TODO: Add unit tests for RedisStore
# TODO: Add integration tests with real databases
# TODO: Add database migration scripts
# TODO: Add connection pooling metrics
# TODO: Add query performance monitoring
