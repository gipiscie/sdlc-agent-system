-- PostgreSQL Schema for SDLC Agent System
-- Version: 1.0.0
-- Description: Schema for context store (projects, artifacts, phases, agents)

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- PROJECTS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS projects (
    project_id VARCHAR(100) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    status VARCHAR(50) NOT NULL DEFAULT 'CREATED',
    current_phase VARCHAR(100),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    
    CONSTRAINT projects_status_check CHECK (
        status IN ('CREATED', 'IN_PROGRESS', 'COMPLETED', 'FAILED', 'BLOCKED', 'CANCELLED')
    )
);

CREATE INDEX idx_projects_status ON projects(status);
CREATE INDEX idx_projects_created_at ON projects(created_at);
CREATE INDEX idx_projects_metadata ON projects USING GIN (metadata);

-- ============================================================================
-- ARTIFACTS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS artifacts (
    artifact_id SERIAL PRIMARY KEY,
    project_id VARCHAR(100) NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    phase VARCHAR(100) NOT NULL,
    agent_id VARCHAR(100) NOT NULL,
    artifact_name VARCHAR(255) NOT NULL,
    artifact_type VARCHAR(50) NOT NULL,
    content_url TEXT NOT NULL,
    version VARCHAR(50) NOT NULL DEFAULT '1.0.0',
    content_hash VARCHAR(128) NOT NULL,
    size_bytes BIGINT NOT NULL CHECK (size_bytes >= 0),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    
    CONSTRAINT artifacts_type_check CHECK (
        artifact_type IN (
            'REQUIREMENTS_DOC', 'PROJECT_PLAN', 
            'DESIGN_FRONTEND', 'DESIGN_BACKEND', 'DESIGN_DATABASE', 'DESIGN_MOBILE',
            'CODE_FRONTEND', 'CODE_BACKEND', 'CODE_DATABASE', 'CODE_MOBILE',
            'TEST_RESULTS', 'DOCUMENTATION', 'DEPLOYMENT_CONFIG', 'MONITORING_CONFIG'
        )
    )
);

CREATE INDEX idx_artifacts_project_id ON artifacts(project_id);
CREATE INDEX idx_artifacts_phase ON artifacts(phase);
CREATE INDEX idx_artifacts_agent_id ON artifacts(agent_id);
CREATE INDEX idx_artifacts_type ON artifacts(artifact_type);
CREATE INDEX idx_artifacts_created_at ON artifacts(created_at);
CREATE INDEX idx_artifacts_content_hash ON artifacts(content_hash);
CREATE INDEX idx_artifacts_metadata ON artifacts USING GIN (metadata);

-- ============================================================================
-- PHASE HISTORY TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS phase_history (
    history_id SERIAL PRIMARY KEY,
    project_id VARCHAR(100) NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    phase VARCHAR(100) NOT NULL,
    status VARCHAR(50) NOT NULL,
    started_at TIMESTAMP WITH TIME ZONE NOT NULL,
    completed_at TIMESTAMP WITH TIME ZONE,
    agent_ids TEXT[] DEFAULT '{}',
    error_message TEXT,
    metadata JSONB DEFAULT '{}',
    
    CONSTRAINT phase_history_status_check CHECK (
        status IN ('STARTED', 'IN_PROGRESS', 'COMPLETED', 'FAILED', 'BLOCKED', 'CANCELLED')
    )
);

CREATE INDEX idx_phase_history_project_id ON phase_history(project_id);
CREATE INDEX idx_phase_history_phase ON phase_history(phase);
CREATE INDEX idx_phase_history_status ON phase_history(status);
CREATE INDEX idx_phase_history_started_at ON phase_history(started_at);
CREATE INDEX idx_phase_history_metadata ON phase_history USING GIN (metadata);

-- ============================================================================
-- AGENT STATUS TABLE
-- ============================================================================
CREATE TABLE IF NOT EXISTS agent_status (
    agent_id VARCHAR(100) PRIMARY KEY,
    status VARCHAR(50) NOT NULL,
    current_project_id VARCHAR(100) REFERENCES projects(project_id) ON DELETE SET NULL,
    metadata JSONB DEFAULT '{}',
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    
    CONSTRAINT agent_status_status_check CHECK (
        status IN ('IDLE', 'BUSY', 'ERROR', 'OFFLINE', 'MAINTENANCE')
    )
);

