"""
Pydantic models for SDLC artifacts.

Defines data models for all artifact types produced during
the software development lifecycle.
"""

import uuid
from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict, Any

from pydantic import BaseModel, Field, HttpUrl, validator


class ArtifactType(str, Enum):
    """Artifact type enumeration."""
    REQUIREMENTS_DOC = "REQUIREMENTS_DOC"
    PROJECT_PLAN = "PROJECT_PLAN"
    DESIGN_FRONTEND = "DESIGN_FRONTEND"
    DESIGN_BACKEND = "DESIGN_BACKEND"
    DESIGN_DATABASE = "DESIGN_DATABASE"
    DESIGN_MOBILE = "DESIGN_MOBILE"
    CODE_FRONTEND = "CODE_FRONTEND"
    CODE_BACKEND = "CODE_BACKEND"
    CODE_DATABASE = "CODE_DATABASE"
    CODE_MOBILE = "CODE_MOBILE"
    TEST_RESULTS = "TEST_RESULTS"
    DOCUMENTATION = "DOCUMENTATION"
    DEPLOYMENT_CONFIG = "DEPLOYMENT_CONFIG"
    MONITORING_CONFIG = "MONITORING_CONFIG"


class Priority(str, Enum):
    """Priority levels."""
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class Artifact(BaseModel):
    """
    Base artifact model.
    
    All artifacts inherit from this base class with common
    metadata fields.
    """
    
    artifact_id: str = Field(
        default_factory=lambda: f"art_{uuid.uuid4().hex[:12]}",
        description="Unique artifact identifier"
    )
    project_id: str = Field(..., description="Project identifier")
    phase: str = Field(..., description="SDLC phase")
    agent_id: str = Field(..., description="Agent that created artifact")
    artifact_type: ArtifactType = Field(..., description="Type of artifact")
    artifact_name: str = Field(..., description="Human-readable name")
    version: str = Field(default="1.0.0", description="Artifact version")
    content_hash: str = Field(..., description="SHA256 hash of content")
    size_bytes: int = Field(..., ge=0, description="Artifact size in bytes")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        use_enum_values = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class Requirement(BaseModel):
    """Individual functional or non-functional requirement."""
    
    requirement_id: str = Field(
        default_factory=lambda: f"req_{uuid.uuid4().hex[:8]}",
        description="Unique requirement ID"
    )
    title: str = Field(..., min_length=1, max_length=200, description="Requirement title")
    description: str = Field(..., min_length=1, description="Detailed description")
    priority: Priority = Field(default=Priority.MEDIUM, description="Requirement priority")
    category: str = Field(..., description="Category (FUNCTIONAL, NON_FUNCTIONAL, TECHNICAL)")
    user_story: Optional[str] = Field(None, description="User story format")
    acceptance_criteria: List[str] = Field(default_factory=list, description="Acceptance criteria")
    dependencies: List[str] = Field(default_factory=list, description="Dependent requirement IDs")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")
    
    @validator('category')
    def validate_category(cls, v):
        """Validate requirement category."""
        valid_categories = ["FUNCTIONAL", "NON_FUNCTIONAL", "TECHNICAL", "BUSINESS", "SECURITY"]
        if v.upper() not in valid_categories:
            raise ValueError(f"Category must be one of {valid_categories}")
        return v.upper()
    
    class Config:
        json_schema_extra = {
            "example": {
                "requirement_id": "req_abc12345",
                "title": "User Authentication",
                "description": "System must support secure user authentication",
                "priority": "HIGH",
                "category": "SECURITY",
                "user_story": "As a user, I want to securely log in...",
                "acceptance_criteria": ["Password must be encrypted", "Support 2FA"],
                "tags": ["auth", "security"]
            }
        }


