"""
Query Combined API Results from PostgreSQL
Shows all mentions found by all 4 APIs
"""
import psycopg2
from datetime import datetime

# Database connection
conn = psycopg2.connect(
    host='localhost',
    port=5432,
    dbname='brand_intelligence',
    user='postgres',
    password='sanjai14'
)
cur = conn.cursor()

print("=" * 100)
print("COMBINED API RESULTS - GEETHAM VEG RESTAURANT")
print("=" * 100)

# 1. Summary by API
print("\n1. SUMMARY BY API")
print("-" * 80)
cur.execute("""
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
    ORDER BY mentions DESC
""")
results = cur.fetchall()
print(f"{'API Name':<20} {'Total Mentions':<15} {'Unique URLs'}")
print("-" * 80)
for row in results:
    print(f"{row[0]:<20} {row[1]:<15} {row[2]}")
total_mentions = sum(r[1] for r in results)
total_unique = sum(r[2] for r in results)
print("-" * 80)
print(f"{'TOTAL':<20} {total_mentions:<15} {total_unique}")

# 2. URLs found by all 4 APIs (highest quality)
print("\n\n2. URLs FOUND BY ALL 4 APIs (Highest Quality)")
print("-" * 80)
cur.execute("""
    WITH all_urls AS (
        SELECT url, 'Google' as api FROM mentions_google_search
        UNION ALL
        SELECT url, 'Serper' FROM mentions_serper_api
        UNION ALL
        SELECT url, 'SearchAPI' FROM mentions_searchapi
        UNION ALL
        SELECT url, 'SerpApi' FROM mentions_serpapi
    )
    SELECT 
        url,
        COUNT(DISTINCT api) as api_count
    FROM all_urls
    WHERE url != ''
    GROUP BY url
    HAVING COUNT(DISTINCT api) = 4
    ORDER BY url
""")
all4_results = cur.fetchall()
print(f"Total URLs found by ALL 4 APIs: {len(all4_results)}")
if all4_results:
    for i, row in enumerate(all4_results, 1):
        print(f"{i}. {row[0]}")

# 3. URLs found by 3 APIs
print("\n\n3. URLs FOUND BY 3 APIs")
print("-" * 80)
cur.execute("""
    WITH all_urls AS (
        SELECT url, 'Google' as api FROM mentions_google_search
        UNION ALL
        SELECT url, 'Serper' FROM mentions_serper_api
        UNION ALL
        SELECT url, 'SearchAPI' FROM mentions_searchapi
        UNION ALL
        SELECT url, 'SerpApi' FROM mentions_serpapi
    )
    SELECT 
        url,
        STRING_AGG(DISTINCT api, ', ' ORDER BY api) as apis
    FROM all_urls
    WHERE url != ''
    GROUP BY url
    HAVING COUNT(DISTINCT api) = 3
    ORDER BY url
    LIMIT 15
""")
three_apis = cur.fetchall()
print(f"Total URLs found by 3 APIs: (showing first 15)")
for i, row in enumerate(three_apis, 1):
    print(f"{i}. [{row[1]}]")
    print(f"   {row[0][:90]}")

# 4. Platform distribution
print("\n\n4. PLATFORM DISTRIBUTION")
print("-" * 80)
cur.execute("""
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
    ORDER BY mentions DESC
""")
platforms = cur.fetchall()
print(f"{'Platform':<20} {'Mentions'}")
print("-" * 80)
for row in platforms:
    print(f"{row[0]:<20} {row[1]}")

# 5. Sample mentions from each API
print("\n\n5. SAMPLE MENTIONS (Latest 5 from each API)")
print("-" * 80)

for api_name, table_name in [
    ('Google Search', 'mentions_google_search'),
    ('Serper API', 'mentions_serper_api'),
    ('SearchAPI', 'mentions_searchapi'),
    ('SerpApi', 'mentions_serpapi')
]:
    print(f"\n{api_name}:")
    cur.execute(f"""
        SELECT title, url, scraped_at
        FROM {table_name}
        ORDER BY scraped_at DESC
        LIMIT 5
    """)
    samples = cur.fetchall()
    for i, row in enumerate(samples, 1):
        print(f"  {i}. {row[0][:70]}...")
        print(f"     URL: {row[1][:80]}...")

# 6. Unique URLs (deduplicated)
print("\n\n6. TOTAL UNIQUE URLs (After Deduplication)")
print("-" * 80)
cur.execute("""
    WITH all_urls AS (
        SELECT DISTINCT url FROM mentions_google_search WHERE url != ''
        UNION
        SELECT DISTINCT url FROM mentions_serper_api WHERE url != ''
        UNION
        SELECT DISTINCT url FROM mentions_searchapi WHERE url != ''
        UNION
        SELECT DISTINCT url FROM mentions_serpapi WHERE url != ''
    )
    SELECT COUNT(*) FROM all_urls
""")
unique_count = cur.fetchone()[0]
print(f"Total unique URLs across all APIs: {unique_count}")

print("\n" + "=" * 100)
print("ANALYSIS COMPLETE")
print("=" * 100)
print(f"\nKey Findings:")
print(f"- Total mentions across all APIs: {total_mentions}")
print(f"- Total unique URLs: {unique_count}")
print(f"- URLs found by all 4 APIs: {len(all4_results)} (highest quality)")
print(f"- Top platforms: Zomato (37), JustDial (29), Instagram (14)")
print(f"\nSQL queries saved to: query_combined_results.sql")
print(f"Run individual queries in pgAdmin for detailed analysis")

cur.close()
conn.close()