CREATE INDEX idx_agent_status_status ON agent_status(status);
CREATE INDEX idx_agent_status_project_id ON agent_status(current_project_id);
CREATE INDEX idx_agent_status_updated_at ON agent_status(updated_at);
CREATE INDEX idx_agent_status_metadata ON agent_status USING GIN (metadata);

-- ============================================================================
-- FUNCTIONS AND TRIGGERS
-- ============================================================================

-- Update updated_at timestamp automatically
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Trigger for projects table
DROP TRIGGER IF EXISTS update_projects_updated_at ON projects;
CREATE TRIGGER update_projects_updated_at
    BEFORE UPDATE ON projects
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Trigger for agent_status table
DROP TRIGGER IF EXISTS update_agent_status_updated_at ON agent_status;
CREATE TRIGGER update_agent_status_updated_at
    BEFORE UPDATE ON agent_status
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- VIEWS
-- ============================================================================

-- View: Active projects with artifact counts
CREATE OR REPLACE VIEW v_active_projects AS
SELECT 
    p.project_id,
    p.name,
    p.status,
    p.current_phase,
    p.created_at,
    p.updated_at,
    COUNT(DISTINCT a.artifact_id) as artifact_count,
    COUNT(DISTINCT a.phase) as phases_with_artifacts
FROM projects p
LEFT JOIN artifacts a ON p.project_id = a.project_id
WHERE p.status NOT IN ('COMPLETED', 'CANCELLED')
GROUP BY p.project_id, p.name, p.status, p.current_phase, p.created_at, p.updated_at;

-- View: Agent workload
CREATE OR REPLACE VIEW v_agent_workload AS
SELECT 
    agent_id,
    status,
    current_project_id,
    updated_at,
    EXTRACT(EPOCH FROM (NOW() - updated_at)) as seconds_since_update
FROM agent_status
ORDER BY status, updated_at DESC;

-- View: Project progress summary
CREATE OR REPLACE VIEW v_project_progress AS
SELECT 
    p.project_id,
    p.name,
    p.status,
    p.current_phase,
    COUNT(DISTINCT ph.phase) as completed_phases,
    COUNT(DISTINCT a.artifact_id) as total_artifacts,
    SUM(a.size_bytes) as total_artifact_size_bytes,
    MAX(ph.completed_at) as last_phase_completed_at
FROM projects p
LEFT JOIN phase_history ph ON p.project_id = ph.project_id AND ph.status = 'COMPLETED'
LEFT JOIN artifacts a ON p.project_id = a.project_id
GROUP BY p.project_id, p.name, p.status, p.current_phase;

-- ============================================================================
-- SAMPLE DATA (for development/testing)
-- ============================================================================

-- Insert sample project (commented out for production)
-- INSERT INTO projects (project_id, name, description, status, current_phase)
-- VALUES ('proj_sample_001', 'Sample TODO App', 'Simple todo application for testing', 'CREATED', 'DISCOVERY')
-- ON CONFLICT (project_id) DO NOTHING;

-- ============================================================================
-- GRANTS (adjust based on your security requirements)
-- ============================================================================

-- Grant permissions to agent user (adjust username as needed)
-- GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO agent_user;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO agent_user;
-- GRANT SELECT ON ALL VIEWS IN SCHEMA public TO agent_user;

-- ============================================================================
-- MAINTENANCE QUERIES (for reference)
-- ============================================================================

-- Clean up old completed projects (older than 90 days)
-- DELETE FROM projects 
-- WHERE status = 'COMPLETED' 
-- AND updated_at < NOW() - INTERVAL '90 days';

-- Find orphaned artifacts (artifacts without projects)
-- SELECT * FROM artifacts a 
-- WHERE NOT EXISTS (SELECT 1 FROM projects p WHERE p.project_id = a.project_id);

-- Agent health check
-- SELECT agent_id, status, 
--        EXTRACT(EPOCH FROM (NOW() - updated_at)) as seconds_offline
-- FROM agent_status 
-- WHERE updated_at < NOW() - INTERVAL '5 minutes';

-- ============================================================================
-- INDEXES FOR PERFORMANCE (additional optimization)
-- ============================================================================

-- Composite index for common queries
CREATE INDEX IF NOT EXISTS idx_artifacts_project_phase ON artifacts(project_id, phase);
CREATE INDEX IF NOT EXISTS idx_phase_history_project_status ON phase_history(project_id, status);

-- ============================================================================
-- COMPLETED
-- ============================================================================

-- Verify schema
SELECT 'Schema initialized successfully' as status;
