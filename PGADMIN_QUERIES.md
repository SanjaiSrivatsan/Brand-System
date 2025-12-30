# PostgreSQL Queries for pgAdmin 4 - Brand Intelligence System

**Database:** `brand_intelligence`  
**Last Updated:** December 30, 2025

Copy and paste these queries into pgAdmin's Query Tool to analyze your data.

---

## 🎯 Quick Stats & Summary Queries

### Query 1: API Performance Overview

```sql
-- Shows total mentions, unique URLs, and last scrape time for each API
SELECT
    'Google Custom Search' AS api_name,
    COUNT(*) AS total_mentions,
    COUNT(DISTINCT url) AS unique_urls,
    MIN(scraped_at) AS first_scrape,
    MAX(scraped_at) AS last_scrape,
    ROUND(AVG(sentiment_score)::numeric, 2) AS avg_sentiment
FROM mentions_google_search

UNION ALL

SELECT
    'Serper API' AS api_name,
    COUNT(*) AS total_mentions,
    COUNT(DISTINCT url) AS unique_urls,
    MIN(scraped_at) AS first_scrape,
    MAX(scraped_at) AS last_scrape,
    ROUND(AVG(sentiment_score)::numeric, 2) AS avg_sentiment
FROM mentions_serper_api

UNION ALL

SELECT
    'SearchAPI' AS api_name,
    COUNT(*) AS total_mentions,
    COUNT(DISTINCT url) AS unique_urls,
    MIN(scraped_at) AS first_scrape,
    MAX(scraped_at) AS last_scrape,
    ROUND(AVG(sentiment_score)::numeric, 2) AS avg_sentiment
FROM mentions_searchapi

UNION ALL

SELECT
    'SerpApi' AS api_name,
    COUNT(*) AS total_mentions,
    COUNT(DISTINCT url) AS unique_urls,
    MIN(scraped_at) AS first_scrape,
    MAX(scraped_at) AS last_scrape,
    ROUND(AVG(sentiment_score)::numeric, 2) AS avg_sentiment
FROM mentions_serpapi

ORDER BY total_mentions DESC;
```

### Query 2: Grand Total Summary

```sql
-- Combined statistics across all APIs
WITH combined AS (
    SELECT url, title, content, scraped_at FROM mentions_google_search
    UNION ALL
    SELECT url, title, content, scraped_at FROM mentions_serper_api
    UNION ALL
    SELECT url, title, content, scraped_at FROM mentions_searchapi
    UNION ALL
    SELECT url, title, content, scraped_at FROM mentions_serpapi
),
unique_urls AS (
    SELECT DISTINCT url FROM combined
)
SELECT
    (SELECT COUNT(*) FROM combined) AS total_mentions_all_apis,
    (SELECT COUNT(*) FROM unique_urls) AS unique_urls_across_all,
    (SELECT COUNT(*) FROM combined) - (SELECT COUNT(*) FROM unique_urls) AS duplicate_mentions,
    ROUND((SELECT COUNT(*) FROM combined) * 100.0 / (SELECT COUNT(*) FROM unique_urls), 2) AS duplication_rate_percent;
```

---

## 🔍 URL Analysis Queries

### Query 3: High-Quality URLs (Found by All 4 APIs)

```sql
-- URLs discovered by all 4 APIs = highest confidence/relevance
WITH all_urls AS (
    SELECT 'Google' AS api, url, title FROM mentions_google_search WHERE url IS NOT NULL
    UNION ALL
    SELECT 'Serper' AS api, url, title FROM mentions_serper_api WHERE url IS NOT NULL
    UNION ALL
    SELECT 'SearchAPI' AS api, url, title FROM mentions_searchapi WHERE url IS NOT NULL
    UNION ALL
    SELECT 'SerpApi' AS api, url, title FROM mentions_serpapi WHERE url IS NOT NULL
)
SELECT
    url,
    COUNT(DISTINCT api) AS found_by_api_count,
    STRING_AGG(DISTINCT api, ', ' ORDER BY api) AS apis,
    MAX(title) AS sample_title
FROM all_urls
GROUP BY url
HAVING COUNT(DISTINCT api) = 4
ORDER BY url;
```

