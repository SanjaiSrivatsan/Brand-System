-- Extended Database Schema for API Comparison
-- Adds separate tables for each search API to enable comparison

-- Table: mentions_google_search
-- Stores mentions from Google Custom Search API
CREATE TABLE IF NOT EXISTS mentions_google_search (
    id SERIAL PRIMARY KEY,
    source_id INTEGER REFERENCES data_sources(id),
    title TEXT,
    content TEXT,
    url TEXT,
    author VARCHAR(255),
    published_at TIMESTAMP,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sentiment_score FLOAT,
    sentiment_category VARCHAR(20),
    original_language VARCHAR(10),
    translated_content TEXT,
    matched_products JSONB,
    matched_locations JSONB,
    rating FLOAT,
    source_metadata JSONB,
    matched_keywords JSONB,
    response_status VARCHAR(20) DEFAULT 'pending',
    response_text TEXT,
    responded_at TIMESTAMP,
    CONSTRAINT unique_url_source_google UNIQUE(url, source_id)
);

-- Table: mentions_serper_api
-- Stores mentions from Serper.dev API
CREATE TABLE IF NOT EXISTS mentions_serper_api (
    id SERIAL PRIMARY KEY,
    source_id INTEGER REFERENCES data_sources(id),
    title TEXT,
    content TEXT,
    url TEXT,
    author VARCHAR(255),
    published_at TIMESTAMP,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sentiment_score FLOAT,
    sentiment_category VARCHAR(20),
    original_language VARCHAR(10),
    translated_content TEXT,
    matched_products JSONB,
    matched_locations JSONB,
    rating FLOAT,
    source_metadata JSONB,
    matched_keywords JSONB,
    response_status VARCHAR(20) DEFAULT 'pending',
    response_text TEXT,
    responded_at TIMESTAMP,
    CONSTRAINT unique_url_source_serper UNIQUE(url, source_id)
);

-- Table: mentions_searchapi
-- Stores mentions from SearchAPI.io
CREATE TABLE IF NOT EXISTS mentions_searchapi (
    id SERIAL PRIMARY KEY,
    source_id INTEGER REFERENCES data_sources(id),
    title TEXT,
    content TEXT,
    url TEXT,
    author VARCHAR(255),
    published_at TIMESTAMP,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sentiment_score FLOAT,
    sentiment_category VARCHAR(20),
    original_language VARCHAR(10),
    translated_content TEXT,
    matched_products JSONB,
    matched_locations JSONB,
    rating FLOAT,
    source_metadata JSONB,
    matched_keywords JSONB,
    response_status VARCHAR(20) DEFAULT 'pending',
    response_text TEXT,
    responded_at TIMESTAMP,
    CONSTRAINT unique_url_source_searchapi UNIQUE(url, source_id)
);

-- Table: mentions_serpapi
-- Stores mentions from SerpApi
CREATE TABLE IF NOT EXISTS mentions_serpapi (
    id SERIAL PRIMARY KEY,
    source_id INTEGER REFERENCES data_sources(id),
    title TEXT,
    content TEXT,
    url TEXT,
    author VARCHAR(255),
    published_at TIMESTAMP,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sentiment_score FLOAT,
    sentiment_category VARCHAR(20),
    original_language VARCHAR(10),
    translated_content TEXT,
    matched_products JSONB,
    matched_locations JSONB,
    rating FLOAT,
    source_metadata JSONB,
    matched_keywords JSONB,
    response_status VARCHAR(20) DEFAULT 'pending',
    response_text TEXT,
    responded_at TIMESTAMP,
    CONSTRAINT unique_url_source_serpapi UNIQUE(url, source_id)
);

-- Indexes for Google Custom Search
CREATE INDEX IF NOT EXISTS idx_mentions_google_source ON mentions_google_search(source_id);
CREATE INDEX IF NOT EXISTS idx_mentions_google_scraped_at ON mentions_google_search(scraped_at);
CREATE INDEX IF NOT EXISTS idx_mentions_google_published_at ON mentions_google_search(published_at);
CREATE INDEX IF NOT EXISTS idx_mentions_google_url ON mentions_google_search(url);
CREATE INDEX IF NOT EXISTS idx_mentions_google_sentiment ON mentions_google_search(sentiment_category);

-- Indexes for Serper API
CREATE INDEX IF NOT EXISTS idx_mentions_serper_source ON mentions_serper_api(source_id);
CREATE INDEX IF NOT EXISTS idx_mentions_serper_scraped_at ON mentions_serper_api(scraped_at);
CREATE INDEX IF NOT EXISTS idx_mentions_serper_published_at ON mentions_serper_api(published_at);
CREATE INDEX IF NOT EXISTS idx_mentions_serper_url ON mentions_serper_api(url);
CREATE INDEX IF NOT EXISTS idx_mentions_serper_sentiment ON mentions_serper_api(sentiment_category);

-- Indexes for SearchAPI
CREATE INDEX IF NOT EXISTS idx_mentions_searchapi_source ON mentions_searchapi(source_id);
CREATE INDEX IF NOT EXISTS idx_mentions_searchapi_scraped_at ON mentions_searchapi(scraped_at);
CREATE INDEX IF NOT EXISTS idx_mentions_searchapi_published_at ON mentions_searchapi(published_at);
CREATE INDEX IF NOT EXISTS idx_mentions_searchapi_url ON mentions_searchapi(url);
CREATE INDEX IF NOT EXISTS idx_mentions_searchapi_sentiment ON mentions_searchapi(sentiment_category);

