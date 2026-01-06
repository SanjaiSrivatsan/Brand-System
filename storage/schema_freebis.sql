-- ============================================================
-- FREEBIS Database Schema
-- FREE Brand Intelligence System - Web Scraping Sources Only
-- ============================================================

-- Brand information table
CREATE TABLE IF NOT EXISTS brand (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    aliases JSONB,
    keywords JSONB,
    location VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Data sources table (Free scraping sources)
CREATE TABLE IF NOT EXISTS data_sources (
    id SERIAL PRIMARY KEY,
    source_name VARCHAR(100) NOT NULL UNIQUE,
    source_type VARCHAR(50) NOT NULL,
    enabled BOOLEAN DEFAULT TRUE,
    config JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Mentions table (scraped data from free sources)
CREATE TABLE IF NOT EXISTS mentions (
    id SERIAL PRIMARY KEY,
    brand_id INTEGER REFERENCES brand(id),
    source_id INTEGER REFERENCES data_sources(id),
    
    -- Content fields
    title TEXT,
    content TEXT,
    url TEXT,
    author VARCHAR(255),
    
    -- Temporal fields
    mention_date DATE,
    published_at TIMESTAMP,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Sentiment analysis fields
    sentiment_score FLOAT,
    sentiment_category VARCHAR(20),
    
    -- Multilingual support
    original_language VARCHAR(10),
    translated_content TEXT,
    
    -- Product/service tracking
    matched_products JSONB,
    matched_locations JSONB,
    rating FLOAT,
    
    -- Metadata
    source_metadata JSONB,
    
    -- Date extraction metadata
    extracted_date TIMESTAMP WITH TIME ZONE,  -- Extracted publication/mention date
    date_source VARCHAR(20),  -- api|meta|html|fallback|not_found
    date_confidence VARCHAR(10),  -- high|medium|low|none
    date_type VARCHAR(20),  -- published|modified|last_seen
    date_extraction_method VARCHAR(100),  -- Specific method used
    date_raw_value TEXT,  -- Original raw date value
    
    -- Indexing
    UNIQUE(url, source_id)
);

-- Analysis runs tracking
CREATE TABLE IF NOT EXISTS analysis_runs (
    id SERIAL PRIMARY KEY,
    run_date DATE NOT NULL,
    total_mentions_collected INTEGER DEFAULT 0,
    sources_scraped JSONB,
    execution_time_seconds FLOAT,
    status VARCHAR(50),
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_mentions_brand_id ON mentions(brand_id);
CREATE INDEX IF NOT EXISTS idx_mentions_source_id ON mentions(source_id);
CREATE INDEX IF NOT EXISTS idx_mentions_date ON mentions(mention_date);
CREATE INDEX IF NOT EXISTS idx_mentions_scraped_at ON mentions(scraped_at);
CREATE INDEX IF NOT EXISTS idx_mentions_sentiment ON mentions(sentiment_category);

-- View for daily summary
CREATE OR REPLACE VIEW daily_mention_summary AS
SELECT 
    mention_date,
    COUNT(*) as total_mentions,
    AVG(sentiment_score) as avg_sentiment,
    COUNT(CASE WHEN sentiment_category = 'positive' THEN 1 END) as positive_count,
    COUNT(CASE WHEN sentiment_category = 'neutral' THEN 1 END) as neutral_count,
    COUNT(CASE WHEN sentiment_category = 'negative' THEN 1 END) as negative_count,
    COUNT(DISTINCT source_id) as sources_used
FROM mentions
WHERE mention_date IS NOT NULL
GROUP BY mention_date
ORDER BY mention_date DESC;
