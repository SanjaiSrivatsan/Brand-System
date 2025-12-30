-- ========================================
-- DATABASE QUERIES FOR BIS SYSTEM
-- Run these in psql or pgAdmin
-- ========================================

-- HOW TO RUN:
-- Option 1 (PowerShell):
-- $env:PGPASSWORD="your_password"; psql -U postgres -d brand_intelligence -f database_queries.sql

-- Option 2 (pgAdmin):
-- Copy-paste individual queries into Query Tool

-- ========================================
-- 1. TOTAL MENTIONS ACROSS ALL APIS
-- ========================================

SELECT 'Total Mentions Across All APIs' as query_name;
SELECT 
    'Google Search' as api, 
    COUNT(*) as mentions, 
    COUNT(DISTINCT url) as unique_urls 
FROM mentions_google_search
UNION ALL
SELECT 'Serper API', COUNT(*), COUNT(DISTINCT url) FROM mentions_serper_api
UNION ALL
SELECT 'SearchAPI', COUNT(*), COUNT(DISTINCT url) FROM mentions_searchapi
UNION ALL
SELECT 'SerpApi', COUNT(*), COUNT(DISTINCT url) FROM mentions_serpapi
ORDER BY mentions DESC;

-- ========================================
-- 2. COMBINED TOTAL
-- ========================================

SELECT 'Combined Totals' as query_name;
WITH all_apis AS (
    SELECT COUNT(*) as total_mentions, COUNT(DISTINCT url) as unique_urls
    FROM (
        SELECT url FROM mentions_google_search
        UNION ALL
        SELECT url FROM mentions_serper_api
        UNION ALL
        SELECT url FROM mentions_searchapi
        UNION ALL
        SELECT url FROM mentions_serpapi
    ) combined
)
SELECT 
    total_mentions,
    unique_urls,
    total_mentions - unique_urls as duplicates
FROM all_apis;

-- ========================================
-- 3. HIGH-QUALITY URLS (Found by All 4 APIs)
-- ========================================

SELECT 'URLs Found by All 4 APIs (Highest Quality)' as query_name;
SELECT 
    url,
    COUNT(DISTINCT api_name) as api_count,
    STRING_AGG(DISTINCT title, ' | ') as sample_titles
FROM (
    SELECT 'Google' as api_name, url, title FROM mentions_google_search
    UNION ALL
    SELECT 'Serper' as api_name, url, title FROM mentions_serper_api
    UNION ALL
    SELECT 'SearchAPI' as api_name, url, title FROM mentions_searchapi
    UNION ALL
    SELECT 'SerpApi' as api_name, url, title FROM mentions_serpapi
) combined
GROUP BY url
HAVING COUNT(DISTINCT api_name) = 4
ORDER BY api_count DESC;

-- ========================================
-- 4. PLATFORM DISTRIBUTION
-- ========================================

SELECT 'Platform Distribution' as query_name;
SELECT 
    CASE 
        WHEN url LIKE '%zomato%' THEN 'Zomato'
        WHEN url LIKE '%justdial%' THEN 'JustDial'
        WHEN url LIKE '%instagram%' THEN 'Instagram'
        WHEN url LIKE '%facebook%' THEN 'Facebook'
        WHEN url LIKE '%swiggy%' THEN 'Swiggy'
        WHEN url LIKE '%geethamveg.com%' THEN 'Official Website'
        WHEN url LIKE '%tripadvisor%' THEN 'TripAdvisor'
        WHEN url LIKE '%reddit%' THEN 'Reddit'
        WHEN url LIKE '%youtube%' THEN 'YouTube'
        WHEN url LIKE '%linkedin%' THEN 'LinkedIn'
        ELSE 'Other'
    END as platform,
    COUNT(*) as mentions,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM (
        SELECT url FROM mentions_google_search
        UNION ALL
        SELECT url FROM mentions_serper_api
        UNION ALL
        SELECT url FROM mentions_searchapi
        UNION ALL
        SELECT url FROM mentions_serpapi
    ) total), 2) as percentage