-- Indexes for SerpApi
CREATE INDEX IF NOT EXISTS idx_mentions_serpapi_source ON mentions_serpapi(source_id);
CREATE INDEX IF NOT EXISTS idx_mentions_serpapi_scraped_at ON mentions_serpapi(scraped_at);
CREATE INDEX IF NOT EXISTS idx_mentions_serpapi_published_at ON mentions_serpapi(published_at);
CREATE INDEX IF NOT EXISTS idx_mentions_serpapi_url ON mentions_serpapi(url);
CREATE INDEX IF NOT EXISTS idx_mentions_serpapi_sentiment ON mentions_serpapi(sentiment_category);
CREATE INDEX IF NOT EXISTS idx_mentions_searchapi_sentiment ON mentions_searchapi(sentiment_category);

-- Full-text search indexes
CREATE INDEX IF NOT EXISTS idx_mentions_google_content_fts ON mentions_google_search USING gin(to_tsvector('english', content));
CREATE INDEX IF NOT EXISTS idx_mentions_serper_content_fts ON mentions_serper_api USING gin(to_tsvector('english', content));
CREATE INDEX IF NOT EXISTS idx_mentions_searchapi_content_fts ON mentions_searchapi USING gin(to_tsvector('english', content));

-- View: api_comparison_summary
-- Compare performance across all three APIs
CREATE OR REPLACE VIEW api_comparison_summary AS
SELECT 
    'Google Custom Search' AS api_name,
    COUNT(*) AS total_mentions,
    AVG(sentiment_score) AS avg_sentiment,
    COUNT(DISTINCT url) AS unique_urls,
    MAX(scraped_at) AS last_scrape,
    MIN(scraped_at) AS first_scrape
FROM mentions_google_search
UNION ALL
SELECT 
    'Serper API' AS api_name,
    COUNT(*) AS total_mentions,
    AVG(sentiment_score) AS avg_sentiment,
    COUNT(DISTINCT url) AS unique_urls,
    MAX(scraped_at) AS last_scrape,
    MIN(scraped_at) AS first_scrape
FROM mentions_serper_api
UNION ALL
SELECT 
    'SearchAPI' AS api_name,
    COUNT(*) AS total_mentions,
    AVG(sentiment_score) AS avg_sentiment,
    COUNT(DISTINCT url) AS unique_urls,
    MAX(scraped_at) AS last_scrape,
    MIN(scraped_at) AS first_scrape
FROM mentions_searchapi;

-- View: api_url_overlap
-- Find URLs captured by multiple APIs
CREATE OR REPLACE VIEW api_url_overlap AS
WITH all_urls AS (
    SELECT url, 'Google' AS source FROM mentions_google_search WHERE url IS NOT NULL
    UNION ALL
    SELECT url, 'Serper' AS source FROM mentions_serper_api WHERE url IS NOT NULL
    UNION ALL
    SELECT url, 'SearchAPI' AS source FROM mentions_searchapi WHERE url IS NOT NULL
)
SELECT 
    url,
    COUNT(DISTINCT source) AS api_count,
    array_agg(DISTINCT source) AS found_in_apis
FROM all_urls
GROUP BY url
HAVING COUNT(DISTINCT source) > 1
ORDER BY api_count DESC;

-- View: api_unique_mentions
-- Find mentions unique to each API
CREATE OR REPLACE VIEW api_unique_mentions AS
WITH all_urls AS (
    SELECT url FROM mentions_google_search WHERE url IS NOT NULL
    UNION
    SELECT url FROM mentions_serper_api WHERE url IS NOT NULL
    UNION
    SELECT url FROM mentions_searchapi WHERE url IS NOT NULL
)
SELECT 
    'Google Custom Search' AS api_name,
    COUNT(*) AS unique_mentions
FROM mentions_google_search g
WHERE g.url NOT IN (SELECT url FROM mentions_serper_api WHERE url IS NOT NULL)
  AND g.url NOT IN (SELECT url FROM mentions_searchapi WHERE url IS NOT NULL)
UNION ALL
SELECT 
    'Serper API' AS api_name,
    COUNT(*) AS unique_mentions
FROM mentions_serper_api s
WHERE s.url NOT IN (SELECT url FROM mentions_google_search WHERE url IS NOT NULL)
  AND s.url NOT IN (SELECT url FROM mentions_searchapi WHERE url IS NOT NULL)
UNION ALL
SELECT 
    'SearchAPI' AS api_name,
    COUNT(*) AS unique_mentions
FROM mentions_searchapi sa
WHERE sa.url NOT IN (SELECT url FROM mentions_google_search WHERE url IS NOT NULL)
  AND sa.url NOT IN (SELECT url FROM mentions_serper_api WHERE url IS NOT NULL);

-- Table: api_comparison_metrics
-- Store comparison metrics for analysis
CREATE TABLE IF NOT EXISTS api_comparison_metrics (
    id SERIAL PRIMARY KEY,
    test_run_id VARCHAR(50) NOT NULL,
    api_name VARCHAR(50) NOT NULL,
    run_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    queries_executed INTEGER,
    total_results INTEGER,
    unique_urls INTEGER,
    avg_response_time_ms INTEGER,
    success_rate FLOAT,
    cost_estimate FLOAT,
    error_count INTEGER,
    notes TEXT
);

CREATE INDEX IF NOT EXISTS idx_api_metrics_run_id ON api_comparison_metrics(test_run_id);
CREATE INDEX IF NOT EXISTS idx_api_metrics_timestamp ON api_comparison_metrics(run_timestamp);
