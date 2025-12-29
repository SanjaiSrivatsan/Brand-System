# Combined API Results Summary - Geetham Veg Restaurant

**Date:** December 29, 2025  
**Database:** brand_intelligence (PostgreSQL)

---

## 📊 Executive Summary

### Overall Statistics

- **Total Mentions:** 182 across all 4 APIs
- **Unique URLs:** 100 (after deduplication)
- **High-Quality URLs:** 7 found by all 4 APIs
- **Medium-Quality URLs:** ~35 found by 3 APIs
- **APIs Tested:** Google Custom Search, Serper API, SearchAPI, SerpApi

---

## 🎯 Results by API

| API Name          | Mentions | Unique URLs | Response Time | Free Tier   |
| ----------------- | -------- | ----------- | ------------- | ----------- |
| **Serper API**    | 62       | 62          | 7.9s ⚡       | 2,500/month |
| **SearchAPI**     | 61       | 61          | 20.3s         | 100/month   |
| **SerpApi**       | 36       | 36          | 233.5s        | 100/month   |
| **Google Search** | 23       | 23          | 161.9s        | 100/day     |

### Key Observations:

- **Serper API** leads with most mentions (62) and fastest response time
- **SearchAPI** close second with 61 mentions
- **SerpApi** improved from 12 → 36 mentions after fixing implementation
- **Google Search** most restrictive but official Google product

---

## 🏆 High-Quality URLs (Found by All 4 APIs)

These 7 URLs were discovered by all APIs, indicating highest relevance:

1. **Crispy Fried Opinions Blog**  
   https://crispyfriedopinions.com/2022/06/12/geetham-veg-restaurant-velachery-chennai/

2. **Official Website**  
   https://www.geethamveg.com/

3. **Instagram Profile**  
   https://www.instagram.com/geethamvegrestaurant/?hl=en

4. **Swiggy Listing**  
   https://www.swiggy.com/city/chennai/geetham-veg-restaurant

5. **Zomato Medavakkam Reviews**  
   https://www.zomato.com/chennai/geetham-veg-restaurant-medavakkam/reviews

6. **Zomato T. Nagar Listing**  
   https://www.zomato.com/chennai/geetham-veg-restaurant-t-nagar

7. **Zomato T. Nagar Reviews**  
   https://www.zomato.com/chennai/geetham-veg-restaurant-t-nagar/reviews

---

## 📍 Platform Distribution

Where Geetham Veg Restaurant is mentioned most:

| Platform             | Mentions | Percentage |
| -------------------- | -------- | ---------- |
| **Zomato**           | 37       | 20.3%      |
| **JustDial**         | 29       | 15.9%      |
| **Instagram**        | 14       | 7.7%       |
| **Facebook**         | 12       | 6.6%       |
| **Official Website** | 9        | 4.9%       |
| **Swiggy**           | 9        | 4.9%       |
| **TripAdvisor**      | 8        | 4.4%       |
| **Reddit**           | 7        | 3.8%       |
| **YouTube**          | 3        | 1.6%       |
| **Other**            | 51       | 28.0%      |

### Platform Insights:

- **Zomato dominates** with 37 mentions (restaurant reviews platform)
- **JustDial strong** with 29 mentions (local business directory)
- **Social media presence:** Instagram (14) + Facebook (12) = 26 mentions
- **Food delivery platforms:** Swiggy (9) mentions
- **Community discussions:** Reddit (7) mentions about restaurant experiences

---

## 🔍 Sample Mentions from Each API

### Google Custom Search

Latest mentions found:

1. Zomato reviews (Medavakkam location)
2. Instagram post about food passion
3. LinkedIn company profile
4. Instagram Purasawalkam opening announcement
5. Facebook complaint about delivery delay

### Serper API

Latest mentions found:

1. Magicpin listing (T. Nagar)
2. JustDial menu (T. Nagar)
3. FavHiker restaurant listing
4. Facebook official page
5. TripAdvisor reviews

### SearchAPI

Latest mentions found:

1. JustDial updated menu (2025)
2. Zomato Anna Salai location
3. YouTube detailed review video
4. TripAdvisor restaurant reviews
5. Instagram official profile

### SerpApi

Unique features captured:

1. **People Also Ask:** "Is Geetham Veg suitable for vegetarians?"
2. **Knowledge Graph:** Official business information
3. Swiggy restaurant listing
4. JustDial updated menu
5. Facebook official page