### Query 4: URL Overlap Distribution

```sql
-- Shows how many URLs are found by 1, 2, 3, or 4 APIs
WITH url_counts AS (
    SELECT
        url,
        COUNT(DISTINCT api) AS api_count
    FROM (
        SELECT 'Google' AS api, url FROM mentions_google_search WHERE url IS NOT NULL
        UNION ALL
        SELECT 'Serper' AS api, url FROM mentions_serper_api WHERE url IS NOT NULL
        UNION ALL
        SELECT 'SearchAPI' AS api, url FROM mentions_searchapi WHERE url IS NOT NULL
        UNION ALL
        SELECT 'SerpApi' AS api, url FROM mentions_serpapi WHERE url IS NOT NULL
    ) combined
    GROUP BY url
)
SELECT
    CASE
        WHEN api_count = 1 THEN '1 API Only (Unique)'
        WHEN api_count = 2 THEN '2 APIs'
        WHEN api_count = 3 THEN '3 APIs'
        WHEN api_count = 4 THEN '4 APIs (All - Highest Quality)'
    END AS found_by,
    COUNT(*) AS url_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM url_counts
GROUP BY api_count
ORDER BY api_count DESC;
```

### Query 5: Unique URLs Per API

```sql
-- URLs found ONLY by each specific API (not by others)
SELECT
    'Google Custom Search' AS api,
    COUNT(*) AS unique_urls
FROM mentions_google_search g
WHERE g.url NOT IN (SELECT url FROM mentions_serper_api WHERE url IS NOT NULL)
  AND g.url NOT IN (SELECT url FROM mentions_searchapi WHERE url IS NOT NULL)
  AND g.url NOT IN (SELECT url FROM mentions_serpapi WHERE url IS NOT NULL)

UNION ALL

SELECT
    'Serper API' AS api,
    COUNT(*) AS unique_urls
FROM mentions_serper_api s
WHERE s.url NOT IN (SELECT url FROM mentions_google_search WHERE url IS NOT NULL)
  AND s.url NOT IN (SELECT url FROM mentions_searchapi WHERE url IS NOT NULL)
  AND s.url NOT IN (SELECT url FROM mentions_serpapi WHERE url IS NOT NULL)

UNION ALL

SELECT
    'SearchAPI' AS api,
    COUNT(*) AS unique_urls
FROM mentions_searchapi sa
WHERE sa.url NOT IN (SELECT url FROM mentions_google_search WHERE url IS NOT NULL)
  AND sa.url NOT IN (SELECT url FROM mentions_serper_api WHERE url IS NOT NULL)
  AND sa.url NOT IN (SELECT url FROM mentions_serpapi WHERE url IS NOT NULL)

UNION ALL

SELECT
    'SerpApi' AS api,
    COUNT(*) AS unique_urls
FROM mentions_serpapi sp
WHERE sp.url NOT IN (SELECT url FROM mentions_google_search WHERE url IS NOT NULL)
  AND sp.url NOT IN (SELECT url FROM mentions_serper_api WHERE url IS NOT NULL)
  AND sp.url NOT IN (SELECT url FROM mentions_searchapi WHERE url IS NOT NULL)

ORDER BY unique_urls DESC;
```

---

## 📊 Platform Distribution Queries

### Query 6: Platform Breakdown Across All APIs

