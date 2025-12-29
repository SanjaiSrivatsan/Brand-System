# API Comparison for Brand Intelligence System

This module compares three different Google Search APIs for brand monitoring:

1. **Google Custom Search API** (Official Google)
2. **Serper.dev API** (Professional Search API)
3. **SearchAPI.io** (Comprehensive Search API)

## Setup Instructions

### 1. Database Setup

First, ensure PostgreSQL is running and create the database:

```powershell
# Connect to PostgreSQL
psql -U postgres

# Create database (or use existing one)
CREATE DATABASE brand_intelligence_comparison;

# Exit psql
\q
```

### 2. Install Python Dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure API Keys

The API keys are already configured in `.env` file:

```env
# Serper.dev API (2,500 free queries/month)
SERPER_API_KEY=0ef49ffb96b3d1ccfad490c0a805056bb5e29014

# SearchAPI.io (100 free queries/month)
SEARCHAPI_API_KEY=qp8Z5AftqsZopptXwYLHLK8W

# Google Custom Search API (Optional - 100 queries/day)
GOOGLE_API_KEY=your_key_here
GOOGLE_CSE_ID=your_cse_id_here
```

### 4. Run the Comparison

```powershell
python run_api_comparison.py
```

## What the Comparison Does

1. **Runs Each API Scraper**

   - Executes 5 search queries per API
   - Collects brand mentions for "Geetham Veg Restaurant"
   - Measures response time and success rate

2. **Stores Results in Separate Tables**

   - `mentions_google_search` - Google Custom Search results
   - `mentions_serper_api` - Serper API results
   - `mentions_searchapi` - SearchAPI results

3. **Analyzes Overlap and Uniqueness**

   - Finds URLs discovered by multiple APIs
   - Identifies unique mentions per API
   - Calculates coverage and quality metrics

4. **Generates Comparison Report**
   - Saved to `reports/api_comparison_[timestamp].txt`
   - Includes advantages/disadvantages for each API
   - Provides recommendation based on use case

## Database Schema

### Separate Tables for Each API

Each API stores results in its own table with identical structure:

```sql
CREATE TABLE mentions_[api_name] (
    id SERIAL PRIMARY KEY,
    source_id INTEGER,
    title TEXT,
    content TEXT,
    url TEXT,
    author VARCHAR(255),
    published_at TIMESTAMP,
    scraped_at TIMESTAMP,
    sentiment_score FLOAT,
    sentiment_category VARCHAR(20),
    rating FLOAT,
    source_metadata JSONB,
    matched_keywords JSONB,
    ...
);
```

### Comparison Views

**api_comparison_summary**: Overall statistics per API

```sql
SELECT * FROM api_comparison_summary;
```

**api_url_overlap**: URLs found by multiple APIs

```sql
SELECT * FROM api_url_overlap;
```

**api_unique_mentions**: Mentions unique to each API

```sql
SELECT * FROM api_unique_mentions;
```

## API Comparison Summary

### 1. Google Custom Search API

**Free Tier**: 100 queries/day  
**Cost**: $5 per 1,000 queries

**Advantages**:

- ✅ Official Google product (most reliable)
- ✅ Good documentation and support
- ✅ Stable with long-term support
- ✅ Customizable search engine settings

**Disadvantages**:

- ❌ Most restrictive free tier
- ❌ Requires Custom Search Engine setup
- ❌ Higher cost for paid plans
- ❌ Limited features vs alternatives

**Best For**: Organizations requiring official Google integration

---

### 2. Serper.dev API ⭐ RECOMMENDED

**Free Tier**: 2,500 queries/month  
**Cost**: $2 per 1,000 queries

**Advantages**:

- ✅ **BEST free tier** (25x more than Google)
- ✅ Fast response times
- ✅ Real-time Google results (no cache)
- ✅ Includes Knowledge Graph & People Also Ask
- ✅ Simple setup (just API key)
- ✅ Lower cost for paid plans
- ✅ Excellent for production use

**Disadvantages**:

- ❌ Paid plans required for high volume
- ❌ Rate limiting on free tier
- ❌ Requires API key management

**Best For**: Small to medium businesses, daily brand monitoring

**Use Case for Geetham Veg Restaurant**:

- Daily monitoring: ~5-10 queries/day = 150-300/month
- Well within free tier limit
- Fast enough for real-time alerts
- Best balance of features and cost

---

### 3. SearchAPI.io

