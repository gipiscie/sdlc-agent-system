# ?? MANIFESTO GLOBALE
## Sistema Multi-Agente AI per Automazione SDLC

**Version:** 1.0.0  
**Last Updated:** 2026-02-21  
**Status:** ?? Approved

---

## 1. Vision & Mission Statement

### ?? Vision

Creare un sistema intelligente di 17 agenti AI che automatizza l'intero Software Development Lifecycle (SDLC), dalla fase di Discovery all'esecuzione in produzione con monitoring continuo, generando applicazioni multi-layer production-ready con intervento umano minimo e strategicamente posizionato.

### ?? Mission

Accelerare drammaticamente il time-to-market per applicazioni enterprise riducendo effort manuale ripetitivo, garantendo qualità consistente del codice, e permettendo team di sviluppo di focalizzarsi su decisioni architetturali strategiche piuttosto che implementazione boilerplate.

### ?? Value Proposition

| Beneficio | Descrizione | Target Metric |
|-----------|-------------|---------------|
| **Time Reduction** | Riduzione 70-80% tempo sviluppo per progetti standard | 40h ? 10h |
| **Consistency** | Codice generato segue best practices e pattern consistenti | 100% |
| **Quality** | Test coverage automatico >70% per tutti i layer | >70% |
| **Documentation** | Documentazione completa generata automaticamente | 100% |
| **Scalability** | Sistema riutilizzabile per N progetti | ? |

### ? Scope - What's IN

- **Discovery & Requirements Analysis** (automated)
- **Project Planning & Estimation** (automated)
- **Multi-Layer Design** (Angular, .NET, PostgreSQL, Ionic)
- **Production-Ready Code Generation** (complete, compilable, tested)
- **Test Generation & Execution** (unit, integration, E2E)
- **CI/CD Pipeline Setup** (GitHub Actions to Azure)
- **Documentation Generation** (README, API docs, architecture diagrams)
- **Deployment to Azure** (App Services, Static Web Apps, PostgreSQL)
- **Monitoring & Alerting** (Application Insights, Azure Monitor)

### ? Scope - What's OUT

- **Complex Business Logic** (richiede domain expertise umano)
- **UI/UX Design Creativo** (wireframes sì, graphic design no)
- **Security Penetration Testing** (setup base sì, red team no)
- **Performance Tuning Avanzato** (ottimizzazione base sì, tuning estremo no)
- **Legacy Code Migration** (nuovo codice solo)
- **Non-Standard Tech Stacks** (solo Angular/.NET/PostgreSQL/Ionic al momento)

---

## 2. Architectural Principles

### ??? Core Principles

#### **Principle 1: Hybrid Orchestration Pattern**

**Definizione:** Sistema con orchestrator centrale che coordina agenti autonomi, combinando controllo centralizzato con autonomia distribuita.

```mermaid
graph TB
    H[Human Stakeholder] -->|Requirements| O[Orchestrator Agent]
    O -->|Coordinate| SA[Shared Agents]
    O -->|Coordinate| LA[Layer Agents]
    SA -->|Context| CS[Context Store]
    LA -->|Context| CS
    O -->|Monitor| CS
    CS -->|State| O
    
    style O fill:#ff6b6b,color:#fff
    style SA fill:#4ecdc4,color:#fff
    style LA fill:#45b7d1,color:#fff
    style CS fill:#f7b731,color:#fff
```

**Rationale:**
- Orchestrator gestisce workflow SDLC (sequential phases)
- Agents sono autonomous nella loro fase (self-contained logic)
- Human gates implementati a livello orchestrator
- Clear separation of concerns

#### **Principle 2: Separation of Concerns**

**Agent Types:**

1. **Orchestrator (1):** Workflow coordination, routing, state management
2. **Shared Agents (5):** Cross-layer operations (Discovery, Plan, Document, CI/CD, Monitor)
3. **Layer Agents (12):** Technology-specific operations (Design/Build/Test × 4 tech stacks)

**Rationale:** Ogni agente ha responsabilità chiara e non overlapping. Facilita testing, manutenzione, extensibility.

#### **Principle 3: Human-in-the-Loop**

**Philosophy:** Automazione completa con checkpoints umani strategici per decisioni critiche.

**Human Gate Points:**
- ? **After Discovery:** Validate requirements accuracy
- ? **After Plan:** Approve timeline and resource allocation
- ? **After Design:** Validate architecture decisions
- ? **On Critical Errors:** Escalation su failures repeatitive

**Rationale:** Balance tra velocità (automazione) e controllo (decisioni umane). Human approva "cosa" e "come", agent esegue "implementazione".

#### **Principle 4: Production-Ready Code Generation**

**Philosophy:** Build agents generano codice completo, compilabile, testabile, deployabile.

**Quality Standards:**
- ? Compila senza errori
- ? Passa linting e code quality checks
- ? Include unit tests con coverage >70%
- ? Include integration tests
- ? Segue design patterns (Clean Architecture, SOLID)
- ? Documentato (inline comments + README)

**Rationale:** Output deve essere production-grade, non prototype. Riduce post-generation manual work.

#### **Principle 5: Message-Driven Communication**

**Pattern:** Agents comunicano via message queue (Azure Service Bus) + shared context store (PostgreSQL + Redis).