```sql
-- Shows which platforms (Zomato, Instagram, etc.) have the most mentions
WITH all_mentions AS (
    SELECT url FROM mentions_google_search WHERE url IS NOT NULL
    UNION ALL
    SELECT url FROM mentions_serper_api WHERE url IS NOT NULL
    UNION ALL
    SELECT url FROM mentions_searchapi WHERE url IS NOT NULL
    UNION ALL
    SELECT url FROM mentions_serpapi WHERE url IS NOT NULL
)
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
        WHEN url LIKE '%google.com/maps%' THEN 'Google Maps'
        WHEN url LIKE '%dineout%' THEN 'Dineout'
        ELSE 'Other'
    END AS platform,
    COUNT(*) AS total_mentions,
    COUNT(DISTINCT url) AS unique_urls,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS percentage
FROM all_mentions
GROUP BY platform
ORDER BY total_mentions DESC;
```

### Query 7: Platform by API

```sql
-- Shows which API found mentions on which platform
SELECT
    CASE
        WHEN url LIKE '%zomato%' THEN 'Zomato'
        WHEN url LIKE '%justdial%' THEN 'JustDial'
        WHEN url LIKE '%instagram%' THEN 'Instagram'
        WHEN url LIKE '%facebook%' THEN 'Facebook'
        WHEN url LIKE '%swiggy%' THEN 'Swiggy'
        ELSE 'Other'
    END AS platform,
    COUNT(CASE WHEN api = 'Google' THEN 1 END) AS google_count,
    COUNT(CASE WHEN api = 'Serper' THEN 1 END) AS serper_count,
    COUNT(CASE WHEN api = 'SearchAPI' THEN 1 END) AS searchapi_count,
    COUNT(CASE WHEN api = 'SerpApi' THEN 1 END) AS serpapi_count,
    COUNT(*) AS total
FROM (
    SELECT 'Google' AS api, url FROM mentions_google_search
    UNION ALL
    SELECT 'Serper' AS api, url FROM mentions_serper_api
    UNION ALL
    SELECT 'SearchAPI' AS api, url FROM mentions_searchapi
    UNION ALL
    SELECT 'SerpApi' AS api, url FROM mentions_serpapi
) combined
GROUP BY platform
ORDER BY total DESC;
```

---

## 📱 Social Media & Review Platform Queries

### Query 8: Social Media Presence

```sql
-- Instagram, Facebook, YouTube, LinkedIn, Reddit mentions
WITH social_mentions AS (
    SELECT url, title, scraped_at FROM mentions_google_search
    UNION ALL
    SELECT url, title, scraped_at FROM mentions_serper_api
    UNION ALL
    SELECT url, title, scraped_at FROM mentions_searchapi
    UNION ALL
    SELECT url, title, scraped_at FROM mentions_serpapi
)
SELECT
    CASE
        WHEN url LIKE '%instagram%' THEN 'Instagram'
        WHEN url LIKE '%facebook%' THEN 'Facebook'
        WHEN url LIKE '%youtube%' THEN 'YouTube'
        WHEN url LIKE '%linkedin%' THEN 'LinkedIn'
        WHEN url LIKE '%twitter%' THEN 'Twitter'
        WHEN url LIKE '%reddit%' THEN 'Reddit'
    END AS social_platform,
    COUNT(DISTINCT url) AS unique_posts,
    COUNT(*) AS total_mentions,
    MAX(scraped_at) AS latest_mention
FROM social_mentions
WHERE url LIKE '%instagram%'
   OR url LIKE '%facebook%'
   OR url LIKE '%youtube%'
   OR url LIKE '%linkedin%'
   OR url LIKE '%twitter%'
   OR url LIKE '%reddit%'
GROUP BY social_platform
ORDER BY total_mentions DESC;
```

### Query 9: Food Delivery & Review Platforms

