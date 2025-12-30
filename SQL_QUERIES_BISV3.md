# SQL Queries for BISv3 Database Analysis

## Database: bisv3
## Brand: Geetham Veg Restaurant
## Test Run: test_20251230_141757

---

## Table of Contents
1. [Basic Statistics](#basic-statistics)
2. [Sentiment Analysis](#sentiment-analysis)
3. [Platform Distribution](#platform-distribution)
4. [URL Analysis](#url-analysis)
5. [Content Analysis](#content-analysis)
6. [Performance Metrics](#performance-metrics)
7. [Cross-API Comparison](#cross-api-comparison)
8. [Export Queries](#export-queries)

---

## Basic Statistics

### 1. Count mentions by API
```sql
-- Serper API mentions
SELECT 
    'Serper API' as api,
    COUNT(*) as total_mentions,
    COUNT(DISTINCT url) as unique_urls,
    MIN(scraped_at) as first_scraped,
    MAX(scraped_at) as last_scraped
FROM mentions_serper_api;

-- SearchAPI mentions (if any)
SELECT 
    'SearchAPI' as api,
    COUNT(*) as total_mentions,
    COUNT(DISTINCT url) as unique_urls,
    MIN(scraped_at) as first_scraped,
    MAX(scraped_at) as last_scraped
FROM mentions_searchapi;

-- SerpApi mentions (if any)
SELECT 
    'SerpApi' as api,
    COUNT(*) as total_mentions,
    COUNT(DISTINCT url) as unique_urls,
    MIN(scraped_at) as first_scraped,
    MAX(scraped_at) as last_scraped
FROM mentions_serpapi;

-- Google Custom Search mentions (if any)
SELECT 
    'Google Custom Search' as api,
    COUNT(*) as total_mentions,
    COUNT(DISTINCT url) as unique_urls,
    MIN(scraped_at) as first_scraped,
    MAX(scraped_at) as last_scraped
FROM mentions_google_search;
```

### 2. Combined statistics from all APIs
```sql
SELECT 
    'TOTAL' as summary,
    (SELECT COUNT(*) FROM mentions_serper_api) +
    (SELECT COUNT(*) FROM mentions_searchapi) +
    (SELECT COUNT(*) FROM mentions_serpapi) +
    (SELECT COUNT(*) FROM mentions_google_search) as total_mentions,
    (SELECT COUNT(DISTINCT url) FROM mentions_serper_api) +
    (SELECT COUNT(DISTINCT url) FROM mentions_searchapi) +
    (SELECT COUNT(DISTINCT url) FROM mentions_serpapi) +
    (SELECT COUNT(DISTINCT url) FROM mentions_google_search) as total_unique_urls;
```

---

## Sentiment Analysis

### 3. Sentiment distribution across all mentions
```sql
SELECT 
    sentiment_category,
    COUNT(*) as count,
    ROUND(AVG(sentiment_score), 3) as avg_score,
    ROUND(MIN(sentiment_score), 3) as min_score,
    ROUND(MAX(sentiment_score), 3) as max_score,
    ROUND(STDDEV(sentiment_score), 3) as stddev_score
FROM mentions_serper_api
WHERE sentiment_category IS NOT NULL
GROUP BY sentiment_category
ORDER BY count DESC;
```

### 4. Top positive mentions
```sql
SELECT 
    title,
    SUBSTRING(content, 1, 100) as content_preview,
    url,
    sentiment_score,
    sentiment_category
FROM mentions_serper_api
WHERE sentiment_category = 'positive'
ORDER BY sentiment_score DESC
LIMIT 10;
```

### 5. Negative mentions that need attention
```sql
SELECT 
    title,
    content,
    url,
    sentiment_score,
    sentiment_category,
    scraped_at
FROM mentions_serper_api
WHERE sentiment_category = 'negative'
ORDER BY sentiment_score ASC
LIMIT 20;
```

---

## Platform Distribution

### 6. Platform breakdown from URLs
```sql
SELECT 
    CASE 
        WHEN url LIKE '%tripadvisor%' THEN 'TripAdvisor'
        WHEN url LIKE '%justdial%' THEN 'JustDial'
        WHEN url LIKE '%instagram%' THEN 'Instagram'
        WHEN url LIKE '%zomato%' THEN 'Zomato'
        WHEN url LIKE '%swiggy%' THEN 'Swiggy'
        WHEN url LIKE '%youtube%' THEN 'YouTube'
        WHEN url LIKE '%google.com/maps%' THEN 'Google Maps'
        WHEN url LIKE '%facebook%' THEN 'Facebook'
        WHEN url LIKE '%reddit%' THEN 'Reddit'
        WHEN url LIKE '%twitter%' OR url LIKE '%x.com%' THEN 'Twitter/X'
        ELSE 'Other'
    END as platform,
    COUNT(*) as mentions,
    COUNT(DISTINCT url) as unique_urls,
    ROUND(AVG(sentiment_score), 2) as avg_sentiment
FROM mentions_serper_api
GROUP BY platform
ORDER BY mentions DESC;
```

### 7. Platform-wise sentiment analysis
```sql
SELECT 
    CASE 
        WHEN url LIKE '%tripadvisor%' THEN 'TripAdvisor'
        WHEN url LIKE '%justdial%' THEN 'JustDial'
        WHEN url LIKE '%instagram%' THEN 'Instagram'
        WHEN url LIKE '%zomato%' THEN 'Zomato'
        WHEN url LIKE '%swiggy%' THEN 'Swiggy'
        WHEN url LIKE '%youtube%' THEN 'YouTube'
        WHEN url LIKE '%google.com/maps%' THEN 'Google Maps'
        ELSE 'Other'
    END as platform,
    sentiment_category,
    COUNT(*) as count
FROM mentions_serper_api
WHERE sentiment_category IS NOT NULL
GROUP BY platform, sentiment_category
ORDER BY platform, count DESC;
```

---

## URL Analysis

### 8. Top 20 URLs by search position
```sql
SELECT 
    title,
    url,
    position,
    sentiment_category,
    sentiment_score,
    CASE 
        WHEN url LIKE '%tripadvisor%' THEN 'TripAdvisor'
        WHEN url LIKE '%justdial%' THEN 'JustDial'
        WHEN url LIKE '%instagram%' THEN 'Instagram'
        WHEN url LIKE '%zomato%' THEN 'Zomato'
        ELSE 'Other'
    END as platform
FROM mentions_serper_api
WHERE position IS NOT NULL
ORDER BY position ASC
LIMIT 20;
```

### 9. Duplicate URL detection across APIs
```sql
-- Find URLs that appear in multiple API results
SELECT 
    url,
    COUNT(*) as api_count,
    STRING_AGG(DISTINCT 
        CASE 
            WHEN EXISTS(SELECT 1 FROM mentions_serper_api m WHERE m.url = url) THEN 'Serper'
            WHEN EXISTS(SELECT 1 FROM mentions_searchapi m WHERE m.url = url) THEN 'SearchAPI'
            WHEN EXISTS(SELECT 1 FROM mentions_serpapi m WHERE m.url = url) THEN 'SerpApi'
            WHEN EXISTS(SELECT 1 FROM mentions_google_search m WHERE m.url = url) THEN 'Google'
        END, ', ') as apis
FROM (
    SELECT url FROM mentions_serper_api
    UNION ALL
    SELECT url FROM mentions_searchapi
    UNION ALL
    SELECT url FROM mentions_serpapi
    UNION ALL
    SELECT url FROM mentions_google_search
) all_urls
GROUP BY url
HAVING COUNT(*) > 1
ORDER BY api_count DESC, url;
```

### 10. High-quality URLs (found by multiple sources)
```sql
-- URLs that appear across multiple APIs (high confidence)
WITH url_counts AS (
    SELECT url, COUNT(*) as appearances
    FROM (
        SELECT url FROM mentions_serper_api
        UNION ALL
        SELECT url FROM mentions_searchapi
        UNION ALL
        SELECT url FROM mentions_serpapi
        UNION ALL
        SELECT url FROM mentions_google_search
    ) all_urls
    GROUP BY url
)
SELECT 
    m.title,
    m.url,
    uc.appearances as found_in_apis,
    m.sentiment_category,
    m.sentiment_score
FROM mentions_serper_api m
JOIN url_counts uc ON m.url = uc.url
WHERE uc.appearances >= 2
ORDER BY uc.appearances DESC, m.sentiment_score DESC;
```

---

## Content Analysis

### 11. Keyword frequency in titles
```sql
SELECT 
    matched_keywords,
    COUNT(*) as frequency
FROM mentions_serper_api
WHERE matched_keywords IS NOT NULL
GROUP BY matched_keywords
ORDER BY frequency DESC
LIMIT 20;
```

### 12. Content length analysis
```sql
SELECT 
    CASE 
        WHEN LENGTH(content) < 50 THEN 'Short (< 50 chars)'
        WHEN LENGTH(content) BETWEEN 50 AND 150 THEN 'Medium (50-150 chars)'
        WHEN LENGTH(content) > 150 THEN 'Long (> 150 chars)'
    END as content_length_category,
    COUNT(*) as count,
    ROUND(AVG(sentiment_score), 3) as avg_sentiment
FROM mentions_serper_api
WHERE content IS NOT NULL
GROUP BY content_length_category
ORDER BY count DESC;
```

### 13. Location mentions (if metadata available)
```sql
SELECT 
    matched_locations,
    COUNT(*) as frequency
FROM mentions_serper_api
WHERE matched_locations IS NOT NULL
GROUP BY matched_locations
ORDER BY frequency DESC
LIMIT 10;
```

### 14. Full-text search for specific keywords
```sql
-- Search for mentions containing "food quality"
SELECT 
    title,
    content,
    url,
    sentiment_category,
    sentiment_score
FROM mentions_serper_api
WHERE content ILIKE '%food quality%'
   OR title ILIKE '%food quality%'
ORDER BY sentiment_score DESC;

-- Search for service-related mentions
SELECT 
    title,
    content,
    url,
    sentiment_category
FROM mentions_serper_api
WHERE content ILIKE '%service%'
   OR title ILIKE '%service%'
ORDER BY sentiment_score DESC
LIMIT 20;
```

---

## Performance Metrics

### 15. API comparison metrics
```sql
-- Get metrics from api_metrics table
SELECT 
    api_name,
    total_mentions,
    unique_urls,
    response_time_ms,
    scraped_at
FROM api_metrics
WHERE test_run_id = 'test_20251230_141757'
ORDER BY total_mentions DESC;
```

### 16. Scraping timeline
```sql
SELECT 
    DATE_TRUNC('minute', scraped_at) as scrape_minute,
    COUNT(*) as mentions_scraped
FROM mentions_serper_api
GROUP BY DATE_TRUNC('minute', scraped_at)
ORDER BY scrape_minute;
```

---

## Cross-API Comparison

### 17. Unique URLs per API
```sql
SELECT 
    'Serper API' as api,
    COUNT(DISTINCT url) as unique_urls,
    (SELECT COUNT(DISTINCT url) FROM mentions_serper_api 
     WHERE url NOT IN (
         SELECT url FROM mentions_searchapi
         UNION SELECT url FROM mentions_serpapi
         UNION SELECT url FROM mentions_google_search
     )) as exclusive_urls
FROM mentions_serper_api
UNION ALL
SELECT 
    'SearchAPI' as api,
    COUNT(DISTINCT url),
    (SELECT COUNT(DISTINCT url) FROM mentions_searchapi 
     WHERE url NOT IN (
         SELECT url FROM mentions_serper_api
         UNION SELECT url FROM mentions_serpapi
         UNION SELECT url FROM mentions_google_search
     ))
FROM mentions_searchapi
UNION ALL
SELECT 
    'SerpApi' as api,
    COUNT(DISTINCT url),
    (SELECT COUNT(DISTINCT url) FROM mentions_serpapi 
     WHERE url NOT IN (
         SELECT url FROM mentions_serper_api
         UNION SELECT url FROM mentions_searchapi
         UNION SELECT url FROM mentions_google_search
     ))
FROM mentions_serpapi
UNION ALL
SELECT 
    'Google Custom Search' as api,
    COUNT(DISTINCT url),
    (SELECT COUNT(DISTINCT url) FROM mentions_google_search 
     WHERE url NOT IN (
         SELECT url FROM mentions_serper_api
         UNION SELECT url FROM mentions_searchapi
         UNION SELECT url FROM mentions_serpapi
     ))
FROM mentions_google_search;
```

### 18. API overlap matrix
```sql
-- URLs found by exactly 1, 2, 3, or 4 APIs
WITH url_api_count AS (
    SELECT 
        url,
        COUNT(*) as api_count
    FROM (
        SELECT url, 'Serper' as api FROM mentions_serper_api
        UNION ALL
        SELECT url, 'SearchAPI' FROM mentions_searchapi
        UNION ALL
        SELECT url, 'SerpApi' FROM mentions_serpapi
        UNION ALL
        SELECT url, 'Google' FROM mentions_google_search
    ) all_mentions
    GROUP BY url
)
SELECT 
    api_count as found_by_n_apis,
    COUNT(*) as url_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) as percentage
FROM url_api_count
GROUP BY api_count
ORDER BY api_count DESC;
```

---

## Export Queries

### 19. Export all mentions to CSV format
```sql
-- Serper API export
COPY (
    SELECT 
        title,
        content,
        url,
        sentiment_category,
        sentiment_score,
        position,
        scraped_at,
        CASE 
            WHEN url LIKE '%tripadvisor%' THEN 'TripAdvisor'
            WHEN url LIKE '%justdial%' THEN 'JustDial'
            WHEN url LIKE '%instagram%' THEN 'Instagram'
            WHEN url LIKE '%zomato%' THEN 'Zomato'
            ELSE 'Other'
        END as platform
    FROM mentions_serper_api
    ORDER BY position NULLS LAST, sentiment_score DESC
) TO 'D:\BIS\exports\serper_api_mentions.csv' WITH CSV HEADER;
```

### 20. Export high-priority mentions (positive sentiment, top positions)
```sql
COPY (
    SELECT 
        title,
        url,
        position,
        sentiment_category,
        sentiment_score,
        CASE 
            WHEN url LIKE '%tripadvisor%' THEN 'TripAdvisor'
            WHEN url LIKE '%justdial%' THEN 'JustDial'
            WHEN url LIKE '%instagram%' THEN 'Instagram'
            WHEN url LIKE '%zomato%' THEN 'Zomato'
            ELSE 'Other'
        END as platform
    FROM mentions_serper_api
    WHERE sentiment_category = 'positive' AND position <= 10
    ORDER BY position ASC, sentiment_score DESC
) TO 'D:\BIS\exports\high_priority_mentions.csv' WITH CSV HEADER;
```

### 21. Export platform summary
```sql
COPY (
    SELECT 
        CASE 
            WHEN url LIKE '%tripadvisor%' THEN 'TripAdvisor'
            WHEN url LIKE '%justdial%' THEN 'JustDial'
            WHEN url LIKE '%instagram%' THEN 'Instagram'
            WHEN url LIKE '%zomato%' THEN 'Zomato'
            WHEN url LIKE '%swiggy%' THEN 'Swiggy'
            WHEN url LIKE '%youtube%' THEN 'YouTube'
            WHEN url LIKE '%google.com/maps%' THEN 'Google Maps'
            ELSE 'Other'
        END as platform,
        COUNT(*) as mentions,
        COUNT(DISTINCT url) as unique_urls,
        ROUND(AVG(sentiment_score), 2) as avg_sentiment,
        SUM(CASE WHEN sentiment_category = 'positive' THEN 1 ELSE 0 END) as positive_count,
        SUM(CASE WHEN sentiment_category = 'negative' THEN 1 ELSE 0 END) as negative_count,
        SUM(CASE WHEN sentiment_category = 'neutral' THEN 1 ELSE 0 END) as neutral_count
    FROM mentions_serper_api
    GROUP BY platform
    ORDER BY mentions DESC
) TO 'D:\BIS\exports\platform_summary.csv' WITH CSV HEADER;
```

---

## Advanced Analysis

### 22. Time-based trend analysis (if multiple scraping sessions)
```sql
SELECT 
    DATE(scraped_at) as scrape_date,
    COUNT(*) as mentions,
    COUNT(DISTINCT url) as unique_urls,
    ROUND(AVG(sentiment_score), 3) as avg_sentiment
FROM mentions_serper_api
GROUP BY DATE(scraped_at)
ORDER BY scrape_date DESC;
```

### 23. Response status tracking
```sql
SELECT 
    response_status,
    COUNT(*) as count
FROM mentions_serper_api
WHERE response_status IS NOT NULL
GROUP BY response_status
ORDER BY count DESC;
```

### 24. Author analysis (if available)
```sql
SELECT 
    author,
    COUNT(*) as posts,
    ROUND(AVG(sentiment_score), 2) as avg_sentiment
FROM mentions_serper_api
WHERE author IS NOT NULL
GROUP BY author
ORDER BY posts DESC
LIMIT 20;
```

### 25. Rating distribution (if available)
```sql
SELECT 
    rating,
    COUNT(*) as count,
    ROUND(AVG(sentiment_score), 2) as avg_sentiment_score
FROM mentions_serper_api
WHERE rating IS NOT NULL
GROUP BY rating
ORDER BY rating DESC;
```

---

## Utility Queries

### 26. Database size and statistics
```sql
-- Table sizes
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE tablename LIKE 'mentions_%'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

### 27. Index usage statistics
```sql
SELECT 
    tablename,
    indexname,
    idx_scan as times_used,
    idx_tup_read as tuples_read,
    idx_tup_fetch as tuples_fetched
FROM pg_stat_user_indexes
WHERE tablename LIKE 'mentions_%'
ORDER BY idx_scan DESC;
```

### 28. Clean up test data (use with caution!)
```sql
-- Delete mentions from specific test run
DELETE FROM mentions_serper_api WHERE scraped_at < '2025-12-30';
DELETE FROM mentions_searchapi WHERE scraped_at < '2025-12-30';
DELETE FROM mentions_serpapi WHERE scraped_at < '2025-12-30';
DELETE FROM mentions_google_search WHERE scraped_at < '2025-12-30';

-- Vacuum to reclaim space
VACUUM ANALYZE mentions_serper_api;
VACUUM ANALYZE mentions_searchapi;
VACUUM ANALYZE mentions_serpapi;
VACUUM ANALYZE mentions_google_search;
```

---

## Quick Start Queries

### Run these first to get an overview:

```sql
-- 1. Overall summary
SELECT 
    (SELECT COUNT(*) FROM mentions_serper_api) as serper_mentions,
    (SELECT COUNT(*) FROM mentions_searchapi) as searchapi_mentions,
    (SELECT COUNT(*) FROM mentions_serpapi) as serpapi_mentions,
    (SELECT COUNT(*) FROM mentions_google_search) as google_mentions;

-- 2. Platform breakdown
SELECT 
    CASE 
        WHEN url LIKE '%tripadvisor%' THEN 'TripAdvisor'
        WHEN url LIKE '%justdial%' THEN 'JustDial'
        WHEN url LIKE '%instagram%' THEN 'Instagram'
        WHEN url LIKE '%zomato%' THEN 'Zomato'
        ELSE 'Other'
    END as platform,
    COUNT(*) as mentions
FROM mentions_serper_api
GROUP BY platform
ORDER BY mentions DESC;

-- 3. Sentiment overview
SELECT 
    sentiment_category,
    COUNT(*) as count,
    ROUND(AVG(sentiment_score), 2) as avg_score
FROM mentions_serper_api
WHERE sentiment_category IS NOT NULL
GROUP BY sentiment_category;
```

---

**Created**: December 30, 2025  
**Database**: bisv3  
**PostgreSQL Version**: 18  
**Total Queries**: 28  
**Purpose**: Comprehensive analysis of API comparison data for Geetham Veg Restaurant
