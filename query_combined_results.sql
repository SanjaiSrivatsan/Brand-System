-- Combined API Results Analysis for Geetham Veg Restaurant
-- Database: brand_intelligence
-- Date: 2025-12-29

-- ============================================================
-- 1. VIEW ALL MENTIONS FROM ALL APIs (Combined)
-- ============================================================
SELECT 
    'Google Search' as api_name,
    id,
    title,
    url,
    scraped_date,
    sentiment_score
FROM mentions_google_search
UNION ALL
SELECT 
    'Serper API' as api_name,
    id,
    title,
    url,
    scraped_date,
    sentiment_score
FROM mentions_serper_api
UNION ALL
SELECT 
    'SearchAPI' as api_name,
    id,
    title,
    url,
    scraped_date,
    sentiment_score
FROM mentions_searchapi
UNION ALL
SELECT 
    'SerpApi' as api_name,
    id,
    title,
    url,
    scraped_date,
    sentiment_score
FROM mentions_serpapi
ORDER BY scraped_date DESC, api_name;

-- ============================================================
-- 2. SUMMARY: Total Mentions by Each API
-- ============================================================
SELECT 
    'Google Search' as api_name,
    COUNT(*) as total_mentions,
    COUNT(DISTINCT url) as unique_urls,
    AVG(sentiment_score) as avg_sentiment
FROM mentions_google_search
UNION ALL
SELECT 
    'Serper API',
    COUNT(*),
    COUNT(DISTINCT url),
    AVG(sentiment_score)
FROM mentions_serper_api
UNION ALL
SELECT 
    'SearchAPI',
    COUNT(*),
    COUNT(DISTINCT url),
    AVG(sentiment_score)
FROM mentions_searchapi
UNION ALL
SELECT 
    'SerpApi',
    COUNT(*),
    COUNT(DISTINCT url),
    AVG(sentiment_score)
FROM mentions_serpapi
ORDER BY total_mentions DESC;

-- ============================================================
-- 3. FIND DUPLICATE URLs (Mentioned by Multiple APIs)
-- ============================================================
WITH all_urls AS (
    SELECT url, 'Google Search' as api_name FROM mentions_google_search
    UNION ALL
    SELECT url, 'Serper API' FROM mentions_serper_api
    UNION ALL
    SELECT url, 'SearchAPI' FROM mentions_searchapi
    UNION ALL
    SELECT url, 'SerpApi' FROM mentions_serpapi
)
SELECT 
    url,
    COUNT(DISTINCT api_name) as found_in_apis,
    STRING_AGG(DISTINCT api_name, ', ' ORDER BY api_name) as api_list
FROM all_urls
WHERE url != ''
GROUP BY url
HAVING COUNT(DISTINCT api_name) > 1
ORDER BY found_in_apis DESC, url;

-- ============================================================
-- 4. UNIQUE MENTIONS (Found by Only ONE API)
-- ============================================================
WITH all_urls AS (
    SELECT url, 'Google Search' as api_name, title FROM mentions_google_search
    UNION ALL
    SELECT url, 'Serper API', title FROM mentions_serper_api
    UNION ALL
    SELECT url, 'SearchAPI', title FROM mentions_searchapi
    UNION ALL
    SELECT url, 'SerpApi', title FROM mentions_serpapi
),
url_counts AS (
    SELECT 
        url,
        COUNT(DISTINCT api_name) as api_count,
        MAX(api_name) as found_by_api,
        MAX(title) as title
    FROM all_urls
    WHERE url != ''
    GROUP BY url
)
SELECT 
    found_by_api as api_name,
    COUNT(*) as unique_mentions,
    STRING_AGG(LEFT(title, 60) || '...', E'\n' ORDER BY title) as sample_titles
FROM url_counts
WHERE api_count = 1
GROUP BY found_by_api
ORDER BY unique_mentions DESC;

