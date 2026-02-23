# ?? AGENT REGISTRY

**Last Updated:** 2026-02-21

Registry completo di tutti gli agenti del sistema con stato di implementazione.

---

## ?? Implementation Status Overview

| Status | Count | Percentage |
|--------|-------|------------|
| ? Implemented & Tested | 0 | 0% |
| ?? In Development | 0 | 0% |
| ?? Planned | 17 | 100% |

---

## 1?? ORCHESTRATOR

### **Orchestrator Agent**
- **ID:** `orchestrator`
- **Type:** Coordinator
- **Status:** ?? Planned
- **Implementation Phase:** Fase 1
- **Location:** `orchestrator/`
- **Responsibilities:**
  - Workflow coordination (SDLC state machine)
  - Agent routing and messaging
  - Human gate management
  - State management (project, phases, agents)
  - Error handling and escalation
- **Dependencies:** PostgreSQL, Redis, Azure Service Bus
- **Runtime:** Python 3.11+
- **Framework:** Microsoft Agent Framework
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -
- **Notes:** -

---

## ?? SHARED AGENTS (Cross-Layer)

### **Discovery Agent**
- **ID:** `discovery_agent`
- **Type:** Shared (Phase)
- **Category:** Discovery
- **Status:** ?? Planned
- **Implementation Phase:** Fase 2
- **Location:** `shared-agents/discovery/`
- **Responsibilities:**
  - Requirements analysis
  - User story extraction
  - Stakeholder needs identification
  - Technical constraints detection
  - Cross-layer dependency identification
- **Input:** User requirements (text, documents)
- **Output:** `requirements.md`, `user_stories.json`, `technical_constraints.yaml`
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -

---

### **Plan Agent**
- **ID:** `plan_agent`
- **Type:** Shared (Phase)
- **Category:** Plan
- **Status:** ?? Planned
- **Implementation Phase:** Fase 2
- **Location:** `shared-agents/plan/`
- **Responsibilities:**
  - Project planning
  - Timeline estimation
  - Task breakdown (DAG)
  - Risk assessment
  - Resource allocation
- **Input:** Requirements from Discovery
- **Output:** `project_plan.md`, `timeline.json`, `task_breakdown.yaml`, `risk_assessment.md`
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -

---

### **Document Agent**
- **ID:** `document_agent`
- **Type:** Shared (Phase)
- **Category:** Document
- **Status:** ?? Planned
- **Implementation Phase:** Fase 2
- **Location:** `shared-agents/document/`
- **Responsibilities:**
  - README generation
  - API documentation (from OpenAPI spec)
  - Architecture diagram generation
  - Deployment guide creation
  - User manual generation
- **Input:** All artifacts from previous phases
- **Output:** `README.md`, `API_DOCS.md`, `ARCHITECTURE.md`, `DEPLOYMENT_GUIDE.md`, `USER_MANUAL.md`
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -

---

### **CI/CD Agent**
- **ID:** `cicd_agent`
- **Type:** Shared (Operations)
- **Category:** CI/CD
- **Status:** ?? Planned
- **Implementation Phase:** Fase 6
- **Location:** `shared-agents/cicd/`
- **Responsibilities:**
  - GitHub Actions workflow generation
  - Azure deployment configuration
  - Environment setup (dev/staging/prod)
  - Secret management
  - Pipeline orchestration
- **Input:** Build artifacts, deployment targets
- **Output:** `.github/workflows/*.yml`, Azure config, deployment scripts
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -

---

### **Monitor Agent**
- **ID:** `monitor_agent`
- **Type:** Shared (Operations)
- **Category:** Monitor
- **Status:** ?? Planned
- **Implementation Phase:** Fase 6
- **Location:** `shared-agents/monitor/`
- **Responsibilities:**
  - Application Insights setup
  - Azure Monitor dashboard creation
  - Alert rule configuration
  - Log Analytics setup
  - Health check configuration
- **Input:** Deployed application info
- **Output:** Monitoring dashboards, alert rules, runbook
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -
- **Notes:** Always-on reactive agent

---

## ?? DESIGN AGENTS (Layer-Specific)