---

## 📈 URLs Found by 3 APIs (High Confidence)

Sample of 15 URLs validated by 3 different APIs:

1. **Official Website** - geethamveg.com (SearchAPI, SerpApi, Serper)
2. **Facebook Posts** - Multiple promotional posts
3. **Instagram** - Various posts (Google, SearchAPI, Serper)
4. **InstaHop** - Restaurant details
5. **JustDial** - Multiple location listings (6+ entries)
6. **Reddit** - Community discussions
7. **Sangeetha Veg FAQs** - Competitor comparison
8. **Swiggy** - Cross-city listings

---

## 💡 Recommendations

### Best API for Production: **Serper API**

**Reasons:**

1. ✅ Most mentions found (62)
2. ⚡ Fastest response time (7.9s vs 161s-233s)
3. 📊 Best free tier (2,500/month = 83/day)
4. 💰 Cost-effective scaling ($2/1000 queries)
5. 🎯 Good coverage of all platforms

### Alternative Options:

**SearchAPI** - If you need:

- Very detailed local business data
- Comprehensive metadata
- Same mention volume as Serper (61)

**SerpApi** - If you need:

- Knowledge Graph information
- People Also Ask questions
- More detailed structured data

**Google Custom Search** - If you need:

- Official Google product
- Stable long-term support
- Custom search engine control

---

## 🗄️ SQL Queries for Analysis

All SQL queries have been saved to: `query_combined_results.sql`

### Key Queries Available:

1. **View All Mentions Combined** - UNION of all 4 API tables
2. **Summary by API** - Total mentions, unique URLs, sentiment
3. **Find Duplicates** - URLs found by multiple APIs
4. **Unique Mentions** - URLs found by only one API
5. **Top 20 URLs** - Most commonly found URLs
6. **Detailed View** - Full content with title and snippets
7. **High-Quality URLs** - Found by all 4 APIs
8. **Platform Analysis** - Which platforms mention Geetham most
9. **Latest 50 Mentions** - Most recent discoveries
10. **Deduplication** - Unique URLs only (no duplicates)
11. **Export to CSV** - Export combined results
12. **Metadata Analysis** - Special features from each API

### How to Use:

```sql
-- Run in pgAdmin or psql
\i query_combined_results.sql

-- Or run individual queries from the file
```

---

## 📊 Data Quality Insights

### Coverage Analysis:

- **7 URLs found by all 4 APIs** → Highest confidence
- **~35 URLs found by 3 APIs** → High confidence
- **100 unique URLs total** → Good overall coverage
- **182 total mentions** → Comprehensive scanning

### Platform Coverage:

✅ **Well covered:** Zomato (37), JustDial (29), Instagram (14)  
✅ **Moderate:** Facebook (12), Swiggy (9), TripAdvisor (8)  
⚠️ **Limited:** YouTube (3), LinkedIn, Other blogs

### Recommendation:

Combine all APIs for maximum coverage, but **Serper API alone provides 62% of unique URLs** with fastest performance.

---

## 🚀 Next Steps

1. **Regular Monitoring:** Schedule daily runs with Serper API (within free tier)
2. **Sentiment Analysis:** Install VADER and re-analyze sentiment scores
3. **Alerting:** Set up notifications for new mentions
4. **Reporting:** Generate weekly/monthly trend reports
5. **Deduplication:** Use the 100 unique URLs as master list

---

## 📁 Files Created

1. ✅ `show_combined_results.py` - Python script to query all results
2. ✅ `query_combined_results.sql` - 12 SQL queries for analysis
3. ✅ `reports/api_comparison_test_20251229_112322.txt` - Full comparison report
4. ✅ Database tables:
   - `mentions_google_search` (23 mentions)
   - `mentions_serper_api` (62 mentions)
   - `mentions_searchapi` (61 mentions)
   - `mentions_serpapi` (36 mentions)

---

## 🎓 Lessons Learned

1. **SerpApi Implementation:** Using official package (google-search-results) vs requests made 3x difference
2. **API Differences:** Each API finds unique mentions, combining gives best coverage
3. **Performance Trade-offs:** Faster isn't always better if coverage is limited
4. **Free Tier Value:** Serper's 2,500/month beats Google's 100/day
5. **Data Quality:** 7 URLs verified by all 4 APIs = gold standard

---

**Generated:** December 29, 2025  
**System:** Brand Intelligence System v1.0  
**Location:** D:\BIS\