class RequirementsDocument(BaseModel):
    """Complete requirements document artifact."""
    
    document_id: str = Field(
        default_factory=lambda: f"reqdoc_{uuid.uuid4().hex[:12]}",
        description="Document identifier"
    )
    project_name: str = Field(..., description="Project name")
    project_description: str = Field(..., description="High-level project description")
    requirements: List[Requirement] = Field(..., min_items=1, description="List of requirements")
    technical_constraints: Dict[str, str] = Field(
        default_factory=dict,
        description="Technical constraints and limitations"
    )
    assumptions: List[str] = Field(default_factory=list, description="Project assumptions")
    risks: List[Dict[str, str]] = Field(
        default_factory=list,
        description="Identified risks with mitigation strategies"
    )
    stakeholders: List[Dict[str, str]] = Field(
        default_factory=list,
        description="Project stakeholders and roles"
    )
    glossary: Dict[str, str] = Field(
        default_factory=dict,
        description="Terms and definitions"
    )
    version: str = Field(default="1.0.0", description="Document version")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    @validator('requirements')
    def validate_requirements_not_empty(cls, v):
        """Ensure at least one requirement exists."""
        if not v:
            raise ValueError("Requirements list cannot be empty")
        return v
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class Milestone(BaseModel):
    """Project milestone."""
    
    milestone_id: str = Field(
        default_factory=lambda: f"ms_{uuid.uuid4().hex[:8]}",
        description="Milestone ID"
    )
    name: str = Field(..., description="Milestone name")
    description: str = Field(..., description="Milestone description")
    target_date: datetime = Field(..., description="Target completion date")
    dependencies: List[str] = Field(default_factory=list, description="Dependent milestone IDs")
    deliverables: List[str] = Field(default_factory=list, description="Expected deliverables")


class TaskBreakdown(BaseModel):
    """Task breakdown for project plan."""
    
    task_id: str = Field(
        default_factory=lambda: f"task_{uuid.uuid4().hex[:8]}",
        description="Task ID"
    )
    phase: str = Field(..., description="SDLC phase")
    task_name: str = Field(..., description="Task name")
    description: str = Field(..., description="Task description")
    assigned_agent: str = Field(..., description="Agent assigned to task")
    estimated_hours: float = Field(..., ge=0, description="Estimated effort in hours")
    dependencies: List[str] = Field(default_factory=list, description="Dependent task IDs")
    priority: Priority = Field(default=Priority.MEDIUM)


class RiskAssessment(BaseModel):
    """Risk assessment entry."""
    
    risk_id: str = Field(
        default_factory=lambda: f"risk_{uuid.uuid4().hex[:8]}",
        description="Risk ID"
    )
    description: str = Field(..., description="Risk description")
    probability: str = Field(..., description="Probability (LOW, MEDIUM, HIGH)")
    impact: str = Field(..., description="Impact (LOW, MEDIUM, HIGH, CRITICAL)")
    mitigation_strategy: str = Field(..., description="Risk mitigation strategy")
    owner: str = Field(..., description="Risk owner")
    
    @validator('probability', 'impact')
    def validate_level(cls, v, field):
        """Validate probability and impact levels."""
        valid_levels = ["LOW", "MEDIUM", "HIGH"]
        if field.name == "impact":
            valid_levels.append("CRITICAL")
        
        if v.upper() not in valid_levels:
            raise ValueError(f"{field.name} must be one of {valid_levels}")
        return v.upper()