### **Design Frontend Agent (Angular)**
- **ID:** `design_frontend_agent`
- **Type:** Layer-Specialist
- **Category:** Design
- **Layer:** Frontend (Angular)
- **Status:** ?? Planned
- **Implementation Phase:** Fase 3
- **Location:** `layer-agents/design/frontend-angular/`
- **Responsibilities:**
  - Angular component architecture design
  - Module structure (feature/shared/core)
  - Routing strategy (lazy loading)
  - State management pattern
  - UI wireframe generation
- **Input:** Requirements, constraints
- **Output:** `component_diagram.mermaid`, `angular_modules.ts`, `routing_config.ts`, `design_spec.md`
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -

---

### **Design Backend Agent (.NET)**
- **ID:** `design_backend_agent`
- **Type:** Layer-Specialist
- **Category:** Design
- **Layer:** Backend (.NET)
- **Status:** ?? Planned
- **Implementation Phase:** Fase 3
- **Location:** `layer-agents/design/backend-dotnet/`
- **Responsibilities:**
  - RESTful API design
  - .NET solution structure (Clean Architecture)
  - OpenAPI specification
  - Authentication/authorization strategy
  - Middleware pipeline design
- **Input:** Requirements, database schema
- **Output:** `api_specification.yaml`, `architecture_diagram.mermaid`, `dotnet_structure.md`
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -

---

### **Design Database Agent (PostgreSQL)**
- **ID:** `design_database_agent`
- **Type:** Layer-Specialist
- **Category:** Design
- **Layer:** Database (PostgreSQL)
- **Status:** ?? Planned
- **Implementation Phase:** Fase 3
- **Location:** `layer-agents/design/database-postgresql/`
- **Responsibilities:**
  - Database schema design
  - Normalization (3NF)
  - Index strategy
  - Constraint definition
  - Migration planning
- **Input:** Requirements, API design
- **Output:** `database_schema.sql`, `erd_diagram.mermaid`, `indexing_strategy.md`, `migration_plan.md`
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -

---

### **Design Mobile Agent (Ionic)**
- **ID:** `design_mobile_agent`
- **Type:** Layer-Specialist
- **Category:** Design
- **Layer:** Mobile (Ionic)
- **Status:** ?? Planned
- **Implementation Phase:** Fase 3
- **Location:** `layer-agents/design/mobile-ionic/`
- **Responsibilities:**
  - Ionic component architecture
  - Mobile-specific UI patterns
  - Native plugin integration strategy
  - Offline-first strategy
  - Mobile navigation design
- **Input:** Requirements, frontend design
- **Output:** `mobile_component_diagram.mermaid`, `ionic_structure.ts`, `native_plugins.json`, `mobile_design_spec.md`
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -

---

## ?? BUILD AGENTS (Layer-Specific)

### **Build Frontend Agent (Angular)**
- **ID:** `build_frontend_agent`
- **Type:** Layer-Specialist
- **Category:** Build
- **Layer:** Frontend (Angular)
- **Status:** ?? Planned
- **Implementation Phase:** Fase 4
- **Location:** `layer-agents/build/frontend-angular/`
- **Responsibilities:**
  - Generate complete Angular application code
  - Components, services, guards, interceptors
  - Routing configuration
  - State management implementation
  - Commit to GitHub repo
- **Input:** Design from design_frontend_agent
- **Output:** Complete Angular app in `frontend-angular` GitHub repo
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -
- **Notes:** CRITICAL - Production-ready code generation

---

### **Build Backend Agent (.NET)**
- **ID:** `build_backend_agent`
- **Type:** Layer-Specialist
- **Category:** Build
- **Layer:** Backend (.NET)
- **Status:** ?? Planned
- **Implementation Phase:** Fase 4
- **Location:** `layer-agents/build/backend-dotnet/`
- **Responsibilities:**
  - Generate complete .NET solution
  - Controllers, services, repositories
  - Entity Framework context and migrations
  - Authentication setup (JWT)
  - Dependency injection configuration
  - Commit to GitHub repo
- **Input:** Design from design_backend_agent, database schema
- **Output:** Complete .NET solution in `backend-dotnet` GitHub repo
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -
- **Notes:** CRITICAL - Production-ready code generation

---