```sql
-- Zomato, Swiggy, JustDial, TripAdvisor
WITH all_platforms AS (
    SELECT url, title FROM mentions_google_search
    UNION ALL
    SELECT url, title FROM mentions_serper_api
    UNION ALL
    SELECT url, title FROM mentions_searchapi
    UNION ALL
    SELECT url, title FROM mentions_serpapi
)
SELECT
    CASE
        WHEN url LIKE '%zomato%' THEN 'Zomato (Food Delivery & Reviews)'
        WHEN url LIKE '%swiggy%' THEN 'Swiggy (Food Delivery)'
        WHEN url LIKE '%justdial%' THEN 'JustDial (Business Directory)'
        WHEN url LIKE '%tripadvisor%' THEN 'TripAdvisor (Travel Reviews)'
        WHEN url LIKE '%dineout%' THEN 'Dineout (Restaurant Booking)'
    END AS platform,
    COUNT(DISTINCT url) AS unique_listings,
    COUNT(*) AS total_mentions
FROM all_platforms
WHERE url LIKE '%zomato%'
   OR url LIKE '%swiggy%'
   OR url LIKE '%justdial%'
   OR url LIKE '%tripadvisor%'
   OR url LIKE '%dineout%'
GROUP BY platform
ORDER BY total_mentions DESC;
```

---

## 📝 Content Analysis Queries

### Query 10: Latest Mentions (Last 20)

```sql
-- Most recent mentions with title and URL
SELECT
    api_name,
    LEFT(title, 100) AS title,
    url,
    scraped_at
FROM (
    SELECT 'Google' AS api_name, title, url, scraped_at FROM mentions_google_search
    UNION ALL
    SELECT 'Serper' AS api_name, title, url, scraped_at FROM mentions_serper_api
    UNION ALL
    SELECT 'SearchAPI' AS api_name, title, url, scraped_at FROM mentions_searchapi
    UNION ALL
    SELECT 'SerpApi' AS api_name, title, url, scraped_at FROM mentions_serpapi
) combined
WHERE title IS NOT NULL
ORDER BY scraped_at DESC
LIMIT 20;
```

### Query 11: Mentions with Content (Full Text)

```sql
-- Shows mentions that have content/snippet text
SELECT
    api_name,
    title,
    LEFT(content, 200) AS content_snippet,
    url,
    scraped_at
FROM (
    SELECT 'Google' AS api_name, title, content, url, scraped_at FROM mentions_google_search
    UNION ALL
    SELECT 'Serper' AS api_name, title, content, url, scraped_at FROM mentions_serper_api
    UNION ALL
    SELECT 'SearchAPI' AS api_name, title, content, url, scraped_at FROM mentions_searchapi
    UNION ALL
    SELECT 'SerpApi' AS api_name, title, content, url, scraped_at FROM mentions_serpapi
) combined
WHERE content IS NOT NULL AND content != ''
ORDER BY scraped_at DESC
LIMIT 30;
```

### Query 12: Search by Keyword in Content

```sql
-- Find mentions containing specific keywords (change 'vegetarian' to your keyword)
SELECT
    api_name,
    title,
    LEFT(content, 150) AS content_snippet,
    url
FROM (
    SELECT 'Google' AS api_name, title, content, url FROM mentions_google_search
    UNION ALL
    SELECT 'Serper' AS api_name, title, content, url FROM mentions_serper_api
    UNION ALL
    SELECT 'SearchAPI' AS api_name, title, content, url FROM mentions_searchapi
    UNION ALL
    SELECT 'SerpApi' AS api_name, title, content, url FROM mentions_serpapi
) combined
WHERE LOWER(content) LIKE '%vegetarian%'
   OR LOWER(title) LIKE '%vegetarian%'
ORDER BY api_name;
```

---

## 🔢 Sentiment Analysis Queries

### Query 13: Sentiment Distribution

```sql
-- Shows positive, neutral, negative sentiment counts
SELECT
    sentiment_category,
    COUNT(*) AS count,
    ROUND(AVG(sentiment_score), 3) AS avg_score,
    MIN(sentiment_score) AS min_score,
    MAX(sentiment_score) AS max_score
FROM (
    SELECT sentiment_category, sentiment_score FROM mentions_google_search WHERE sentiment_score IS NOT NULL
    UNION ALL
    SELECT sentiment_category, sentiment_score FROM mentions_serper_api WHERE sentiment_score IS NOT NULL
    UNION ALL
    SELECT sentiment_category, sentiment_score FROM mentions_searchapi WHERE sentiment_score IS NOT NULL
    UNION ALL
    SELECT sentiment_category, sentiment_score FROM mentions_serpapi WHERE sentiment_score IS NOT NULL
) combined
GROUP BY sentiment_category
ORDER BY count DESC;
```

