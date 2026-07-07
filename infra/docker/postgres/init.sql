-- Toofan Express — PostgreSQL initialisation script
-- Runs once on first container boot.

-- Required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";     -- Fast text search on headlines
CREATE EXTENSION IF NOT EXISTS "btree_gin";   -- Composite GIN indexes

-- Application schemas (separation of concerns)
CREATE SCHEMA IF NOT EXISTS toofan;
CREATE SCHEMA IF NOT EXISTS toofan_audit;
CREATE SCHEMA IF NOT EXISTS toofan_events;

-- Default timezone
SET TIMEZONE TO 'Asia/Kolkata';

-- Reasonable defaults for newspaper workloads
ALTER SYSTEM SET shared_buffers = '512MB';
ALTER SYSTEM SET effective_cache_size = '2GB';
ALTER SYSTEM SET work_mem = '16MB';
ALTER SYSTEM SET maintenance_work_mem = '128MB';
ALTER SYSTEM SET random_page_cost = 1.1;
ALTER SYSTEM SET effective_io_concurrency = 200;
ALTER SYSTEM SET log_min_duration_statement = 500;
ALTER SYSTEM SET statement_timeout = '30s';
ALTER SYSTEM SET idle_in_transaction_session_timeout = '60s';
