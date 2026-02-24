-- Supabase Database Initialization Script
-- This script creates the necessary tables for the AI CRM HCP Module
-- Note: SQLAlchemy will auto-create these tables when you run the backend
-- This script is provided for reference or manual setup

-- Enable UUID extension (if not already enabled)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Table: Healthcare Professionals (HCPs)
CREATE TABLE IF NOT EXISTS hcp (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    specialty VARCHAR(255),
    hospital VARCHAR(255),
    email VARCHAR(255),
    phone VARCHAR(50),
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100),
    tier VARCHAR(10),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table: HCP Interactions
CREATE TABLE IF NOT EXISTS hcp_interaction (
    id SERIAL PRIMARY KEY,
    hcp_name VARCHAR(255) NOT NULL,
    interaction_type VARCHAR(50) DEFAULT 'Meeting',
    interaction_date DATE,
    interaction_time TIME,
    attendees TEXT,
    topics_discussed TEXT,
    materials_shared TEXT,
    samples_distributed TEXT,
    sentiment VARCHAR(50),
    outcomes TEXT,
    follow_up_actions TEXT,
    summary TEXT,
    extracted_entities JSONB,
    sentiment_score FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_hcp_name ON hcp(name);
CREATE INDEX IF NOT EXISTS idx_hcp_specialty ON hcp(specialty);
CREATE INDEX IF NOT EXISTS idx_hcp_hospital ON hcp(hospital);
CREATE INDEX IF NOT EXISTS idx_interaction_hcp_name ON hcp_interaction(hcp_name);
CREATE INDEX IF NOT EXISTS idx_interaction_date ON hcp_interaction(interaction_date);
CREATE INDEX IF NOT EXISTS idx_interaction_type ON hcp_interaction(interaction_type);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Add triggers to auto-update updated_at
DROP TRIGGER IF EXISTS update_hcp_updated_at ON hcp;
CREATE TRIGGER update_hcp_updated_at
    BEFORE UPDATE ON hcp
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_hcp_interaction_updated_at ON hcp_interaction;
CREATE TRIGGER update_hcp_interaction_updated_at
    BEFORE UPDATE ON hcp_interaction
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Insert sample data (optional - for testing)
INSERT INTO hcp (name, specialty, hospital, email, phone, city, state, country, tier)
VALUES 
    ('Dr. Sarah Johnson', 'Cardiology', 'City General Hospital', 'sarah.j@hospital.com', '+1-555-0101', 'New York', 'NY', 'USA', 'A'),
    ('Dr. Michael Chen', 'Oncology', 'Memorial Cancer Center', 'michael.c@cancer.org', '+1-555-0102', 'Los Angeles', 'CA', 'USA', 'A'),
    ('Dr. Emily Rodriguez', 'Neurology', 'Brain Health Institute', 'emily.r@brain.org', '+1-555-0103', 'Chicago', 'IL', 'USA', 'B')
ON CONFLICT DO NOTHING;

-- Verify tables created
SELECT 
    table_name,
    (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = t.table_name) as column_count
FROM information_schema.tables t
WHERE table_schema = 'public' 
    AND table_type = 'BASE TABLE'
    AND table_name IN ('hcp', 'hcp_interaction')
ORDER BY table_name;

-- Success message
DO $$
BEGIN
    RAISE NOTICE '✅ Supabase database initialized successfully!';
    RAISE NOTICE '📊 Tables created: hcp, hcp_interaction';
    RAISE NOTICE '🔍 Indexes created for optimized queries';
    RAISE NOTICE '⚡ Triggers added for auto-updating timestamps';
END $$;