class ProjectPlan(BaseModel):
    """Complete project plan artifact."""
    
    plan_id: str = Field(
        default_factory=lambda: f"plan_{uuid.uuid4().hex[:12]}",
        description="Plan identifier"
    )
    project_id: str = Field(..., description="Project identifier")
    project_name: str = Field(..., description="Project name")
    start_date: datetime = Field(..., description="Project start date")
    target_end_date: datetime = Field(..., description="Target completion date")
    milestones: List[Milestone] = Field(..., description="Project milestones")
    task_breakdown: List[TaskBreakdown] = Field(..., description="Detailed task breakdown")
    risk_assessment: List[RiskAssessment] = Field(default_factory=list, description="Risk assessments")
    resource_allocation: Dict[str, Any] = Field(
        default_factory=dict,
        description="Resource allocation plan"
    )
    budget_estimate: Optional[Dict[str, float]] = Field(
        None,
        description="Budget estimates by category"
    )
    success_criteria: List[str] = Field(default_factory=list, description="Success criteria")
    version: str = Field(default="1.0.0")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class DesignArtifact(BaseModel):
    """Design artifact for specific layer."""
    
    design_id: str = Field(
        default_factory=lambda: f"design_{uuid.uuid4().hex[:12]}",
        description="Design identifier"
    )
    project_id: str = Field(..., description="Project identifier")
    layer: str = Field(..., description="Layer (FRONTEND, BACKEND, DATABASE, MOBILE)")
    design_name: str = Field(..., description="Design artifact name")
    diagram_url: Optional[str] = Field(None, description="URL to design diagrams")
    specification_url: Optional[str] = Field(None, description="URL to detailed specifications")
    architecture_patterns: List[str] = Field(
        default_factory=list,
        description="Architectural patterns used"
    )
    technology_stack: Dict[str, str] = Field(
        default_factory=dict,
        description="Technology choices"
    )
    api_specifications: Optional[Dict[str, Any]] = Field(
        None,
        description="API specifications (OpenAPI, GraphQL schema, etc.)"
    )
    data_models: Optional[Dict[str, Any]] = Field(
        None,
        description="Data model definitions"
    )
    component_hierarchy: Optional[Dict[str, Any]] = Field(
        None,
        description="Component/module hierarchy"
    )
    security_considerations: List[str] = Field(
        default_factory=list,
        description="Security design considerations"
    )
    version: str = Field(default="1.0.0")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    @validator('layer')
    def validate_layer(cls, v):
        """Validate layer value."""
        valid_layers = ["FRONTEND", "BACKEND", "DATABASE", "MOBILE"]
        if v.upper() not in valid_layers:
            raise ValueError(f"Layer must be one of {valid_layers}")
        return v.upper()
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class CodeArtifact(BaseModel):
    """Code artifact metadata."""
    
    code_id: str = Field(
        default_factory=lambda: f"code_{uuid.uuid4().hex[:12]}",
        description="Code artifact identifier"
    )
    project_id: str = Field(..., description="Project identifier")
    layer: str = Field(..., description="Layer (FRONTEND, BACKEND, DATABASE, MOBILE)")
    repository_url: str = Field(..., description="Git repository URL")
    branch: str = Field(default="main", description="Git branch")
    commit_hash: str = Field(..., description="Git commit hash")
    language: str = Field(..., description="Primary programming language")
    framework: Optional[str] = Field(None, description="Framework used")
    build_command: Optional[str] = Field(None, description="Build command")
    test_command: Optional[str] = Field(None, description="Test command")
    dependencies: Dict[str, str] = Field(
        default_factory=dict,
        description="Dependencies and versions"
    )
    code_statistics: Optional[Dict[str, int]] = Field(
        None,
        description="Code statistics (lines, files, etc.)"
    )
    quality_metrics: Optional[Dict[str, Any]] = Field(
        None,
        description="Code quality metrics"
    )
    version: str = Field(default="1.0.0")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    @validator('layer')
    def validate_layer(cls, v):
        """Validate layer value."""
        valid_layers = ["FRONTEND", "BACKEND", "DATABASE", "MOBILE"]
        if v.upper() not in valid_layers:
            raise ValueError(f"Layer must be one of {valid_layers}")
        return v.upper()
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class TestCase(BaseModel):
    """Individual test case result."""
    
    test_id: str = Field(
        default_factory=lambda: f"test_{uuid.uuid4().hex[:8]}",
        description="Test case ID"
    )
    test_name: str = Field(..., description="Test name")
    test_type: str = Field(..., description="Type (UNIT, INTEGRATION, E2E, PERFORMANCE)")
    status: str = Field(..., description="Status (PASSED, FAILED, SKIPPED)")
    duration_ms: int = Field(..., ge=0, description="Test duration in milliseconds")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    stack_trace: Optional[str] = Field(None, description="Stack trace if failed")
    
    @validator('test_type')
    def validate_test_type(cls, v):
        """Validate test type."""
        valid_types = ["UNIT", "INTEGRATION", "E2E", "PERFORMANCE", "SECURITY", "SMOKE"]
        if v.upper() not in valid_types:
            raise ValueError(f"Test type must be one of {valid_types}")
        return v.upper()
    
    @validator('status')
    def validate_status(cls, v):
        """Validate test status."""
        valid_statuses = ["PASSED", "FAILED", "SKIPPED", "ERROR"]
        if v.upper() not in valid_statuses:
            raise ValueError(f"Status must be one of {valid_statuses}")
        return v.upper()


