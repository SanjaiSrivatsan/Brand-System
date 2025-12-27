-- Brand Intelligence System - Database Schema (Single-Brand Edition)
-- PostgreSQL 12+ 
-- Adapted for local Indian retail (single restaurant monitoring)

-- Table: brand
-- Stores single monitored brand definition (simplified from multi-brand)
CREATE TABLE IF NOT EXISTS brand (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    brand_type VARCHAR(50) DEFAULT 'monitored', -- Always 'monitored' for single-brand
    aliases JSONB,
    keywords JSONB,
    products JSONB,  -- NEW: Menu items/products to track
    locations JSONB, -- NEW: Physical locations (branches)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table: data_sources
-- Registry of all data sources (updated for Indian sources)
CREATE TABLE IF NOT EXISTS data_sources (
    id SERIAL PRIMARY KEY,
    source_name VARCHAR(100) NOT NULL UNIQUE,
    source_type VARCHAR(50) NOT NULL, -- 'zomato', 'google_maps', 'rss', 'reddit', etc.
    enabled BOOLEAN DEFAULT TRUE,
    config JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table: mentions
-- Core table storing all brand mentions (simplified for single-brand)
-- brand_id removed since we only track one brand
CREATE TABLE IF NOT EXISTS mentions (
    id SERIAL PRIMARY KEY,
    source_id INTEGER REFERENCES data_sources(id),
    
    -- Content fields
    title TEXT,
    content TEXT,
    url TEXT,
    author VARCHAR(255),
    
    -- Temporal fields
    published_at TIMESTAMP,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- NEW: Sentiment analysis fields
    sentiment_score FLOAT,  -- -1 (negative) to +1 (positive)
    sentiment_category VARCHAR(20), -- 'positive', 'neutral', 'negative'
    
    -- NEW: Multilingual support
    original_language VARCHAR(10), -- 'en', 'ta', 'hi', etc.
    translated_content TEXT, -- English translation if needed
    
    -- NEW: Product/service tracking
    matched_products JSONB, -- Which products/dishes mentioned
    matched_locations JSONB, -- Which locations mentioned
    rating FLOAT, -- Platform rating (1-5 scale from Zomato/Google)
    
    -- Metadata
    source_metadata JSONB, -- Additional source-specific data
    matched_keywords JSONB, -- Keywords that triggered the match
    
    -- Response tracking
    response_status VARCHAR(20) DEFAULT 'pending', -- 'pending', 'responded', 'escalated'
    response_text TEXT,
    responded_at TIMESTAMP,
    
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

-- NEW TABLE: kpi_snapshots
-- Store daily KPI calculations for historical tracking
CREATE TABLE IF NOT EXISTS kpi_snapshots (
    id SERIAL PRIMARY KEY,
    snapshot_date DATE NOT NULL,
    kpi_name VARCHAR(100) NOT NULL,
    kpi_value FLOAT,
    dimensions JSONB, -- Store dimension values (e.g., {"source": "zomato"})
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_kpi_date_dims UNIQUE(snapshot_date, kpi_name, dimensions)
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_mentions_source ON mentions(source_id);
CREATE INDEX IF NOT EXISTS idx_mentions_scraped_at ON mentions(scraped_at);
CREATE INDEX IF NOT EXISTS idx_mentions_published_at ON mentions(published_at);
CREATE INDEX IF NOT EXISTS idx_mentions_url ON mentions(url);
CREATE INDEX IF NOT EXISTS idx_mentions_sentiment ON mentions(sentiment_category);
CREATE INDEX IF NOT EXISTS idx_mentions_rating ON mentions(rating);
CREATE INDEX IF NOT EXISTS idx_mentions_response_status ON mentions(response_status);
CREATE INDEX IF NOT EXISTS idx_scraping_logs_source ON scraping_logs(source_id);
CREATE INDEX IF NOT EXISTS idx_scraping_logs_started ON scraping_logs(started_at);
CREATE INDEX IF NOT EXISTS idx_kpi_snapshots_date ON kpi_snapshots(snapshot_date);

-- Full-text search index on content (with multilingual support consideration)
CREATE INDEX IF NOT EXISTS idx_mentions_content_fts ON mentions USING gin(to_tsvector('english', content));
CREATE INDEX IF NOT EXISTS idx_mentions_title_fts ON mentions USING gin(to_tsvector('english', title));
CREATE INDEX IF NOT EXISTS idx_mentions_translated_fts ON mentions USING gin(to_tsvector('english', COALESCE(translated_content, content)));

-- View: daily_mention_summary (for single brand)
CREATE OR REPLACE VIEW daily_mention_summary AS
SELECT 
    DATE(scraped_at) AS mention_date,
    COUNT(*) AS total_mentions,
    AVG(sentiment_score) AS avg_sentiment,
    SUM(CASE WHEN sentiment_category = 'positive' THEN 1 ELSE 0 END) AS positive_count,
    SUM(CASE WHEN sentiment_category = 'neutral' THEN 1 ELSE 0 END) AS neutral_count,
    SUM(CASE WHEN sentiment_category = 'negative' THEN 1 ELSE 0 END) AS negative_count,
    AVG(rating) AS avg_rating
FROM mentions
GROUP BY DATE(scraped_at)
ORDER BY mention_date DESC;

-- View: source_summary (by platform)
CREATE OR REPLACE VIEW source_summary AS
SELECT 
    ds.source_name,
    ds.source_type,
    COUNT(m.id) AS mention_count,
    AVG(m.sentiment_score) AS avg_sentiment,
    AVG(m.rating) AS avg_rating,
    MAX(m.scraped_at) AS last_mention_at
FROM data_sources ds
LEFT JOIN mentions m ON ds.id = m.source_id
GROUP BY ds.source_name, ds.source_type;

-- View: scraper_health
CREATE OR REPLACE VIEW scraper_health AS
SELECT 
    ds.source_name,
    ds.source_type,
    COUNT(*) AS total_runs,
    SUM(CASE WHEN sl.status = 'success' THEN 1 ELSE 0 END) AS successful_runs,
    ROUND(100.0 * SUM(CASE WHEN sl.status = 'success' THEN 1 ELSE 0 END) / COUNT(*), 2) AS success_rate,
    ROUND(AVG(sl.execution_time_seconds), 2) AS avg_execution_time,
    MAX(sl.started_at) AS last_run_at
FROM scraping_logs sl
JOIN data_sources ds ON sl.source_id = ds.id
GROUP BY ds.source_name, ds.source_type;

-- View: negative_reviews_pending_response
CREATE OR REPLACE VIEW negative_reviews_pending_response AS
SELECT 
    id,
    title,
    content,
    author,
    rating,
    sentiment_score,
    published_at,
    url,
    source_metadata->>'source' AS platform
FROM mentions
WHERE sentiment_category = 'negative'
  AND response_status = 'pending'
ORDER BY published_at DESC;

-- REMOVED: Multi-brand comparison views
-- REMOVED: brand_type filtering (all mentions are for single monitored brand)