### **Build Database Agent (PostgreSQL)**
- **ID:** `build_database_agent`
- **Type:** Layer-Specialist
- **Category:** Build
- **Layer:** Database (PostgreSQL)
- **Status:** ?? Planned
- **Implementation Phase:** Fase 4
- **Location:** `layer-agents/build/database-postgresql/`
- **Responsibilities:**
  - Generate DDL migration scripts
  - Stored procedures
  - Views
  - Seed data
  - Rollback scripts
  - Commit to GitHub repo
- **Input:** Design from design_database_agent
- **Output:** SQL scripts in `database-postgresql` GitHub repo
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -

---

### **Build Mobile Agent (Ionic)**
- **ID:** `build_mobile_agent`
- **Type:** Layer-Specialist
- **Category:** Build
- **Layer:** Mobile (Ionic)
- **Status:** ?? Planned
- **Implementation Phase:** Fase 4
- **Location:** `layer-agents/build/mobile-ionic/`
- **Responsibilities:**
  - Generate complete Ionic application
  - Pages, services, guards
  - Capacitor configuration
  - Native plugin integration
  - Offline storage implementation
  - Commit to GitHub repo
- **Input:** Design from design_mobile_agent, API spec
- **Output:** Complete Ionic app in `mobile-ionic` GitHub repo
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -

---

## ?? TEST AGENTS (Layer-Specific)

### **Test Frontend Agent (Angular)**
- **ID:** `test_frontend_agent`
- **Type:** Layer-Specialist
- **Category:** Test
- **Layer:** Frontend (Angular)
- **Status:** ?? Planned
- **Implementation Phase:** Fase 5
- **Location:** `layer-agents/test/frontend-angular/`
- **Responsibilities:**
  - Generate unit tests (Jasmine/Karma)
  - Generate E2E tests (Cypress/Playwright)
  - Execute test suite
  - Generate coverage report
  - Identify missing tests
- **Input:** Code from build_frontend_agent
- **Output:** Test files, `test_results.json`, `coverage_report.html`
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -

---

### **Test Backend Agent (.NET)**
- **ID:** `test_backend_agent`
- **Type:** Layer-Specialist
- **Category:** Test
- **Layer:** Backend (.NET)
- **Status:** ?? Planned
- **Implementation Phase:** Fase 5
- **Location:** `layer-agents/test/backend-dotnet/`
- **Responsibilities:**
  - Generate xUnit tests
  - Generate integration tests
  - Execute test suite
  - Generate coverage report
  - Identify missing tests
- **Input:** Code from build_backend_agent
- **Output:** Test files, `test_results.json`, `coverage_report.html`
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -

---

### **Test Database Agent (PostgreSQL)**
- **ID:** `test_database_agent`
- **Type:** Layer-Specialist
- **Category:** Test
- **Layer:** Database (PostgreSQL)
- **Status:** ?? Planned
- **Implementation Phase:** Fase 5
- **Location:** `layer-agents/test/database-postgresql/`
- **Responsibilities:**
  - Generate SQL test scripts
  - Test data integrity constraints
  - Test migrations (up/down)
  - Performance testing
  - Validate schema correctness
- **Input:** SQL scripts from build_database_agent
- **Output:** Test scripts, `db_test_results.json`
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -

---

### **Test Mobile Agent (Ionic)**
- **ID:** `test_mobile_agent`
- **Type:** Layer-Specialist
- **Category:** Test
- **Layer:** Mobile (Ionic)
- **Status:** ?? Planned
- **Implementation Phase:** Fase 5
- **Location:** `layer-agents/test/mobile-ionic/`
- **Responsibilities:**
  - Generate unit tests (Jasmine)
  - Generate E2E tests
  - Execute on emulators
  - Test offline functionality
  - Generate coverage report
- **Input:** Code from build_mobile_agent
- **Output:** Test files, `mobile_test_results.json`
- **Runtime:** Python 3.11+
- **Model:** Azure OpenAI GPT-4
- **Completion Date:** -

---

## ?? Development Roadmap

**Fase 1 (Current):** Orchestrator  
**Fase 2:** Discovery, Plan, Document  
**Fase 3:** 4 Design Agents  
**Fase 4:** 4 Build Agents ?? Complex  
**Fase 5:** 4 Test Agents  
**Fase 6:** CI/CD, Monitor  
**Fase 7:** Integration Testing  

---

*This document is updated as agents are implemented and tested*