**Free Tier**: 100 queries/month  
**Cost**: $3 per 1,000 queries

**Advantages**:

- ✅ Very detailed response structure
- ✅ Excellent local results support
- ✅ Comprehensive metadata
- ✅ Supports multiple search engines
- ✅ Good for detailed analysis

**Disadvantages**:

- ❌ Smallest free tier (100/month)
- ❌ Slower response times
- ❌ More complex response structure
- ❌ Medium pricing

**Best For**: Detailed market research, local business analysis

---

## Recommendation

### 🏆 Winner: Serper.dev API

**Why Serper is the best choice for Geetham Veg Restaurant:**

1. **Generous Free Tier**: 2,500 queries/month allows daily monitoring without cost
2. **Perfect for Daily Use**: 5-10 queries/day = 150-300/month (well within limits)
3. **Fast & Reliable**: Real-time results with low latency
4. **Rich Features**: Knowledge Graph and PAA provide better context
5. **Cost-Effective Scaling**: Only $2/1,000 queries if you need to scale

**Expected Monthly Usage**:

```
Daily monitoring: 5 queries/day × 30 days = 150 queries/month
Weekly deep scan: 20 queries/week × 4 weeks = 80 queries/month
Total: ~230 queries/month (still 90% within free tier)
```

## Query Examples

Each API searches for:

1. `"Geetham Veg Restaurant" review`
2. `"Geetham Veg Restaurant" Chennai restaurant`
3. `"Geetham Veg Restaurant" rating feedback`
4. `Geetham Veg Restaurant food quality service`
5. `Geetham Veg Restaurant T Nagar [location-specific]`

## Files Created

### Scrapers

- `scrapers/serper_api_scraper.py` - Serper.dev implementation
- `scrapers/searchapi_scraper.py` - SearchAPI.io implementation
- `scrapers/google_search_scraper.py` - Already existed

### Database

- `storage/schema_api_comparison.sql` - Extended schema for comparison
- `storage/db_manager_comparison.py` - Database manager for API comparison

### Configuration

- `config/api_comparison.yaml` - API comparison configuration
- `.env` - Updated with API keys

### Scripts

- `run_api_comparison.py` - Main comparison runner

### Reports

- `reports/api_comparison_[timestamp].txt` - Generated comparison report

## Viewing Results

### Check Database

```powershell
# Connect to database
psql -U postgres -d brand_intelligence_comparison

# View summary
SELECT * FROM api_comparison_summary;

# View overlap
SELECT * FROM api_url_overlap ORDER BY api_count DESC LIMIT 10;

# View unique mentions
SELECT * FROM api_unique_mentions;

# Check specific API results
SELECT COUNT(*) FROM mentions_serper_api;
SELECT COUNT(*) FROM mentions_searchapi;
SELECT COUNT(*) FROM mentions_google_search;
```

### View Report

The generated report is saved in `reports/` directory with detailed analysis.

## Cost Analysis (for 10,000 queries/month)

| API                  | Free Tier   | Paid Cost | Total Cost    |
| -------------------- | ----------- | --------- | ------------- |
| Google Custom Search | 100/day     | $45/month | $45/month     |
| Serper.dev           | 2,500/month | $15/month | **$15/month** |
| SearchAPI.io         | 100/month   | $30/month | $30/month     |

**Winner**: Serper.dev saves $30/month (67% cheaper) than Google

## Troubleshooting

### API Key Issues

If an API is not working:

1. Check `.env` file has correct API key
2. Verify API key is active on provider's dashboard
3. Check rate limits haven't been exceeded

### Database Connection

If database connection fails:

```powershell
# Check PostgreSQL is running
Get-Service postgresql*

# Check connection
psql -U postgres -d brand_intelligence_comparison
```

### No Results Found

If no mentions are found:

- APIs are working correctly (they'll return empty if no matches)
- Try broader search terms in brand config
- Check if brand name is spelled correctly

## Next Steps

1. **Run Regular Monitoring**: Schedule daily runs with best API (Serper)
2. **Set Up Alerts**: Add notification for negative sentiment
3. **Expand Queries**: Add more search terms from `config/brands.yaml`
4. **Integrate with Main System**: Use selected API in `run.py`

## Support

For issues:

- Serper.dev: https://serper.dev/docs
- SearchAPI.io: https://www.searchapi.io/docs
- Google Custom Search: https://developers.google.com/custom-search
