-- Brand Intelligence System - Database Schema
-- PostgreSQL 12+

-- Table: brands
-- Stores brand definitions from config
CREATE TABLE IF NOT EXISTS brands (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    brand_type VARCHAR(50) NOT NULL, -- 'primary', 'competitor'
    aliases JSONB,
    keywords JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table: data_sources
-- Registry of all data sources
CREATE TABLE IF NOT EXISTS data_sources (
    id SERIAL PRIMARY KEY,
    source_name VARCHAR(100) NOT NULL UNIQUE,
    source_type VARCHAR(50) NOT NULL, -- 'rss', 'reddit', 'scrapy', 'hackernews'
    enabled BOOLEAN DEFAULT TRUE,
    config JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table: raw_mentions
-- Core table storing all raw brand mentions
CREATE TABLE IF NOT EXISTS raw_mentions (
    id SERIAL PRIMARY KEY,
    brand_id INTEGER REFERENCES brands(id),
    source_id INTEGER REFERENCES data_sources(id),
    
    -- Content fields
    title TEXT,
    content TEXT,
    url TEXT UNIQUE,
    author VARCHAR(255),
    
    -- Temporal fields
    published_at TIMESTAMP,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Metadata
    source_metadata JSONB, -- Additional source-specific data
    matched_keywords JSONB, -- Keywords that triggered the match
    
    -- Indexing
    CONSTRAINT unique_url_source UNIQUE(url, source_id)
);

-- Table: scraping_logs
-- Tracks scraping job execution and health
CREATE TABLE IF NOT EXISTS scraping_logs (
    id SERIAL PRIMARY KEY,
    source_id INTEGER REFERENCES data_sources(id),
    started_at TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    status VARCHAR(50) NOT NULL, -- 'success', 'failed', 'partial'
    items_scraped INTEGER DEFAULT 0,
    error_message TEXT,
    execution_time_seconds INTEGER
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_mentions_brand ON raw_mentions(brand_id);
CREATE INDEX IF NOT EXISTS idx_mentions_source ON raw_mentions(source_id);
CREATE INDEX IF NOT EXISTS idx_mentions_scraped_at ON raw_mentions(scraped_at);
CREATE INDEX IF NOT EXISTS idx_mentions_published_at ON raw_mentions(published_at);
CREATE INDEX IF NOT EXISTS idx_mentions_url ON raw_mentions(url);
CREATE INDEX IF NOT EXISTS idx_scraping_logs_source ON scraping_logs(source_id);
CREATE INDEX IF NOT EXISTS idx_scraping_logs_started ON scraping_logs(started_at);

-- Full-text search index on content
CREATE INDEX IF NOT EXISTS idx_mentions_content_fts ON raw_mentions USING gin(to_tsvector('english', content));
CREATE INDEX IF NOT EXISTS idx_mentions_title_fts ON raw_mentions USING gin(to_tsvector('english', title));

-- View: mention_stats (for KPI calculation)
CREATE OR REPLACE VIEW mention_stats AS
SELECT 
    b.name AS brand_name,
    b.brand_type,
    ds.source_type,
    ds.source_name,
    DATE(rm.scraped_at) AS mention_date,
    COUNT(*) AS mention_count
FROM raw_mentions rm
JOIN brands b ON rm.brand_id = b.id
JOIN data_sources ds ON rm.source_id = ds.id
GROUP BY b.name, b.brand_type, ds.source_type, ds.source_name, DATE(rm.scraped_at);

-- View: scraper_health
CREATE OR REPLACE VIEW scraper_health AS
SELECT 
    ds.source_name,
    ds.source_type,
    COUNT(*) AS total_runs,
    SUM(CASE WHEN sl.status = 'success' THEN 1 ELSE 0 END) AS successful_runs,
    ROUND(AVG(sl.execution_time_seconds), 2) AS avg_execution_time,
    MAX(sl.started_at) AS last_run_at
FROM scraping_logs sl
JOIN data_sources ds ON sl.source_id = ds.id
GROUP BY ds.source_name, ds.source_type;