**Benefits:**
- Async execution (parallel agents)
- Decoupling (agents don't call each other directly)
- Resilience (retry, dead-letter queue)
- Audit trail (message history)

#### **Principle 6: Context Store as Single Source of Truth**

**Pattern:** Tutti artifacts (requirements, design, code, tests) salvati in context store centralizzato.

**Storage Strategy:**
- **PostgreSQL:** Persistent artifacts (documents, metadata)
- **Redis:** Ephemeral state (current phase, agent status)
- **Azure Blob:** Large files (code archives, binaries)

**Benefits:**
- Consistency (tutti vedono stessa versione)
- Versioning (history degli artifacts)
- Recovery (replay da checkpoint)

---

## 3. Technology Matrix

### ?? Agent Distribution Across Phases & Layers

| Phase | Frontend (Angular) | Backend (.NET) | Database (PostgreSQL) | Mobile (Ionic) | Cross-Layer | Parallel |
|-------|-------------------|----------------|----------------------|----------------|-------------|----------|
| **Discovery** | - | - | - | - | `discovery_agent` | No (1 agent) |
| **Plan** | - | - | - | - | `plan_agent` | No (1 agent) |
| **Design** | `design_frontend_agent` | `design_backend_agent` | `design_database_agent` | `design_mobile_agent` | - | **Yes (4 parallel)** |
| **Build** | `build_frontend_agent` | `build_backend_agent` | `build_database_agent` | `build_mobile_agent` | - | **Yes (4 parallel)** |
| **Test** | `test_frontend_agent` | `test_backend_agent` | `test_database_agent` | `test_mobile_agent` | - | **Yes (4 parallel)** |
| **Document** | - | - | - | - | `document_agent` | No (1 agent) |
| **CI/CD** | - | - | - | - | `cicd_agent` | No (1 agent) |
| **Monitor** | - | - | - | - | `monitor_agent` | No (always-on) |

**Total: 17 Agents** (1 Orchestrator + 16 Specialists)

### ?? Execution Timeline (Parallel Optimization)

```mermaid
gantt
    title SDLC Workflow Timeline - Parallel Optimization
    dateFormat YYYY-MM-DD
    section Sequential
    Discovery           :d1, 2026-01-01, 30m
    [Human Gate 1]      :crit, g1, after d1, 10m
    Plan                :d2, after g1, 20m
    [Human Gate 2]      :crit, g2, after d2, 10m
    
    section Parallel Design
    Design Frontend     :d3a, after g2, 15m
    Design Backend      :d3b, after g2, 15m
    Design Database     :d3c, after g2, 15m
    Design Mobile       :d3d, after g2, 15m
    [Human Gate 3]      :crit, g3, after d3d, 10m
    
    section Parallel Build
    Build Frontend      :d4a, after g3, 30m
    Build Backend       :d4b, after g3, 30m
    Build Database      :d4c, after g3, 30m
    Build Mobile        :d4d, after g3, 30m
    
    section Parallel Test
    Test Frontend       :d5a, after d4d, 15m
    Test Backend        :d5b, after d4d, 15m
    Test Database       :d5c, after d4d, 15m
    Test Mobile         :d5d, after d4d, 15m
    
    section Sequential
    Document            :d6, after d5d, 10m
    CI/CD               :d7, after d6, 20m
    Monitor             :d8, after d7, 5m
```

**Performance Gain:** 
- **Without parallelization:** ~4h 30m (tutte fasi seriali)
- **With parallelization:** ~2h 30m (Design/Build/Test paralleli)
- **Speedup:** 1.8x (risparmiamo ~2 ore per progetto)

---

## 4. Workflow State Machine

### ?? SDLC State Diagram

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Discovery: Project Request
    Discovery --> PendingApproval1: Analysis Complete
    PendingApproval1 --> Plan: Approved
    PendingApproval1 --> Discovery: Rejected (iterate)
    
    Plan --> PendingApproval2: Plan Complete
    PendingApproval2 --> Design: Approved
    PendingApproval2 --> Plan: Rejected (iterate)
    
    Design --> PendingApproval3: Design Complete (4 agents)
    PendingApproval3 --> Build: Approved
    PendingApproval3 --> Design: Rejected (iterate)
    
    Build --> Test: Code Generated (4 agents)
    Test --> Document: Tests Passed (4 agents)
    Test --> Build: Tests Failed (retry or escalate)
    
    Document --> CICD: Documentation Complete
    CICD --> Monitor: Deployed to Azure
    Monitor --> [*]: Monitoring Active
    
    Discovery --> Error: Critical Failure
    Plan --> Error: Critical Failure
    Design --> Error: Critical Failure
    Build --> Error: Critical Failure
    Test --> Error: Critical Failure
    Error --> PendingHumanIntervention: Escalate
    PendingHumanIntervention --> Idle: Resolved & Restart
```

### ?? State Transition Conditions

| Transition | From State | To State | Condition | Timeout |
|------------|-----------|----------|-----------|---------|
| **Start** | Idle | Discovery | User provides project requirements | - |
| **Discover Complete** | Discovery | PendingApproval1 | Requirements document generated + validated | 30m |
| **Approve Discovery** | PendingApproval1 | Plan | Human approves requirements | 4h |
| **Reject Discovery** | PendingApproval1 | Discovery | Human rejects, provides feedback | 4h |
| **Plan Complete** | Plan | PendingApproval2 | Project plan + timeline generated | 20m |
| **Approve Plan** | PendingApproval2 | Design | Human approves plan | 4h |
| **Reject Plan** | PendingApproval2 | Plan | Human rejects, requests changes | 4h |
| **Design Complete** | Design | PendingApproval3 | All 4 design agents complete + cross-validation OK | 30m |
| **Approve Design** | PendingApproval3 | Build | Human approves architecture | 4h |
| **Reject Design** | PendingApproval3 | Design | Human rejects, requests redesign | 4h |
| **Build Complete** | Build | Test | All 4 build agents commit code + compilation OK | 45m |
| **Test Pass** | Test | Document | All 4 test agents pass + coverage >70% | 30m |
| **Test Fail** | Test | Build | Tests fail after 3 retries | 30m |
| **Document Complete** | Document | CICD | Documentation generated for all layers | 15m |
| **Deploy Complete** | CICD | Monitor | All layers deployed to Azure successfully | 30m |
| **Monitor Active** | Monitor | [Terminal] | Monitoring configured + telemetry flowing | 10m |
| **Critical Error** | Any | Error | Agent failure after max retries | - |
| **Escalate** | Error | PendingHumanIntervention | Notify human for assistance | - |

### ?? Timeout Policy

**Human Gate Timeouts:**
- **Default:** 4 hours (business hours assume 9-5)
- **After Timeout:** Send escalation notification (email + Slack)
- **Extended Timeout:** 24 hours max
- **Auto-Action:** After 24h, project status ? "Stalled - Awaiting Human Input"

**Agent Execution Timeouts:**
- **Discovery/Plan/Document:** 30 minutes
- **Design:** 30 minutes per agent
- **Build:** 45 minutes per agent (code generation is slow)
- **Test:** 30 minutes per agent (includes execution time)
- **CI/CD:** 30 minutes (deployment can be slow)
- **Monitor:** 10 minutes (configuration only)

---

## 5. Agent Communication Protocol

### ?? Handoff Message Schema

**Standard Message Format (JSON):**

```json
{
  "message_id": "uuid-v4",
  "timestamp": "2026-02-21T14:30:00Z",
  "from_agent": "discovery_agent",
  "to_agent": "plan_agent",
  "project_id": "proj-12345",
  "phase": "discovery",
  "status": "completed",
  "artifacts": {
    "requirements_document": {
      "artifact_id": "art-67890",
      "type": "markdown",
      "url": "azure://blob/proj-12345/discovery/requirements.md",
      "version": "1.0",
      "hash": "sha256:abc123...",
      "size_bytes": 15360
    },
    "user_stories": {
      "artifact_id": "art-67891",
      "type": "json",
      "url": "azure://blob/proj-12345/discovery/user_stories.json",
      "version": "1.0",
      "hash": "sha256:def456...",
      "size_bytes": 8192
    }
  },
  "context": {
    "project_name": "TODO Application",
    "priority": "high",
    "deadline": "2026-03-15",
    "stakeholders": ["team-lead@company.com"]
  },
  "next_actions": [
    "create_project_plan",
    "estimate_timeline",
    "identify_risks"
  ],
  "requires_approval": true,
  "metadata": {
    "execution_time_ms": 45000,
    "model_used": "gpt-4",
    "tokens_consumed": 8500,
    "retry_count": 0
  }
}
```

**Message Types:**

1. **Phase Start Message** (Orchestrator ? Agent)
```json
{
  "type": "phase_start",
  "phase": "design",
  "agents": ["design_frontend_agent", "design_backend_agent", ...],
  "context_refs": {...}
}
```

2. **Phase Complete Message** (Agent ? Orchestrator)
```json
{
  "type": "phase_complete",
  "phase": "build",
  "status": "success",
  "artifacts": {...}
}
```

3. **Error Message** (Agent ? Orchestrator)
```json
{
  "type": "error",
  "error_code": "BUILD_FAILED",
  "error_message": "Compilation error in generated code",
  "retry_count": 2,
  "requires_escalation": true
}
```

4. **Human Approval Request** (Orchestrator ? Human System)
```json
{
  "type": "approval_request",
  "phase": "discovery",
  "artifacts_for_review": [...],
  "approval_deadline": "2026-02-21T18:00:00Z"
}
```

### ??? Context Store Structure

#### **PostgreSQL Schema**

```sql
-- Projects table
CREATE TABLE projects (
    project_id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    status VARCHAR(50), -- idle, discovery, pending_approval, plan, ...
    current_phase VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    deadline TIMESTAMP,
    priority VARCHAR(20) -- low, medium, high, critical
);

-- Artifacts table
CREATE TABLE artifacts (
    artifact_id UUID PRIMARY KEY,
    project_id UUID REFERENCES projects(project_id),
    phase VARCHAR(50), -- discovery, plan, design, build, test, document
    agent_id VARCHAR(100), -- discovery_agent, build_frontend_agent, ...
    artifact_type VARCHAR(50), -- markdown, json, code, diagram, ...
    artifact_name VARCHAR(255),
    storage_url TEXT, -- azure://blob/...
    version VARCHAR(20),
    hash VARCHAR(128), -- SHA256 for integrity
    size_bytes BIGINT,
    created_at TIMESTAMP DEFAULT NOW(),
    metadata JSONB -- flexible metadata storage
);

-- Phase history table
CREATE TABLE phase_history (
    id SERIAL PRIMARY KEY,
    project_id UUID REFERENCES projects(project_id),
    phase VARCHAR(50),
    status VARCHAR(50), -- started, in_progress, completed, failed
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    duration_seconds INT,
    agent_ids TEXT[], -- array of agents involved
    error_message TEXT,
    retry_count INT DEFAULT 0
);

-- Agent status table
CREATE TABLE agent_status (
    agent_id VARCHAR(100) PRIMARY KEY,
    current_project_id UUID REFERENCES projects(project_id),
    status VARCHAR(50), -- idle, busy, error, maintenance
    last_heartbeat TIMESTAMP,
    execution_count INT DEFAULT 0,
    error_count INT DEFAULT 0,
    average_execution_time_ms INT
);

-- Human approvals table
CREATE TABLE human_approvals (
    approval_id UUID PRIMARY KEY,
    project_id UUID REFERENCES projects(project_id),
    phase VARCHAR(50),
    requested_at TIMESTAMP DEFAULT NOW(),
    responded_at TIMESTAMP,
    approver_email VARCHAR(255),
    decision VARCHAR(20), -- approved, rejected, deferred
    feedback TEXT,
    timeout_at TIMESTAMP
);

-- Messages table (audit trail)
CREATE TABLE messages (
    message_id UUID PRIMARY KEY,
    project_id UUID REFERENCES projects(project_id),
    from_agent VARCHAR(100),
    to_agent VARCHAR(100),
    message_type VARCHAR(50),
    payload JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);
```

#### **Redis Key Patterns**

```
# Project state
project:{project_id}:status = "design"
project:{project_id}:current_agents = ["design_frontend_agent", "design_backend_agent", ...]
project:{project_id}:lock = "orchestrator-instance-1" (distributed lock)

# Agent state
agent:{agent_id}:status = "busy"
agent:{agent_id}:current_project = "proj-12345"
agent:{agent_id}:heartbeat = 1708526400 (unix timestamp)

# Queue management
queue:design:pending = ["proj-12345", "proj-67890", ...]
queue:build:in_progress = ["proj-12345"]

# Human gate
approval:{project_id}:discovery:pending = true
approval:{project_id}:discovery:deadline = 1708544400

# Cache (TTL 1h)
cache:project:{project_id}:requirements = "{...json...}"
cache:design:{project_id}:architecture = "{...json...}"
```

#### **Azure Blob Storage Structure**

```
sdlc-artifacts/
??? {project_id}/
?   ??? discovery/
?   ?   ??? requirements.md
?   ?   ??? user_stories.json
?   ?   ??? technical_constraints.yaml
?   ??? plan/
?   ?   ??? project_plan.md
?   ?   ??? timeline.json
?   ?   ??? task_breakdown.yaml
?   ?   ??? risk_assessment.md
?   ??? design/
?   ?   ??? frontend/
?   ?   ?   ??? component_diagram.mermaid
?   ?   ?   ??? angular_modules.ts
?   ?   ?   ??? design_spec.md
?   ?   ??? backend/
?   ?   ?   ??? api_specification.yaml
?   ?   ?   ??? architecture_diagram.mermaid
?   ?   ??? database/
?   ?   ?   ??? database_schema.sql
?   ?   ?   ??? erd_diagram.mermaid
?   ?   ??? mobile/
?   ?       ??? mobile_design_spec.md
?   ??? build/
?   ?   ??? code_archives/
?   ?       ??? frontend-{version}.zip
?   ?       ??? backend-{version}.zip
?   ?       ??? database-{version}.zip
?   ?       ??? mobile-{version}.zip
?   ??? test/
?   ?   ??? test_results_frontend.json
?   ?   ??? test_results_backend.json
?   ?   ??? coverage_report_frontend.html
?   ?   ??? coverage_report_backend.html
?   ??? document/
?       ??? README.md
?       ??? API_DOCUMENTATION.md
?       ??? ARCHITECTURE.md
?       ??? DEPLOYMENT_GUIDE.md
```

### ?? Message Routing (Azure Service Bus)

**Queue Structure:**

```
sdlc-workflow-queue (main orchestrator queue)
??? design-queue (for parallel design agents)
??? build-queue (for parallel build agents)
??? test-queue (for parallel test agents)
??? human-approval-queue (for approval notifications)
```

**Routing Rules:**

1. Orchestrator publishes to phase-specific queue
2. Agents subscribe to their queue
3. Agents publish completion to orchestrator queue
4. Dead-letter queue for failed messages (after 5 retries)

---

## 6. Agent Responsibilities Matrix

### ?? Detailed Agent Roles

#### **ORCHESTRATOR AGENT**

**ID:** `orchestrator`  
**Type:** Coordinator

**Responsibilities:**
1. **Workflow Management:** Gestisce state machine SDLC, transizioni di fase
2. **Agent Routing:** Determina quali agenti invocare per ogni fase
3. **Human Gate Coordination:** Pausa workflow, notifica human, attende approvazione
4. **Error Handling:** Riceve errori da agenti, applica retry logic, escalation
5. **State Persistence:** Aggiorna context store (PostgreSQL + Redis)

**Inputs:**
- User project requirements (initial)
- Agent completion messages
- Human approval/rejection decisions
- Error notifications

**Outputs:**
- Phase start messages to agents
- Human approval requests
- Project status updates to context store
- Error escalation notifications

**Dependencies:** PostgreSQL, Redis, Azure Service Bus, Email/Notification service

---

#### **DISCOVERY AGENT**

**ID:** `discovery_agent`  
**Type:** Shared (Phase)

**Responsibilities:**
1. **Requirements Extraction:** Analizza user input e genera requirements strutturati
2. **User Story Generation:** Crea user stories in formato standard (As a X, I want Y, So that Z)
3. **Technical Constraints Identification:** Identifica vincoli tecnici (performance, security, compliance)
4. **Cross-Layer Dependencies:** Identifica dependencies tra frontend/backend/db/mobile

**Inputs:**
- User requirements (text, documents, interview notes)

**Outputs:**
- `requirements.md` (structured requirements document)
- `user_stories.json` (user stories array)
- `technical_constraints.yaml` (constraints specification)
- `stakeholder_notes.md` (meeting notes, clarifications)

**Dependencies:** Azure OpenAI GPT-4, Context Store

---

#### **PLAN AGENT**

**ID:** `plan_agent`  
**Type:** Shared (Phase)

**Responsibilities:**
1. **Project Planning:** Crea project plan con milestones e deliverables
2. **Timeline Estimation:** Stima durata per ogni fase (Discovery=30m, Build=45m, etc.)
3. **Task Breakdown:** Genera DAG (Directed Acyclic Graph) delle dipendenze task
4. **Risk Assessment:** Identifica rischi tecnici e mitigation strategies

**Inputs:**
- `requirements.md` from Discovery Agent
- `technical_constraints.yaml` from Discovery Agent

**Outputs:**
- `project_plan.md` (comprehensive plan)
- `timeline.json` (Gantt-compatible timeline)
- `task_breakdown.yaml` (DAG of tasks with dependencies)
- `risk_assessment.md` (risk matrix with mitigations)

**Dependencies:** Discovery Agent outputs, Azure OpenAI GPT-4

---

#### **DESIGN FRONTEND AGENT (Angular)**

**ID:** `design_frontend_agent`  
**Type:** Layer-Specialist (Design)

**Responsibilities:**
1. **Component Architecture:** Design component hierarchy (containers vs presentational)
2. **Angular Module Structure:** Define feature/shared/core modules con lazy loading
3. **Routing Strategy:** Design routing configuration e guards
4. **State Management:** Scelta pattern (NgRx, Signals, Services) e design state flow

**Inputs:**
- `requirements.md` (from Discovery)
- `technical_constraints.yaml` (from Discovery)

**Outputs:**
- `component_diagram.mermaid` (visual component hierarchy)
- `angular_modules.ts` (module structure skeleton)
- `routing_config.ts` (routing definition)
- `design_spec.md` (detailed design document)

**Dependencies:** Discovery/Plan agents, Azure OpenAI GPT-4

---

#### **DESIGN BACKEND AGENT (.NET)**

**ID:** `design_backend_agent`  
**Type:** Layer-Specialist (Design)

**Responsibilities:**
1. **API Design:** Design RESTful API endpoints (OpenAPI spec)
2. **Solution Architecture:** Define .NET solution structure (Clean Architecture: API/Application/Domain/Infrastructure)
3. **Authentication Strategy:** Design JWT/OAuth2 authentication flow
4. **Middleware Pipeline:** Design ASP.NET Core middleware (CORS, logging, error handling)

**Inputs:**
- `requirements.md` (from Discovery)
- `database_schema.sql` (from Design Database Agent - circular dependency, risolto con preliminary schema)

**Outputs:**
- `api_specification.yaml` (OpenAPI 3.0 spec)
- `architecture_diagram.mermaid` (C4 model - context/container)
- `dotnet_solution_structure.md` (project structure document)
- `design_patterns.md` (patterns applicati: Repository, CQRS, etc.)

**Dependencies:** Discovery/Plan agents, Design Database Agent (loose coupling)

---

#### **DESIGN DATABASE AGENT (PostgreSQL)**

**ID:** `design_database_agent`  
**Type:** Layer-Specialist (Design)

**Responsibilities:**
1. **Schema Design:** Design database schema normalizzato (3NF)
2. **Indexing Strategy:** Identifica indexes necessari per performance
3. **Constraint Definition:** Define foreign keys, unique constraints, check constraints
4. **Migration Planning:** Plan migration strategy (versioned migrations)

**Inputs:**
- `requirements.md` (from Discovery)
- `api_specification.yaml` (from Design Backend Agent - per validazione entities)

**Outputs:**
- `database_schema.sql` (DDL creation script)
- `erd_diagram.mermaid` (Entity Relationship Diagram)
- `indexing_strategy.md` (index recommendations)
- `migration_plan.md` (migration strategy)

**Dependencies:** Discovery/Plan agents, Design Backend Agent (cross-validation)

---

#### **DESIGN MOBILE AGENT (Ionic)**

**ID:** `design_mobile_agent`  
**Type:** Layer-Specialist (Design)

**Responsibilities:**
1. **Mobile Architecture:** Design Ionic component architecture (pages/components/services)
2. **Native Integration:** Identifica Capacitor plugins necessari (Camera, Geolocation, Storage)
3. **Offline Strategy:** Design offline-first data sync strategy
4. **Mobile Navigation:** Design mobile-specific navigation patterns (tabs, modals, side menu)

**Inputs:**
- `requirements.md` (from Discovery)
- `api_specification.yaml` (from Design Backend Agent)

**Outputs:**
- `mobile_component_diagram.mermaid` (mobile component hierarchy)
- `ionic_structure.ts` (Ionic module structure)
- `native_plugins.json` (list of required Capacitor plugins)
- `mobile_design_spec.md` (mobile-specific design document)

**Dependencies:** Discovery/Plan agents, Design Frontend/Backend agents

---

#### **BUILD FRONTEND AGENT (Angular)**

**ID:** `build_frontend_agent`  
**Type:** Layer-Specialist (Build)

**Responsibilities:**
1. **Code Generation:** Generate complete Angular application (components, services, guards, interceptors)
2. **Routing Implementation:** Implement routing with lazy loading
3. **State Management:** Implement state management solution
4. **GitHub Commit:** Create branch, commit code, push to `frontend-angular` repo

**Inputs:**
- `component_diagram.mermaid` (from Design Frontend Agent)
- `angular_modules.ts` (from Design Frontend Agent)
- `api_specification.yaml` (from Design Backend Agent - per HTTP services)

**Outputs:**
- Complete Angular application code committed to GitHub
  - `src/app/core/` (services, guards, interceptors)
  - `src/app/shared/` (shared components, pipes, directives)
  - `src/app/features/` (feature modules)
  - `angular.json`, `package.json`, `tsconfig.json`

**Dependencies:** Design Frontend/Backend agents, GitHub API, Azure OpenAI GPT-4

---

#### **BUILD BACKEND AGENT (.NET)**

**ID:** `build_backend_agent`  
**Type:** Layer-Specialist (Build)

**Responsibilities:**
1. **Code Generation:** Generate complete .NET solution (controllers, services, repositories, entities)
2. **EF Core Setup:** Generate Entity Framework Core context and migrations
3. **Authentication:** Implement JWT authentication middleware
4. **GitHub Commit:** Create branch, commit code, push to `backend-dotnet` repo

**Inputs:**
- `api_specification.yaml` (from Design Backend Agent)
- `database_schema.sql` (from Design Database Agent)
- `dotnet_solution_structure.md` (from Design Backend Agent)

**Outputs:**
- Complete .NET solution committed to GitHub
  - `*.API/` (controllers, middleware, Startup.cs)
  - `*.Application/` (services, DTOs, interfaces)
  - `*.Domain/` (entities, domain logic)
  - `*.Infrastructure/` (repositories, EF context, migrations)

**Dependencies:** Design Backend/Database agents, GitHub API, Azure OpenAI GPT-4

---

#### **BUILD DATABASE AGENT (PostgreSQL)**

**ID:** `build_database_agent`  
**Type:** Layer-Specialist (Build)

**Responsibilities:**
1. **Migration Scripts:** Generate versioned DDL migration scripts
2. **Stored Procedures:** Generate stored procedures per operazioni complesse
3. **Views:** Generate views per query comuni
4. **Seed Data:** Generate seed data scripts per development/testing

**Inputs:**
- `database_schema.sql` (from Design Database Agent)
- `indexing_strategy.md` (from Design Database Agent)

**Outputs:**
- SQL scripts committed to GitHub `database-postgresql` repo
  - `migrations/V001__initial_schema.sql`
  - `migrations/V002__add_indexes.sql`
  - `stored_procedures/`
  - `views/`
  - `seed_data/`

**Dependencies:** Design Database Agent, GitHub API

---

#### **BUILD MOBILE AGENT (Ionic)**

**ID:** `build_mobile_agent`  
**Type:** Layer-Specialist (Build)

**Responsibilities:**
1. **Code Generation:** Generate complete Ionic application (pages, services, guards)
2. **Capacitor Configuration:** Configure Capacitor per Android/iOS
3. **Native Plugin Setup:** Integrate required Capacitor plugins
4. **Offline Storage:** Implement offline storage (SQLite via Capacitor)
5. **GitHub Commit:** Create branch, commit code, push to `mobile-ionic` repo

**Inputs:**
- `mobile_component_diagram.mermaid` (from Design Mobile Agent)
- `ionic_structure.ts` (from Design Mobile Agent)
- `native_plugins.json` (from Design Mobile Agent)
- `api_specification.yaml` (from Design Backend Agent)

**Outputs:**
- Complete Ionic application committed to GitHub
  - `src/app/pages/`
  - `src/app/services/`
  - `capacitor.config.json`
  - `ionic.config.json`, `package.json`

**Dependencies:** Design Mobile/Backend agents, GitHub API, Azure OpenAI GPT-4

---

#### **TEST FRONTEND AGENT (Angular)**

**ID:** `test_frontend_agent`  
**Type:** Layer-Specialist (Test)

**Responsibilities:**
1. **Unit Test Generation:** Generate Jasmine/Karma unit tests per components/services
2. **E2E Test Generation:** Generate Cypress E2E tests per user flows
3. **Test Execution:** Execute test suite via `ng test` e Cypress
4. **Coverage Analysis:** Generate coverage report (target >70%)

**Inputs:**
- Angular code from `frontend-angular` GitHub repo

**Outputs:**
- Test files committed to GitHub repo
- `test_results.json` (test execution results)
- `coverage_report.html` (coverage visualization)

**Dependencies:** Build Frontend Agent, GitHub API, npm/Angular CLI

---

#### **TEST BACKEND AGENT (.NET)**

**ID:** `test_backend_agent`  
**Type:** Layer-Specialist (Test)

**Responsibilities:**
1. **Unit Test Generation:** Generate xUnit tests per services/repositories
2. **Integration Test Generation:** Generate integration tests per API endpoints
3. **Test Execution:** Execute test suite via `dotnet test`
4. **Coverage Analysis:** Generate coverage report (target >70%)

**Inputs:**
- .NET code from `backend-dotnet` GitHub repo

**Outputs:**
- Test files committed to GitHub repo
- `test_results.json` (test execution results)
- `coverage_report.html` (coverage visualization)

**Dependencies:** Build Backend Agent, GitHub API, .NET SDK

---

#### **TEST DATABASE AGENT (PostgreSQL)**

**ID:** `test_database_agent`  
**Type:** Layer-Specialist (Test)

**Responsibilities:**
1. **Schema Validation:** Validate schema correctness (constraints, indexes)
2. **Migration Testing:** Test up/down migrations
3. **Data Integrity Testing:** Test constraint enforcement
4. **Performance Testing:** Test query performance con EXPLAIN ANALYZE

**Inputs:**
- SQL scripts from `database-postgresql` GitHub repo

**Outputs:**
- `db_test_results.json` (validation results)
- `performance_report.md` (query performance analysis)

**Dependencies:** Build Database Agent, PostgreSQL connection

---

#### **TEST MOBILE AGENT (Ionic)**

**ID:** `test_mobile_agent`  
**Type:** Layer-Specialist (Test)

**Responsibilities:**
1. **Unit Test Generation:** Generate Jasmine unit tests per pages/services
2. **E2E Test Generation:** Generate E2E tests per mobile user flows
3. **Emulator Testing:** Execute tests on Android/iOS emulators
4. **Offline Testing:** Test offline functionality

**Inputs:**
- Ionic code from `mobile-ionic` GitHub repo

**Outputs:**
- Test files committed to GitHub repo
- `mobile_test_results.json` (test execution results)

**Dependencies:** Build Mobile Agent, GitHub API, Ionic CLI, Android/iOS emulators

---

#### **DOCUMENT AGENT**

**ID:** `document_agent`  
**Type:** Shared (Phase)

**Responsibilities:**
1. **README Generation:** Generate README.md per ogni repository
2. **API Documentation:** Generate API documentation da OpenAPI spec
3. **Architecture Diagrams:** Generate architecture diagrams (C4 model)
4. **Deployment Guide:** Generate step-by-step deployment guide

**Inputs:**
- All artifacts from previous phases (requirements, design, code, tests)
- `api_specification.yaml` (for API docs)

**Outputs:**
- `README.md` (per ogni repository)
- `API_DOCUMENTATION.md` (detailed API reference)
- `ARCHITECTURE.md` (system architecture with diagrams)
- `DEPLOYMENT_GUIDE.md` (deployment instructions)
- `USER_MANUAL.md` (end-user documentation)

**Dependencies:** All previous agents, Azure OpenAI GPT-4

---

#### **CI/CD AGENT**

**ID:** `cicd_agent`  
**Type:** Shared (Operations)

**Responsibilities:**
1. **Workflow Generation:** Generate GitHub Actions workflows per 4 repositories
2. **Azure Deployment Setup:** Configure Azure App Service, Static Web Apps, PostgreSQL
3. **Environment Configuration:** Setup dev/staging/prod environments
4. **Secret Management:** Configure GitHub Secrets per Azure credentials

**Inputs:**
- Code repositories (4 GitHub repos)
- Azure subscription info

**Outputs:**
- `.github/workflows/ci.yml` (per ogni repo - build + test)
- `.github/workflows/cd.yml` (per ogni repo - deploy to Azure)
- Azure resource configurations
- Deployment status report

**Dependencies:** All Build/Test agents, GitHub API, Azure APIs

---

#### **MONITOR AGENT**

**ID:** `monitor_agent`  
**Type:** Shared (Operations)

**Responsibilities:**
1. **Application Insights Setup:** Configure Application Insights per frontend + backend
2. **Dashboard Creation:** Create Azure Monitor dashboards con key metrics
3. **Alert Configuration:** Setup alert rules (errors >5/min, latency >2s, etc.)
4. **Health Checks:** Configure health check endpoints

**Inputs:**
- Deployed application URLs (from CI/CD Agent)
- Azure subscription info

**Outputs:**
- Application Insights instrumentation configured
- Azure Monitor dashboards created
- Alert rules active
- `monitoring_runbook.md` (runbook for on-call)

**Dependencies:** CI/CD Agent, Azure Monitor APIs

---

## 7. Human Gate Process

### ?? Human-in-the-Loop Workflow

#### **Gate 1: After Discovery**

**Trigger:** Discovery Agent completes requirements analysis

**Artifacts for Review:**
- `requirements.md` - Structured requirements document
- `user_stories.json` - User stories array
- `technical_constraints.yaml` - Technical constraints

**Review Questions:**
1. Are requirements complete and accurate?
2. Are user stories well-defined (INVEST criteria)?
3. Are technical constraints realistic?
4. Any missing requirements?

**Approval Actions:**
- ? **Approve:** Orchestrator transitions to Plan phase
- ? **Reject:** Orchestrator sends feedback to Discovery Agent, iterates
- ?? **Defer:** Put project on hold, resume later

**Timeout:** 4 hours ? Escalation email to stakeholder

---

#### **Gate 2: After Plan**

**Trigger:** Plan Agent completes project plan

**Artifacts for Review:**
- `project_plan.md` - Comprehensive project plan
- `timeline.json` - Timeline with milestones
- `task_breakdown.yaml` - Task DAG with dependencies
- `risk_assessment.md` - Risk matrix

**Review Questions:**
1. Is timeline realistic?
2. Are task dependencies correct?
3. Are risks adequately identified and mitigated?
4. Resource allocation acceptable?

**Approval Actions:**
- ? **Approve:** Orchestrator transitions to Design phase (4 agents parallel)
- ? **Reject:** Orchestrator sends feedback to Plan Agent, re-plan
- ?? **Defer:** Hold before design starts

**Timeout:** 4 hours ? Escalation email

---

#### **Gate 3: After Design**

**Trigger:** All 4 Design Agents complete (Frontend, Backend, Database, Mobile)

**Artifacts for Review:**
- `component_diagram.mermaid` (Frontend)
- `api_specification.yaml` (Backend)
- `database_schema.sql` (Database)
- `mobile_design_spec.md` (Mobile)
- Cross-layer validation report (consistency check)

**Review Questions:**
1. Is architecture scalable and maintainable?
2. Do design patterns align with best practices?
3. Are API and database schema compatible?
4. Does mobile design align with frontend?
5. Any security concerns?

**Approval Actions:**
- ? **Approve:** Orchestrator transitions to Build phase (4 agents parallel)
- ? **Reject:** Orchestrator sends feedback to Design Agents, redesign (can be partial - solo alcuni layer)
- ?? **Defer:** Hold before code generation

**Timeout:** 4 hours ? Escalation email

---

#### **Gate 4: On Critical Errors (Dynamic)**

**Trigger:** Agent failure after max retries (3 attempts) OR critical error detected

**Scenarios:**
- Build Agent: Codice generato non compila dopo 3 fix attempts
- Test Agent: Test coverage <70% e non recuperabile
- CI/CD Agent: Deployment fails repeatitively
- Any Agent: Timeout exceeded multiple times

**Escalation Process:**
1. Orchestrator pauses workflow
2. Send notification (email + Slack) con error details
3. Attach error logs, stack traces, context
4. Human investigates and decides:
   - **Fix & Resume:** Provide fix, orchestrator retries
   - **Skip Phase:** Continue without this phase (risky)
   - **Abort Project:** Terminate workflow, mark as failed

**Timeout:** 24 hours ? Auto-abort project

---

### ?? Notification Mechanism

**Channels:**
- **Email:** Primary notification channel (stakeholder email in `.env`)
- **Slack/Teams Webhook:** Real-time notifications (optional)
- **Dashboard UI:** Visual approval interface (future enhancement)

**Notification Template:**

```
Subject: [SDLC Agent System] Approval Required - {Phase} - {Project Name}

Hi {Stakeholder Name},

The SDLC Agent System has completed the {PHASE} phase for project "{PROJECT_NAME}" 
and requires your approval to proceed.

Phase: {PHASE}
Project ID: {PROJECT_ID}
Completion Time: {TIMESTAMP}

Artifacts for Review:
- {ARTIFACT_1} (view: {URL_1})
- {ARTIFACT_2} (view: {URL_2})
...

Action Required:
Please review the artifacts and respond within 4 hours with one of:
- APPROVE: Continue to next phase
- REJECT: Provide feedback for iteration
- DEFER: Put project on hold

Approve: {APPROVAL_URL}?action=approve
Reject: {APPROVAL_URL}?action=reject

Timeout: If no response within 4 hours, an escalation email will be sent.

---
SDLC Agent System
{TIMESTAMP}
```

---

### ?? Iteration on Rejection

**Process:**

1. Human rejects with feedback: "Requirements incomplete - missing user authentication requirements"
2. Orchestrator receives rejection + feedback
3. Orchestrator creates new message to Discovery Agent:
   ```json
   {
     "type": "iteration_request",
     "phase": "discovery",
     "feedback": "Requirements incomplete - missing user authentication requirements",
     "previous_artifacts": {...},
     "iteration_number": 2
   }
   ```
4. Discovery Agent re-analyzes with feedback context
5. Discovery Agent produces updated artifacts (v2)
6. Orchestrator triggers Gate 1 again
7. Repeat until approval (max 3 iterations, then escalate)

**Iteration Limit:** 3 iterations per phase ? After 3 rejections, escalate to human intervention with option to abort

---

## 8. Data & Artifact Management

### ??? Storage Strategy

| Storage Type | Purpose | Examples | Retention |
|--------------|---------|----------|-----------|
| **PostgreSQL** | Persistent metadata, project state, audit trail | Projects, artifacts metadata, phase history | Indefinite |
| **Redis** | Ephemeral state, caching, distributed locks | Current phase, agent status, locks | 24h TTL |
| **Azure Blob** | Large artifacts, code archives, documents | Markdown docs, code zips, diagrams | 90 days default |

### ?? Artifact Versioning

**Versioning Strategy:** Semantic Versioning (Major.Minor.Patch)

**Version Increment Rules:**
- **Major:** Breaking change (redesign, major refactor)
- **Minor:** New feature added (additional requirement)
- **Patch:** Bug fix, clarification (typo fix, formatting)

**Example:**
```
requirements.md v1.0 (initial)
requirements.md v1.1 (added authentication feature)
requirements.md v1.1.1 (typo fix)
requirements.md v2.0 (complete redesign after rejection)
```

**Storage in PostgreSQL:**
```sql
INSERT INTO artifacts (
    artifact_id,
    project_id,
    artifact_name,
    version,
    storage_url,
    hash
) VALUES (
    'art-001',
    'proj-12345',
    'requirements.md',
    '1.1.1',
    'azure://blob/.../requirements_v1.1.1.md',
    'sha256:abc123...'
);
```

### ?? Artifact Integrity

**Hash Calculation:** SHA256 per ogni artifact

**Integrity Check:**
1. Agent generates artifact
2. Calculate SHA256 hash
3. Store hash in metadata
4. On retrieval: recalculate hash, compare
5. If mismatch ? Corruption detected ? Alert + Re-generate

---

## 9. Error Handling & Resilience

### ?? Retry Policy

**Exponential Backoff Strategy:**

```python
def calculate_retry_delay(retry_count: int) -> int:
    base_delay = 5  # seconds
    max_delay = 300  # 5 minutes
    delay = min(base_delay * (2 ** retry_count), max_delay)
    jitter = random.uniform(0, delay * 0.1)  # 10% jitter
    return delay + jitter
```

**Retry Rules:**

| Error Type | Max Retries | Backoff | Escalate After |
|------------|-------------|---------|----------------|
| **Transient** (network, timeout) | 5 | Exponential | All retries fail |
| **Validation** (schema error) | 3 | Linear | All retries fail |
| **Generation** (code error) | 3 | Exponential | All retries fail |
| **Deployment** (Azure API) | 5 | Exponential | All retries fail |
| **Critical** (corrupt data) | 0 | None | Immediately |

### ?? Circuit Breaker Pattern

**Prevent cascading failures quando un servizio è down.**

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Open: Failure threshold reached (5 failures in 1min)
    Open --> HalfOpen: Timeout (30s)
    HalfOpen --> Closed: Success
    HalfOpen --> Open: Failure
    
    note right of Open
        All requests fail fast
        No calls to downstream service
    end note
    
    note right of HalfOpen
        Allow 1 test request
        If success -> Closed
        If failure -> back to Open
    end note
```

**Configuration:**
- **Failure Threshold:** 5 failures within 1 minute
- **Open Duration:** 30 seconds
- **Half-Open Test:** 1 request

**Services with Circuit Breaker:**
- Azure OpenAI API (prevent rate limit cascade)
- GitHub API (prevent quota exhaustion)
- PostgreSQL (prevent connection pool exhaustion)
- Azure Service Bus (prevent queue overflow)

### ?? Compensating Transactions (Rollback)

**Scenario:** Build Frontend Agent commits code, but Build Backend Agent fails ? Need to rollback frontend commit.

**Rollback Strategy:**

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant BF as Build Frontend Agent
    participant BB as Build Backend Agent
    participant G as GitHub
    
    O->>BF: Start build
    BF->>G: Commit code (branch: feature/proj-123)
    BF->>O: Success
    
    O->>BB: Start build
    BB->>O: FAILURE (compilation error)
    
    O->>O: Initiate rollback
    O->>BF: Rollback request (delete branch feature/proj-123)
    BF->>G: Delete branch
    BF->>O: Rollback complete
    
    O->>O: Mark phase as failed
    O->>Human: Escalation notification
```

**Compensating Actions per Agent:**

| Agent | Primary Action | Compensation Action |
|-------|----------------|---------------------|
| Build Frontend | Commit code to GitHub | Delete branch, revert commits |
| Build Backend | Commit code to GitHub | Delete branch, revert commits |
| Build Database | Commit SQL scripts | Delete branch, revert commits |
| Build Mobile | Commit code to GitHub | Delete branch, revert commits |
| CI/CD | Deploy to Azure | Delete Azure resources, rollback deployment |
| Monitor | Configure Application Insights | Delete dashboards, disable alerts |

**Atomicity Guarantee:** Phase is considered complete only when ALL agents in parallel group succeed. If any fails, rollback ALL.

### ?? Escalation Matrix

**Escalation Levels:**

| Level | Severity | Trigger | Action | Response Time |
|-------|----------|---------|--------|---------------|
| **P0** | Critical | System down, data corruption | Page on-call engineer | 15 minutes |
| **P1** | High | Agent failure after max retries | Email + Slack notification | 1 hour |
| **P2** | Medium | Human gate timeout | Email notification | 4 hours |
| **P3** | Low | Performance degradation | Log only, daily report | Next business day |

**Escalation Flow:**

```
Agent Error (3 retries) 
  ? Orchestrator detects failure 
  ? Classify severity (P0-P3)
  ? P0/P1: Send immediate notification
  ? P2: Send notification after timeout
  ? P3: Log for batch processing
```

---

## 10. Security & Compliance

### ?? Authentication & Authorization

**Azure AD Integration:**

```mermaid
sequenceDiagram
    participant A as Agent
    participant AD as Azure AD
    participant KV as Key Vault
    participant R as Azure Resource
    
    A->>AD: Request access token (Managed Identity)
    AD->>A: Access token (JWT)
    
    A->>KV: Request secret (with token)
    KV->>KV: Validate token + RBAC
    KV->>A: Secret value
    
    A->>R: API call (with token)
    R->>R: Validate token + RBAC
    R->>A: Response
```

**Authentication Methods:**

| Service | Auth Method | Credential Storage |
|---------|-------------|-------------------|
| **Azure OpenAI** | Azure AD Managed Identity | None (Managed Identity) |
| **GitHub API** | Personal Access Token / GitHub App | Azure Key Vault |
| **PostgreSQL** | Azure AD Auth / Password | Azure Key Vault (if password) |
| **Service Bus** | Managed Identity / Connection String | Key Vault (if connection string) |
| **Blob Storage** | Managed Identity / Storage Account Key | Key Vault (if key) |

### ??? Secrets Management

**Azure Key Vault Structure:**

```
sdlc-agents-kv/
??? github-token (GitHub PAT)
??? postgres-password (if not using Azure AD)
??? openai-api-key (if not using Managed Identity)
??? notification-webhook-url (Slack/Teams webhook)
??? azure-service-bus-connection-string (if not using Managed Identity)
```

**Secret Rotation Policy:**
- **GitHub Token:** Rotate every 90 days
- **Database Passwords:** Rotate every 90 days
- **API Keys:** Rotate every 90 days
- **Webhooks:** Rotate on compromise detection

**Access Control:**
- Orchestrator: Read access to ALL secrets
- Build Agents: Read access to `github-token` only
- CI/CD Agent: Read access to `github-token`, Azure deployment secrets
- Monitor Agent: Read access to Azure Monitor secrets

### ?? Audit Logging

**What to Log:**
- All agent invocations (timestamp, agent ID, project ID)
- All human gate decisions (timestamp, approver, decision)
- All GitHub commits (repo, branch, commit hash)
- All Azure deployments (resource, status, timestamp)
- All errors and retries (error type, retry count, resolution)

**Audit Log Structure (PostgreSQL):**

```sql
CREATE TABLE audit_logs (
    log_id UUID PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT NOW(),
    event_type VARCHAR(50), -- agent_invocation, human_approval, github_commit, deployment, error
    actor VARCHAR(100), -- agent ID or user email
    project_id UUID REFERENCES projects(project_id),
    action VARCHAR(100),
    resource VARCHAR(255), -- affected resource (repo, Azure resource, artifact)
    details JSONB, -- flexible event details
    ip_address INET, -- for user actions
    user_agent TEXT -- for user actions
);

-- Retention: 365 days
CREATE INDEX idx_audit_logs_timestamp ON audit_logs(timestamp);
CREATE INDEX idx_audit_logs_project ON audit_logs(project_id);
```

### ??? Data Privacy & Compliance

**GDPR Compliance:**
- **Right to Erasure:** Implement `DELETE_PROJECT` API endpoint che rimuove progetto + artifacts + logs
- **Data Minimization:** Non log PII (email mascherato: `us***@example.com`)
- **Consent:** User consent required prima di processare requirements (se contengono PII)
- **Data Portability:** Export API per scaricare tutti project artifacts in JSON

**PII Handling:**
- **In Requirements:** Mask PII durante analysis (email, phone, address)
- **In Logs:** NO PII nei log di debug/error
- **In Artifacts:** PII solo se necessario per business logic (es. user auth)
- **In Context Store:** Encrypt PII columns (PostgreSQL pgcrypto extension)

---

## 11. Performance & Scalability

### ? Parallel Execution Optimization

**Sequential vs Parallel Comparison:**

| Phase | Sequential Time | Parallel Time | Speedup |
|-------|----------------|---------------|---------|
| **Discovery** | 30m | 30m | 1x |
| **Plan** | 20m | 20m | 1x |
| **Design** | 60m (4×15m) | 15m | **4x** |
| **Build** | 120m (4×30m) | 30m | **4x** |
| **Test** | 60m (4×15m) | 15m | **4x** |
| **Document** | 10m | 10m | 1x |
| **CI/CD** | 20m | 20m | 1x |
| **Monitor** | 5m | 5m | 1x |
| **TOTAL** | 325m (5.4h) | 145m (2.4h) | **2.2x** |

**Parallel Execution Strategy:**
- Design/Build/Test phases: 4 agents run simultaneously
- Use Azure Service Bus topics with subscriptions (1 topic per phase, 4 subscriptions per layer)
- Orchestrator waits for ALL 4 agents to complete before proceeding

### ?? Agent Pooling & Reuse

**Problem:** Creating new agent instance per invocation is slow (model loading, initialization).

**Solution:** Agent Pool Pattern

```python
class AgentPool:
    def __init__(self, agent_type: str, pool_size: int = 3):
        self.pool = [create_agent(agent_type) for _ in range(pool_size)]
        self.available = Queue(self.pool)
    
    async def execute(self, task):
        agent = await self.available.get()  # Wait for available agent
        try:
            result = await agent.execute(task)
            return result
        finally:
            await self.available.put(agent)  # Return to pool
```

**Pool Configuration:**
- Discovery/Plan/Document: Pool size = 2 (low concurrency)
- Design/Build/Test: Pool size = 4 (1 per layer, high concurrency)
- Orchestrator: Singleton (1 instance)

### ?? Caching Strategy

**What to Cache (Redis TTL 1h):**

1. **Requirements Analysis Results:** If user submits same requirements twice
   - Key: `cache:requirements:{hash(input)}`
   - Value: `{requirements.md, user_stories.json}`

2. **Design Patterns:** Common design patterns (CRUD API, Auth flow)
   - Key: `cache:design:pattern:{pattern_name}`
   - Value: `{template}`

3. **Code Templates:** Boilerplate code (Angular component, .NET controller)
   - Key: `cache:code:template:{language}:{type}`
   - Value: `{code_template}`

4. **API Responses:** GitHub API responses (list repos, get file)
   - Key: `cache:github:{endpoint}:{params_hash}`
   - TTL: 5 minutes

**Cache Invalidation:**
- On project update: Invalidate `cache:project:{project_id}:*`
- On design change: Invalidate `cache:design:{project_id}:*`
- On code change: Invalidate `cache:code:{project_id}:*`

### ?? Performance Monitoring

**Key Metrics:**

| Metric | Target | Alert Threshold |
|--------|--------|-----------------|
| **Agent Execution Time** | <30m per agent | >45m |
| **Orchestrator Response Time** | <5s | >10s |
| **Message Queue Depth** | <10 messages | >50 messages |
| **Context Store Query Time** | <100ms | >500ms |
| **GitHub API Rate Limit** | >1000 remaining | <500 remaining |
| **Azure OpenAI Tokens/Min** | <100k | >150k (rate limit) |

**Load Testing:**
- Test with 10 concurrent projects
- Measure end-to-end time, resource utilization
- Identify bottlenecks (orchestrator CPU, database connections)

---

## 12. Extension Points

### ?? Adding a New Agent

**Steps:**

1. **Create Agent Folder:**
   ```
   shared-agents/my-new-agent/
   ??? src/agent.py
   ??? prompts/system_prompt.txt
   ??? manifesto.yaml
   ??? tests/test_agent.py
   ??? requirements.txt
   ```

2. **Define Manifesto (`manifesto.yaml`):**
   ```yaml
   agent:
     id: "my_new_agent"
     name: "My New Agent"
     type: "shared"
     category: "custom"
   # ... (follow template)
   ```

3. **Implement Agent Logic (`src/agent.py`):**
   ```python
   from common.protocols import HandoffProtocol
   from microsoft_agent_framework import Agent
   
   class MyNewAgent(Agent):
       async def execute(self, context):
           # Agent logic here
           return artifacts
   ```

4. **Register in `config/agents-registry.yaml`:**
   ```yaml
   agents:
     my_new_agent:
       id: my_new_agent
       endpoint: http://my-new-agent:8020
   ```

5. **Update Workflow (`config/workflows.yaml`):**
   ```yaml
   sdlc_workflow:
     phases:
       - name: custom_phase
         agents: [my_new_agent]
         parallel: false
   ```

6. **Deploy:** Build Docker container, deploy to Azure Container Instances

### ?? Adding a New Technology Layer

**Example:** Adding Python/FastAPI backend as alternative to .NET

**Steps:**

1. **Create Design Agent:**
   ```
   layer-agents/design/backend-python-fastapi/
   ??? src/agent.py  # Design FastAPI architecture
   ??? manifesto.yaml
   ??? ...
   ```

2. **Create Build Agent:**
   ```
   layer-agents/build/backend-python-fastapi/
   ??? src/agent.py  # Generate FastAPI code
   ??? manifesto.yaml
   ??? ...
   ```

3. **Create Test Agent:**
   ```
   layer-agents/test/backend-python-fastapi/
   ??? src/agent.py  # Generate pytest tests
   ??? manifesto.yaml
   ??? ...
   ```

4. **Update Technology Matrix (this document):** Add column for Python/FastAPI

5. **Update Orchestrator Logic:**
   ```python
   if project.backend_tech == "dotnet":
       agents = ["design_backend_agent", ...]
   elif project.backend_tech == "python-fastapi":
       agents = ["design_backend_python_agent", ...]
   ```

6. **Update GitHub Repos Config:**
   ```yaml
   target_repositories:
     backend_python:
       org: "your-org"
       repo: "backend-python-fastapi"
   ```

### ??? Customizing Workflow

**Scenario:** Add "Security Review" phase after Design, before Build

**Steps:**

1. **Create Security Review Agent:**
   ```
   shared-agents/security-review/
   ??? src/agent.py  # Analyze design for security issues
   ??? manifesto.yaml
   ??? ...
   ```

2. **Update Workflow State Machine:**
   ```python
   # In orchestrator/src/workflow_engine.py
   WORKFLOW = {
       "discovery": "plan",
       "plan": "design",
       "design": "security_review",  # NEW
       "security_review": "build",    # NEW
       "build": "test",
       # ...
   }
   ```

3. **Add Human Gate (optional):**
   ```python
   HUMAN_GATES = ["discovery", "plan", "design", "security_review", ...]
   ```

4. **Update `config/workflows.yaml`:**
   ```yaml
   phases:
     # ... existing phases
     - name: security_review
       agents: [security_review_agent]
       parallel: false
       human_gate: true
       dependencies: [design]
   ```

### ?? Plugin Architecture (Future Enhancement)

**Concept:** Allow external plugins to extend agent capabilities without modifying core code.

**Plugin Interface:**

```python
from abc import ABC, abstractmethod

class AgentPlugin(ABC):
    @abstractmethod
    def name(self) -> str:
        """Plugin name"""
        pass
    
    @abstractmethod
    def version(self) -> str:
        """Plugin version"""
        pass
    
    @abstractmethod
    async def pre_execution(self, context):
        """Called before agent execution"""
        pass
    
    @abstractmethod
    async def post_execution(self, context, result):
        """Called after agent execution"""
        pass
    
    @abstractmethod
    async def on_error(self, context, error):
        """Called on agent error"""
        pass
```

**Example Plugin:** Code Quality Check

```python
class CodeQualityPlugin(AgentPlugin):
    def name(self) -> str:
        return "code-quality-check"
    
    async def post_execution(self, context, result):
        # After Build Agent generates code, run SonarQube analysis
        code_url = result.artifacts["code_url"]
        sonarqube_result = await analyze_code(code_url)
        if sonarqube_result.quality_gate == "FAILED":
            raise QualityGateError("Code quality below threshold")
```

**Plugin Loading:**

```python
# In agent initialization
agent = BuildFrontendAgent()
agent.register_plugin(CodeQualityPlugin())
agent.register_plugin(SecurityScanPlugin())
```

---

## 13. Versioning & Change Management

**Manifesto Version:** 1.0.0  
**Last Updated:** 2026-02-21

**Version History:**

| Version | Date | Changes | Author |
|---------|------|---------|--------|
| 1.0.0 | 2026-02-21 | Initial manifesto, 17 agents defined | System Architect |

**Change Process:**

1. Propose change via GitHub Issue
2. Review by architecture team
3. Approval required from 2+ team members
4. Update manifesto version (follow SemVer)
5. Communicate changes to all developers
6. Update agent implementations accordingly

---

## 14. Glossary

| Term | Definition |
|------|------------|
| **Orchestrator** | Central coordinator agent that manages SDLC workflow |
| **Shared Agent** | Cross-layer agent (operates on entire project) |
| **Layer Agent** | Technology-specific agent (operates on single layer) |
| **Human Gate** | Checkpoint requiring human approval before proceeding |
| **Context Store** | Centralized storage (PostgreSQL + Redis) for project state and artifacts |
| **Handoff Message** | Standardized JSON message passed between agents |
| **Artifact** | Output produced by agent (document, code, diagram, test result) |
| **Phase** | Stage in SDLC workflow (Discovery, Plan, Design, Build, Test, Document, CI/CD, Monitor) |
| **Parallel Execution** | Multiple agents running simultaneously (Design/Build/Test phases) |
| **Compensating Transaction** | Rollback action to undo previous agent's work |
| **Circuit Breaker** | Pattern to prevent cascading failures |
| **Agent Pool** | Pool of pre-initialized agent instances for performance |

---

## 15. References

**External Documentation:**
- [Microsoft Agent Framework](https://learn.microsoft.com/en-us/azure/ai-services/agents/)
- [Azure OpenAI Service](https://learn.microsoft.com/en-us/azure/ai-services/openai/)
- [Azure Service Bus](https://learn.microsoft.com/en-us/azure/service-bus-messaging/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [GitHub REST API](https://docs.github.com/en/rest)

**Internal Documentation:**
- [Project Status](../../PROJECT_STATUS.md)
- [Agent Registry](../../AGENT_REGISTRY.md)
- [Implementation Log](../../IMPLEMENTATION_LOG.md)

---

**Document Status:** ? Approved  
**Next Review Date:** 2026-03-21 (monthly review)

---

*This manifesto is the authoritative source for all architectural decisions in the SDLC Agent System. All development must align with principles and patterns defined herein.*