-- ============================================================
-- 5. TOP 20 MOST COMMON URLs (Found by All or Most APIs)
-- ============================================================
WITH all_urls AS (
    SELECT url, 'Google Search' as api_name, title FROM mentions_google_search
    UNION ALL
    SELECT url, 'Serper API', title FROM mentions_serper_api
    UNION ALL
    SELECT url, 'SearchAPI', title FROM mentions_searchapi
    UNION ALL
    SELECT url, 'SerpApi', title FROM mentions_serpapi
)
SELECT 
    url,
    COUNT(DISTINCT api_name) as found_in_apis,
    STRING_AGG(DISTINCT api_name, ', ' ORDER BY api_name) as api_list,
    MAX(title) as title
FROM all_urls
WHERE url != ''
GROUP BY url
ORDER BY found_in_apis DESC, url
LIMIT 20;

-- ============================================================
-- 6. DETAILED VIEW: All Mentions with Title and Content
-- ============================================================
SELECT 
    'Google Search' as api_name,
    title,
    content,
    url,
    published_date,
    scraped_date
FROM mentions_google_search
UNION ALL
SELECT 
    'Serper API',
    title,
    content,
    url,
    published_date,
    scraped_date
FROM mentions_serper_api
UNION ALL
SELECT 
    'SearchAPI',
    title,
    content,
    url,
    published_date,
    scraped_date
FROM mentions_searchapi
UNION ALL
SELECT 
    'SerpApi',
    title,
    content,
    url,
    published_date,
    scraped_date
FROM mentions_serpapi
ORDER BY scraped_date DESC;

-- ============================================================
-- 7. FIND URLS FOUND BY ALL 4 APIs (Highest Quality)
-- ============================================================
WITH all_urls AS (
    SELECT url, 'Google Search' as api_name FROM mentions_google_search
    UNION ALL
    SELECT url, 'Serper API' FROM mentions_serper_api
    UNION ALL
    SELECT url, 'SearchAPI' FROM mentions_searchapi
    UNION ALL
    SELECT url, 'SerpApi' FROM mentions_serpapi
)
SELECT 
    url,
    COUNT(DISTINCT api_name) as found_in_apis
FROM all_urls
WHERE url != ''
GROUP BY url
HAVING COUNT(DISTINCT api_name) = 4
ORDER BY url;

-- ============================================================
-- 8. SOURCE ANALYSIS: Which Platforms Mention Geetham Most?
-- ============================================================
WITH all_urls AS (
    SELECT url FROM mentions_google_search
    UNION ALL
    SELECT url FROM mentions_serper_api
    UNION ALL
    SELECT url FROM mentions_searchapi
    UNION ALL
    SELECT url FROM mentions_serpapi
)
SELECT 
    CASE 
        WHEN url LIKE '%zomato%' THEN 'Zomato'
        WHEN url LIKE '%tripadvisor%' THEN 'TripAdvisor'
        WHEN url LIKE '%google.com/maps%' THEN 'Google Maps'
        WHEN url LIKE '%instagram%' THEN 'Instagram'
        WHEN url LIKE '%facebook%' THEN 'Facebook'
        WHEN url LIKE '%swiggy%' THEN 'Swiggy'
        WHEN url LIKE '%reddit%' THEN 'Reddit'
        WHEN url LIKE '%youtube%' THEN 'YouTube'
        WHEN url LIKE '%justdial%' THEN 'JustDial'
        WHEN url LIKE '%geethamveg.com%' THEN 'Official Website'
        ELSE 'Other'
    END as platform,
    COUNT(*) as mentions
FROM all_urls
WHERE url != ''
GROUP BY platform
ORDER BY mentions DESC;

-- ============================================================
-- 9. LATEST 50 MENTIONS ACROSS ALL APIs
-- ============================================================
SELECT 
    'Google Search' as api_name,
    title,
    url,
    scraped_date
FROM mentions_google_search
UNION ALL
SELECT 
    'Serper API',
    title,
    url,
    scraped_date
FROM mentions_serper_api
UNION ALL
SELECT 
    'SearchAPI',
    title,
    url,
    scraped_date
