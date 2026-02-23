"""
Example usage of all common libraries.

Demonstrates how to use MessageBroker, ContextStore, HandoffProtocol,
error handling, models, logging, and validation together.
"""

import asyncio
import os
from datetime import datetime
from dotenv import load_dotenv

# Import common libraries
from common.communication import MessageBroker, ContextStore
from common.protocols import (
    HandoffProtocol,
    PhaseStatus,
    RetryPolicy,
    CircuitBreaker,
    ErrorEscalator,
)
from common.models import (
    RequirementsDocument,
    Requirement,
    Priority,
    DesignArtifact,
)
from common.utils import (
    setup_logging,
    get_logger,
    LoggerContext,
    calculate_hash,
    verify_integrity,
    validate_state_transition,
)

# Load environment variables
load_dotenv()


async def example_agent_workflow():
    """
    Example workflow demonstrating all common libraries.
    
    Simulates a design agent receiving a message, processing work,
    storing artifacts, and sending completion message.
    """
    
    # 1. SETUP LOGGING
    print("=" * 70)
    print("STEP 1: Setup Logging")
    print("=" * 70)
    
    logger = setup_logging(
        log_level="INFO",
        log_file="logs/example.log",
        json_format=False  # Console-friendly for demo
    )
    
    logger.info("example_workflow_started", agent_id="design-agent-frontend")
    
    # 2. INITIALIZE COMMUNICATION LAYER
    print("\n" + "=" * 70)
    print("STEP 2: Initialize Communication (MessageBroker + ContextStore)")
    print("=" * 70)
    
    # Configuration from environment
    service_bus_conn = os.getenv("AZURE_SERVICE_BUS_CONNECTION_STRING", "")
    
    postgres_config = {
        "host": os.getenv("POSTGRES_HOST", "localhost"),
        "port": int(os.getenv("POSTGRES_PORT", "5432")),
        "database": os.getenv("POSTGRES_DATABASE", "sdlc_agents"),
        "user": os.getenv("POSTGRES_USER", "agent_user"),
        "password": os.getenv("POSTGRES_PASSWORD", "password"),
    }
    
    redis_config = {
        "host": os.getenv("REDIS_HOST", "localhost"),
        "port": int(os.getenv("REDIS_PORT", "6379")),
        "password": os.getenv("REDIS_PASSWORD", None),
    }
    
    # NOTE: In real usage, check if services are available
    if not service_bus_conn:
        logger.warning("azure_service_bus_not_configured", 
                      message="Set AZURE_SERVICE_BUS_CONNECTION_STRING")
        print("\n??  Azure Service Bus not configured - skipping message broker demo")
        return
    
    # 3. CREATE PROJECT AND ARTIFACTS
    print("\n" + "=" * 70)
    print("STEP 3: Create Project and Artifacts")
    print("=" * 70)
    
    async with ContextStore(postgres_config, redis_config) as store:
        
        # Create project
        project_id = "proj_example_001"
        
        with LoggerContext(project_id=project_id):
            logger.info("creating_project", name="Example TODO App")
            
            try:
                project = await store.create_project(
                    project_id=project_id,
                    name="Example TODO App",
                    description="Demo project for common libraries",
                    metadata={"environment": "development"}
                )
                logger.info("project_created", project_id=project["project_id"])
                print(f"? Project created: {project['project_id']}")
                
            except Exception as e:
                if "already exists" in str(e):
                    logger.info("project_already_exists", project_id=project_id)
                    print(f"??  Project already exists: {project_id}")
                else:
                    raise
            
            # Update project status
            await store.update_project_status(
                project_id=project_id,
                status="IN_PROGRESS",
                phase="DESIGN_FRONTEND"
            )
            logger.info("project_status_updated", status="IN_PROGRESS")
            print("? Project status updated to IN_PROGRESS")
            
            # 4. VALIDATE STATE TRANSITION
            print("\n" + "=" * 70)
            print("STEP 4: Validate State Transition")
            print("=" * 70)
            
            try:
                validate_state_transition("IN_PROGRESS", "COMPLETED")
                print("? Valid transition: IN_PROGRESS ? COMPLETED")
            except Exception as e:
                logger.error("invalid_transition", error=str(e))
                print(f"? Invalid transition")
            
            # 5. CREATE DESIGN ARTIFACT
            print("\n" + "=" * 70)
            print("STEP 5: Create and Store Design Artifact")
            print("=" * 70)
            
            # Create design artifact using Pydantic model
            design = DesignArtifact(
                project_id=project_id,
                layer="FRONTEND",
                design_name="Angular Frontend Design",
                architecture_patterns=["Component-based", "Reactive"],
                technology_stack={
                    "framework": "Angular 17",
                    "language": "TypeScript",
                    "styling": "TailwindCSS"
                },
                component_hierarchy={
                    "app": {
                        "components": ["todo-list", "todo-item", "todo-form"],
                        "services": ["todo-service", "auth-service"]
                    }
                }
            )
            
            # Serialize to JSON
            design_json = design.json()
            
            # Calculate content hash
            content_hash = calculate_hash(design_json)
            logger.info("artifact_hash_calculated", hash=content_hash[:16] + "...")
            print(f"? Artifact hash calculated: {content_hash[:16]}...")
            
            # Verify integrity
            is_valid = verify_integrity(design_json, content_hash)
            print(f"? Integrity verified: {is_valid}")
            
            # Store artifact metadata
            artifact_id = await store.store_artifact(
                project_id=project_id,
                phase="DESIGN_FRONTEND",
                agent_id="design-agent-frontend",
                artifact_name="frontend-design.json",
                content_url=f"s3://artifacts/{project_id}/design-frontend.json",
                artifact_type="DESIGN_FRONTEND",
                version="1.0.0",
                content_hash=content_hash,
                size_bytes=len(design_json),
                metadata={"layers": 1, "components": 3}
            )
            
            logger.info("artifact_stored", artifact_id=artifact_id)
            print(f"? Artifact stored with ID: {artifact_id}")
            
            # 6. USE ERROR HANDLING PATTERNS
            print("\n" + "=" * 70)
            print("STEP 6: Error Handling Patterns")
            print("=" * 70)
            
            # Retry policy example
            retry_policy = RetryPolicy(max_retries=3, base_delay=1.0)
            
            async def unreliable_task():
                import random
                if random.random() < 0.3:  # 30% success rate
                    return "success"
                raise Exception("Temporary failure")
            
            try:
                result = await retry_policy.execute(unreliable_task)
                print(f"? Retry policy succeeded: {result}")
            except Exception as e:
                print(f"? Retry policy exhausted: {e}")
            
            # Circuit breaker example
            circuit_breaker = CircuitBreaker(failure_threshold=3, timeout=5)
            print(f"? Circuit breaker initialized: {circuit_breaker.state.value}")
            
            # Error escalation
            escalator = ErrorEscalator()
            test_error = Exception("Database connection timeout")
            severity = escalator.classify_error(test_error)
            print(f"? Error classified as: {severity.value}")
            
            # 7. CREATE HANDOFF MESSAGE
            print("\n" + "=" * 70)
            print("STEP 7: Create Handoff Protocol Message")
            print("=" * 70)
            
            # Create phase completion message
            completion_message = HandoffProtocol.create_phase_complete_message(
                from_agent="design-agent-frontend",
                to_agent="orchestrator",
                project_id=project_id,
                phase="DESIGN_FRONTEND",
                status=PhaseStatus.COMPLETED,
                artifacts=[{
                    "artifact_id": artifact_id,
                    "artifact_type": "DESIGN_FRONTEND",
                    "artifact_name": "frontend-design.json",
                    "content_url": f"s3://artifacts/{project_id}/design-frontend.json",
                    "version": "1.0.0",
                    "content_hash": content_hash,
                    "size_bytes": len(design_json)
                }],
                context={
                    "components_designed": 3,
                    "pages_designed": 1,
                    "design_patterns": ["Component-based", "Reactive"]
                },
                next_actions=["BUILD_FRONTEND"],
                execution_time_ms=45000
            )
            
            logger.info(
                "handoff_message_created",
                message_id=completion_message.message_id,
                phase=completion_message.phase
            )
            print(f"? Handoff message created: {completion_message.message_id}")
            print(f"   Phase: {completion_message.phase}")
            print(f"   Status: {completion_message.status.value}")
            print(f"   Artifacts: {len(completion_message.artifacts)}")
            
            # Validate message
            is_valid = HandoffProtocol.validate_message(completion_message.dict())
            print(f"? Message validation: {is_valid}")
            
            # 8. SEND MESSAGE VIA MESSAGE BROKER
            print("\n" + "=" * 70)
            print("STEP 8: Send Message via MessageBroker")
            print("=" * 70)
            
            async with MessageBroker(service_bus_conn, "orchestrator-queue") as broker:
                
                message_id = await broker.send_message(
                    to_agent="orchestrator",
                    payload=completion_message.dict(),
                    correlation_id=completion_message.correlation_id
                )
                
                logger.info("message_sent", message_id=message_id)
                print(f"? Message sent to orchestrator: {message_id}")
            
            # 9. STORE PHASE HISTORY
            print("\n" + "=" * 70)
            print("STEP 9: Store Phase History")
            print("=" * 70)
            
            await store.store_phase_history(
                project_id=project_id,
                phase="DESIGN_FRONTEND",
                status="COMPLETED",
                started_at=datetime.utcnow(),
                completed_at=datetime.utcnow(),
                agent_ids=["design-agent-frontend"],
                metadata={"execution_time_ms": 45000}
            )
            
            logger.info("phase_history_stored", phase="DESIGN_FRONTEND")
            print("? Phase history recorded")
            
            # 10. UPDATE AGENT STATUS
            print("\n" + "=" * 70)
            print("STEP 10: Update Agent Status")
            print("=" * 70)
            
            await store.update_agent_status(
                agent_id="design-agent-frontend",
                status="IDLE",
                current_project_id=None,
                metadata={"last_project": project_id}
            )
            
            logger.info("agent_status_updated", agent_id="design-agent-frontend")
            print("? Agent status updated to IDLE")
            
            # 11. RETRIEVE DATA
            print("\n" + "=" * 70)
            print("STEP 11: Retrieve Stored Data")
            print("=" * 70)
            
            # Get project
            retrieved_project = await store.get_project(project_id)
            print(f"? Retrieved project: {retrieved_project['name']}")
            print(f"   Status: {retrieved_project['status']}")
            print(f"   Phase: {retrieved_project['current_phase']}")
            
            # Get artifacts
            artifacts = await store.get_artifacts_by_phase(project_id, "DESIGN_FRONTEND")
            print(f"? Retrieved {len(artifacts)} artifacts from DESIGN_FRONTEND phase")
            
            # Get phase history
            history = await store.get_phase_history(project_id)
            print(f"? Retrieved {len(history)} phase history entries")
            
            # 12. USE DISTRIBUTED LOCK
            print("\n" + "=" * 70)
            print("STEP 12: Distributed Lock Demo")
            print("=" * 70)
            
            lock_acquired, lock = await store.acquire_lock(
                f"project:{project_id}:design",
                timeout=60
            )
            
            if lock_acquired:
                print("? Distributed lock acquired")
                # ... critical section ...
                await asyncio.sleep(0.1)
                await store.release_lock(lock)
                print("? Distributed lock released")
            else:
                print("? Failed to acquire lock")
    
    # 13. SUMMARY
    print("\n" + "=" * 70)
    print("WORKFLOW COMPLETED SUCCESSFULLY")
    print("=" * 70)
    print("\n? All common libraries demonstrated:")
    print("   1. Structured logging (structlog)")
    print("   2. Message broker (Azure Service Bus)")
    print("   3. Context store (PostgreSQL + Redis)")
    print("   4. Handoff protocol (Pydantic messages)")
    print("   5. Error handling (Retry, Circuit Breaker, Escalation)")
    print("   6. Data models (Artifacts, Requirements)")
    print("   7. Validation (Hash, Integrity, State transitions)")
    print("   8. Distributed locking (Redis)")
    print("\n?? Check logs/example.log for detailed structured logs")
    
    logger.info("example_workflow_completed", status="SUCCESS")


async def main():
    """Main entry point."""
    try:
        await example_agent_workflow()
    except Exception as e:
        print(f"\n? Error running example: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("""
????????????????????????????????????????????????????????????????????????
?                                                                      ?
?          SDLC AGENT SYSTEM - COMMON LIBRARIES EXAMPLE                ?
?                                                                      ?
?  This example demonstrates all common libraries working together:   ?
?  - Communication (MessageBroker, ContextStore)                       ?
?  - Protocols (Handoff, Error Handling)                               ?
?  - Models (Artifacts, Messages)                                      ?
?  - Utils (Logging, Validation)                                       ?
?                                                                      ?
????????????????????????????????????????????????????????????????????????
    """)
    
    asyncio.run(main())