### Query 14: Negative Mentions (Requires Attention)

```sql
-- Shows potentially negative mentions for review
SELECT
    api_name,
    title,
    LEFT(content, 150) AS snippet,
    url,
    sentiment_score,
    sentiment_category
FROM (
    SELECT 'Google' AS api_name, title, content, url, sentiment_score, sentiment_category FROM mentions_google_search
    UNION ALL
    SELECT 'Serper' AS api_name, title, content, url, sentiment_score, sentiment_category FROM mentions_serper_api
    UNION ALL
    SELECT 'SearchAPI' AS api_name, title, content, url, sentiment_score, sentiment_category FROM mentions_searchapi
    UNION ALL
    SELECT 'SerpApi' AS api_name, title, content, url, sentiment_score, sentiment_category FROM mentions_serpapi
) combined
WHERE sentiment_category = 'negative'
   OR sentiment_score < -0.5
ORDER BY sentiment_score ASC
LIMIT 20;
```

---

## 📈 Advanced Analytics Queries

### Query 15: Zomato Deep Dive

```sql
-- Detailed analysis of Zomato mentions
WITH zomato_mentions AS (
    SELECT * FROM mentions_google_search WHERE url LIKE '%zomato%'
    UNION ALL
    SELECT * FROM mentions_serper_api WHERE url LIKE '%zomato%'
    UNION ALL
    SELECT * FROM mentions_searchapi WHERE url LIKE '%zomato%'
    UNION ALL
    SELECT * FROM mentions_serpapi WHERE url LIKE '%zomato%'
)
SELECT
    COUNT(*) AS total_zomato_mentions,
    COUNT(DISTINCT url) AS unique_zomato_urls,
    ROUND(AVG(sentiment_score), 3) AS avg_sentiment,
    ROUND(AVG(rating), 2) AS avg_rating,
    MIN(scraped_at) AS first_found,
    MAX(scraped_at) AS last_found
FROM zomato_mentions;
```

### Query 16: Metadata Analysis (JSONB Fields)

```sql
-- Analyze metadata stored in JSONB fields
SELECT
    api_name,
    COUNT(*) AS total,
    COUNT(CASE WHEN matched_products IS NOT NULL THEN 1 END) AS with_products,
    COUNT(CASE WHEN matched_locations IS NOT NULL THEN 1 END) AS with_locations,
    COUNT(CASE WHEN matched_keywords IS NOT NULL THEN 1 END) AS with_keywords,
    COUNT(CASE WHEN source_metadata IS NOT NULL THEN 1 END) AS with_metadata
FROM (
    SELECT 'Google' AS api_name, matched_products, matched_locations, matched_keywords, source_metadata FROM mentions_google_search
    UNION ALL
    SELECT 'Serper' AS api_name, matched_products, matched_locations, matched_keywords, source_metadata FROM mentions_serper_api
    UNION ALL
    SELECT 'SearchAPI' AS api_name, matched_products, matched_locations, matched_keywords, source_metadata FROM mentions_searchapi
    UNION ALL
    SELECT 'SerpApi' AS api_name, matched_products, matched_locations, matched_keywords, source_metadata FROM mentions_serpapi
) combined
GROUP BY api_name;
```

### Query 17: Time Series Analysis

```sql
-- Mentions collected by date
SELECT
    DATE(scraped_at) AS scrape_date,
    COUNT(*) AS mentions_collected,
    COUNT(DISTINCT url) AS unique_urls
FROM (
    SELECT scraped_at, url FROM mentions_google_search
    UNION ALL
    SELECT scraped_at, url FROM mentions_serper_api
    UNION ALL
    SELECT scraped_at, url FROM mentions_searchapi
    UNION ALL
    SELECT scraped_at, url FROM mentions_serpapi
) combined
GROUP BY DATE(scraped_at)
ORDER BY scrape_date DESC;
```