FROM mentions_searchapi
UNION ALL
SELECT 
    'SerpApi',
    title,
    url,
    scraped_date
FROM mentions_serpapi
ORDER BY scraped_date DESC
LIMIT 50;

-- ============================================================
-- 10. METADATA ANALYSIS: Extract Special Features from Each API
-- ============================================================

-- Google Search: Check for any special metadata
SELECT 
    'Google Search' as api_name,
    COUNT(*) as total,
    COUNT(DISTINCT metadata->>'query') as unique_queries,
    jsonb_pretty(metadata) as sample_metadata
FROM mentions_google_search
WHERE metadata IS NOT NULL
GROUP BY metadata
LIMIT 5;

-- Serper API: People Also Ask and Knowledge Graph
SELECT 
    'Serper API' as api_name,
    metadata->>'type' as mention_type,
    COUNT(*) as count
FROM mentions_serper_api
WHERE metadata->>'type' IS NOT NULL
GROUP BY metadata->>'type'
ORDER BY count DESC;

-- SearchAPI: Local Results
SELECT 
    'SearchAPI' as api_name,
    metadata->>'type' as mention_type,
    COUNT(*) as count
FROM mentions_searchapi
WHERE metadata->>'type' IS NOT NULL
GROUP BY metadata->>'type'
ORDER BY count DESC;

-- SerpApi: All Types (Organic, PAA, Local, Knowledge Graph)
SELECT 
    'SerpApi' as api_name,
    metadata->>'type' as mention_type,
    COUNT(*) as count
FROM mentions_serpapi
WHERE metadata->>'type' IS NOT NULL
GROUP BY metadata->>'type'
ORDER BY count DESC;

-- ============================================================
-- 11. EXPORT COMBINED RESULTS TO CSV (Run in pgAdmin and export)
-- ============================================================
COPY (
    SELECT 
        'Google Search' as api_name,
        title,
        content,
        url,
        published_date,
        scraped_date,
        sentiment_score
    FROM mentions_google_search
    UNION ALL
    SELECT 
        'Serper API',
        title,
        content,
        url,
        published_date,
        scraped_date,
        sentiment_score
    FROM mentions_serper_api
    UNION ALL
    SELECT 
        'SearchAPI',
        title,
        content,
        url,
        published_date,
        scraped_date,
        sentiment_score
    FROM mentions_searchapi
    UNION ALL
    SELECT 
        'SerpApi',
        title,
        content,
        url,
        published_date,
        scraped_date,
        sentiment_score
    FROM mentions_serpapi
    ORDER BY scraped_date DESC
) TO 'D:\BIS\reports\combined_api_results.csv' WITH CSV HEADER;

-- ============================================================
-- 12. DEDUPLICATION: Get Unique URLs Only (No Duplicates)
-- ============================================================
WITH all_mentions AS (
    SELECT 
        'Google Search' as api_name,
        title,
        content,
        url,
        scraped_date,
        ROW_NUMBER() OVER (PARTITION BY url ORDER BY scraped_date DESC) as rn
    FROM mentions_google_search
    UNION ALL
    SELECT 
        'Serper API',
        title,
        content,
        url,
        scraped_date,
        ROW_NUMBER() OVER (PARTITION BY url ORDER BY scraped_date DESC) as rn
    FROM mentions_serper_api
    UNION ALL
    SELECT 
        'SearchAPI',
        title,
        content,
        url,
        scraped_date,
        ROW_NUMBER() OVER (PARTITION BY url ORDER BY scraped_date DESC) as rn
    FROM mentions_searchapi
    UNION ALL
    SELECT 
        'SerpApi',
        title,
        content,
        url,
        scraped_date,
        ROW_NUMBER() OVER (PARTITION BY url ORDER BY scraped_date DESC) as rn
    FROM mentions_serpapi
)
SELECT 
    api_name,
    title,
    LEFT(content, 200) || '...' as content_preview,
    url,
    scraped_date
FROM all_mentions
WHERE rn = 1 AND url != ''
ORDER BY scraped_date DESC;