class TestResult(BaseModel):
    """Test execution results artifact."""
    
    result_id: str = Field(
        default_factory=lambda: f"testres_{uuid.uuid4().hex[:12]}",
        description="Result identifier"
    )
    project_id: str = Field(..., description="Project identifier")
    layer: str = Field(..., description="Layer tested")
    test_type: str = Field(..., description="Overall test type")
    test_suite_name: str = Field(..., description="Test suite name")
    total_tests: int = Field(..., ge=0, description="Total number of tests")
    passed: int = Field(..., ge=0, description="Number of passed tests")
    failed: int = Field(..., ge=0, description="Number of failed tests")
    skipped: int = Field(default=0, ge=0, description="Number of skipped tests")
    coverage_percent: Optional[float] = Field(
        None,
        ge=0.0,
        le=100.0,
        description="Code coverage percentage"
    )
    duration_ms: int = Field(..., ge=0, description="Total execution time")
    test_cases: List[TestCase] = Field(default_factory=list, description="Individual test cases")
    report_url: Optional[str] = Field(None, description="URL to detailed test report")
    coverage_report_url: Optional[str] = Field(None, description="URL to coverage report")
    executed_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    @validator('passed', 'failed', 'skipped')
    def validate_test_counts(cls, v, values):
        """Validate test count consistency."""
        if 'total_tests' in values:
            total = values.get('total_tests', 0)
            # This will be called for each field, so we can't validate the sum yet
            # Will be validated in root_validator
        return v
    
    @validator('test_type')
    def validate_test_type(cls, v):
        """Validate test type."""
        valid_types = ["UNIT", "INTEGRATION", "E2E", "PERFORMANCE", "SECURITY", "FULL"]
        if v.upper() not in valid_types:
            raise ValueError(f"Test type must be one of {valid_types}")
        return v.upper()
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class DocumentationArtifact(BaseModel):
    """Documentation artifact."""
    
    doc_id: str = Field(
        default_factory=lambda: f"doc_{uuid.uuid4().hex[:12]}",
        description="Documentation identifier"
    )
    project_id: str = Field(..., description="Project identifier")
    doc_type: str = Field(..., description="Documentation type (API, USER, DEVELOPER, DEPLOYMENT)")
    title: str = Field(..., description="Document title")
    content_url: str = Field(..., description="URL to documentation content")
    format: str = Field(default="MARKDOWN", description="Documentation format")
    sections: List[Dict[str, str]] = Field(
        default_factory=list,
        description="Document sections with titles and URLs"
    )
    version: str = Field(default="1.0.0")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


# TODO: Add unit tests for all artifact models
# TODO: Add validation for cross-field constraints
# TODO: Add artifact serialization to file formats (JSON, YAML, Markdown)
# TODO: Add artifact comparison/diff functionality
# TODO: Add artifact versioning and history tracking