---

## 🎯 API Comparison Metrics

### Query 18: API Performance Metrics Table

```sql
-- Detailed API performance comparison
SELECT * FROM api_comparison_metrics
ORDER BY run_timestamp DESC;
```

### Query 19: Latest Test Run Results

```sql
-- Results from the most recent API comparison test
SELECT
    test_run_id,
    api_name,
    total_results,
    unique_urls,
    avg_response_time_ms,
    success_rate,
    error_count,
    run_timestamp
FROM api_comparison_metrics
WHERE test_run_id = (SELECT test_run_id FROM api_comparison_metrics ORDER BY run_timestamp DESC LIMIT 1)
ORDER BY total_results DESC;
```

---

## 🔧 Database Maintenance Queries

### Query 20: Table Sizes

```sql
-- Check how much space each table is using
SELECT
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
  AND tablename LIKE 'mentions_%'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

### Query 21: Duplicate URL Check

```sql
-- Find duplicate URLs within each API table
SELECT
    'Google' AS api,
    url,
    COUNT(*) AS duplicate_count
FROM mentions_google_search
GROUP BY url
HAVING COUNT(*) > 1

UNION ALL

SELECT
    'Serper' AS api,
    url,
    COUNT(*) AS duplicate_count
FROM mentions_serper_api
GROUP BY url
HAVING COUNT(*) > 1

UNION ALL

SELECT
    'SearchAPI' AS api,
    url,
    COUNT(*) AS duplicate_count
FROM mentions_searchapi
GROUP BY url
HAVING COUNT(*) > 1

UNION ALL

SELECT 'SerpApi' AS api,
    url,
    COUNT(*) AS duplicate_count
FROM mentions_serpapi
GROUP BY url
HAVING COUNT(*) > 1

ORDER BY duplicate_count DESC;
```

---

## 📤 Export Queries

### Query 22: Export All Data (CSV Ready)

```sql
-- Complete dataset for export to Excel/CSV
SELECT
    'Google' AS api,
    id,
    title,
    content,
    url,
    author,
    published_at,
    scraped_at,
    sentiment_score,
    sentiment_category,
    rating
FROM mentions_google_search

UNION ALL

SELECT
    'Serper' AS api,
    id,
    title,
    content,
    url,
    author,
    published_at,
    scraped_at,
    sentiment_score,
    sentiment_category,
    rating
FROM mentions_serper_api

UNION ALL

SELECT
    'SearchAPI' AS api,
    id,
    title,
    content,
    url,
    author,
    published_at,
    scraped_at,
    sentiment_score,
    sentiment_category,
    rating
FROM mentions_searchapi

UNION ALL

SELECT
    'SerpApi' AS api,
    id,
    title,
    content,
    url,
    author,
    published_at,
    scraped_at,
    sentiment_score,
    sentiment_category,
    rating
FROM mentions_serpapi

ORDER BY scraped_at DESC;
```

---

## 💡 Usage Tips

1. **Run in pgAdmin Query Tool:**

   - Open pgAdmin 4
   - Connect to PostgreSQL server
   - Select `brand_intelligence` database
   - Open Query Tool (Tools → Query Tool)
   - Paste any query above
   - Click Execute (F5)

2. **Export Results:**

   - After running query, click "Download as CSV" button
   - Or right-click results → Export

3. **Customize Queries:**

   - Change `'vegetarian'` in Query 12 to search for any keyword
   - Modify `LIMIT 20` to show more/fewer results
   - Adjust date filters using `WHERE DATE(scraped_at) > '2025-12-01'`

4. **Performance:**
   - Most queries use indexes for fast results
   - If slow, ensure database has been analyzed: `ANALYZE;`

---

**Total Queries:** 22  
**Categories:** Stats, URLs, Platforms, Social Media, Content, Sentiment, Analytics, Maintenance, Export