FROM (
    SELECT url FROM mentions_google_search
    UNION ALL
    SELECT url FROM mentions_serper_api
    UNION ALL
    SELECT url FROM mentions_searchapi
    UNION ALL
    SELECT url FROM mentions_serpapi
) all_urls
GROUP BY platform
ORDER BY mentions DESC;

-- ========================================
-- 5. LATEST MENTIONS (Last 20)
-- ========================================

SELECT 'Latest 20 Mentions' as query_name;
SELECT 
    api_name,
    LEFT(title, 80) as title,
    url,
    scraped_at
FROM (
    SELECT 'Google' as api_name, title, url, scraped_at FROM mentions_google_search
    UNION ALL
    SELECT 'Serper' as api_name, title, url, scraped_at FROM mentions_serper_api
    UNION ALL
    SELECT 'SearchAPI' as api_name, title, url, scraped_at FROM mentions_searchapi
    UNION ALL
    SELECT 'SerpApi' as api_name, title, url, scraped_at FROM mentions_serpapi
) combined
ORDER BY scraped_at DESC
LIMIT 20;

-- ========================================
-- 6. UNIQUE URLS BY API
-- ========================================

SELECT 'Unique URLs Found Only by Each API' as query_name;
WITH url_counts AS (
    SELECT 
        url,
        COUNT(DISTINCT api_name) as api_count,
        STRING_AGG(DISTINCT api_name, ', ') as found_in_apis
    FROM (
        SELECT 'Google' as api_name, url FROM mentions_google_search
        UNION ALL
        SELECT 'Serper' as api_name, url FROM mentions_serper_api
        UNION ALL
        SELECT 'SearchAPI' as api_name, url FROM mentions_searchapi
        UNION ALL
        SELECT 'SerpApi' as api_name, url FROM mentions_serpapi
    ) combined
    GROUP BY url
)
SELECT 
    found_in_apis as unique_to_api,
    COUNT(*) as unique_url_count
FROM url_counts
WHERE api_count = 1
GROUP BY found_in_apis
ORDER BY unique_url_count DESC;

-- ========================================
-- 7. OVERLAP ANALYSIS (URLs Found by Multiple APIs)
-- ========================================

SELECT 'URL Overlap Analysis' as query_name;
WITH url_api_count AS (
    SELECT 
        url,
        COUNT(DISTINCT api_name) as api_count
    FROM (
        SELECT 'Google' as api_name, url FROM mentions_google_search
        UNION ALL
        SELECT 'Serper' as api_name, url FROM mentions_serper_api
        UNION ALL
        SELECT 'SearchAPI' as api_name, url FROM mentions_searchapi
        UNION ALL
        SELECT 'SerpApi' as api_name, url FROM mentions_serpapi
    ) combined
    GROUP BY url
)
SELECT 
    CASE 
        WHEN api_count = 1 THEN '1 API (Unique)'
        WHEN api_count = 2 THEN '2 APIs'
        WHEN api_count = 3 THEN '3 APIs'
        WHEN api_count = 4 THEN '4 APIs (All)'
    END as found_by,
    COUNT(*) as url_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) as percentage
FROM url_api_count
GROUP BY api_count
ORDER BY api_count DESC;

-- ========================================
-- 8. ZOMATO SPECIFIC MENTIONS
-- ========================================

SELECT 'Zomato Mentions (All URLs)' as query_name;
SELECT 
    api_name,
    title,
    url
FROM (
    SELECT 'Google' as api_name, title, url FROM mentions_google_search WHERE url LIKE '%zomato%'
    UNION ALL
    SELECT 'Serper' as api_name, title, url FROM mentions_serper_api WHERE url LIKE '%zomato%'
    UNION ALL
    SELECT 'SearchAPI' as api_name, title, url FROM mentions_searchapi WHERE url LIKE '%zomato%'
    UNION ALL
    SELECT 'SerpApi' as api_name, title, url FROM mentions_serpapi WHERE url LIKE '%zomato%'
) zomato_urls
ORDER BY api_name;

-- ========================================
-- 9. SOCIAL MEDIA PRESENCE
-- ========================================

