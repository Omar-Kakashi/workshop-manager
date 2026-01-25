-- ===========================================
-- Workshop Manager - Database Initialization
-- ===========================================

-- Create master database (already created by POSTGRES_DB env var)
-- This script creates the default tenant template database

-- Create default tenant template database
CREATE DATABASE workshop_default;

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE workshop_master TO postgres;
GRANT ALL PRIVILEGES ON DATABASE workshop_default TO postgres;

-- Log completion
DO $$
BEGIN
    RAISE NOTICE 'Workshop Manager databases initialized successfully';
END $$;