SELECT 'Social Media Presence' as query_name;
SELECT 
    CASE 
        WHEN url LIKE '%instagram%' THEN 'Instagram'
        WHEN url LIKE '%facebook%' THEN 'Facebook'
        WHEN url LIKE '%youtube%' THEN 'YouTube'
        WHEN url LIKE '%linkedin%' THEN 'LinkedIn'
        WHEN url LIKE '%twitter%' THEN 'Twitter'
        WHEN url LIKE '%reddit%' THEN 'Reddit'
    END as social_platform,
    COUNT(DISTINCT url) as unique_posts,
    COUNT(*) as total_mentions
FROM (
    SELECT url FROM mentions_google_search
    UNION ALL
    SELECT url FROM mentions_serper_api
    UNION ALL
    SELECT url FROM mentions_searchapi
    UNION ALL
    SELECT url FROM mentions_serpapi
) all_urls
WHERE url LIKE '%instagram%' 
   OR url LIKE '%facebook%' 
   OR url LIKE '%youtube%'
   OR url LIKE '%linkedin%'
   OR url LIKE '%twitter%'
   OR url LIKE '%reddit%'
GROUP BY social_platform
ORDER BY total_mentions DESC;

-- ========================================
-- 10. FOOD DELIVERY PLATFORMS
-- ========================================

SELECT 'Food Delivery Platforms' as query_name;
SELECT 
    CASE 
        WHEN url LIKE '%swiggy%' THEN 'Swiggy'
        WHEN url LIKE '%zomato%' THEN 'Zomato'
        WHEN url LIKE '%ubereats%' THEN 'Uber Eats'
        WHEN url LIKE '%dunzo%' THEN 'Dunzo'
    END as delivery_platform,
    COUNT(DISTINCT url) as unique_listings,
    COUNT(*) as total_mentions
FROM (
    SELECT url FROM mentions_google_search
    UNION ALL
    SELECT url FROM mentions_serper_api
    UNION ALL
    SELECT url FROM mentions_searchapi
    UNION ALL
    SELECT url FROM mentions_serpapi
) all_urls
WHERE url LIKE '%swiggy%' 
   OR url LIKE '%zomato%'
   OR url LIKE '%ubereats%'
   OR url LIKE '%dunzo%'
GROUP BY delivery_platform
ORDER BY total_mentions DESC;

-- ========================================
-- 11. EXPORT TO CSV (For Excel Analysis)
-- ========================================

-- Run this in psql to export:
-- \copy (SELECT * FROM mentions_google_search) TO 'D:/BIS/exports/google_search.csv' CSV HEADER;
-- \copy (SELECT * FROM mentions_serper_api) TO 'D:/BIS/exports/serper_api.csv' CSV HEADER;
-- \copy (SELECT * FROM mentions_searchapi) TO 'D:/BIS/exports/searchapi.csv' CSV HEADER;
-- \copy (SELECT * FROM mentions_serpapi) TO 'D:/BIS/exports/serpapi.csv' CSV HEADER;

-- ========================================
-- 12. QUICK STATS SUMMARY
-- ========================================

SELECT 'Quick Stats Summary' as query_name;
SELECT 
    (SELECT COUNT(*) FROM mentions_google_search) as google_mentions,
    (SELECT COUNT(*) FROM mentions_serper_api) as serper_mentions,
    (SELECT COUNT(*) FROM mentions_searchapi) as searchapi_mentions,
    (SELECT COUNT(*) FROM mentions_serpapi) as serpapi_mentions,
    (SELECT COUNT(*) FROM (
        SELECT url FROM mentions_google_search
        UNION ALL
        SELECT url FROM mentions_serper_api
        UNION ALL
        SELECT url FROM mentions_searchapi
        UNION ALL
        SELECT url FROM mentions_serpapi
    ) total) as total_mentions,
    (SELECT COUNT(DISTINCT url) FROM (
        SELECT url FROM mentions_google_search
        UNION
        SELECT url FROM mentions_serper_api
        UNION
        SELECT url FROM mentions_searchapi
        UNION
        SELECT url FROM mentions_serpapi
    ) unique_urls) as unique_urls;
