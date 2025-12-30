# Brand Intelligence System (BIS)

**A comprehensive brand monitoring solution for local Indian restaurants**

## 🎯 What This System Does

Automated multi-source brand monitoring for **Geetham Veg Restaurant** across:

- 🔍 **Web Search** (Google, Serper, SearchAPI, SerpApi)
- 📰 **News & Articles** (NewsAPI, RSS feeds)
- 📺 **Video Content** (YouTube)
- ⭐ **Review Platforms** (Zomato, JustDial, Google Maps)
- 💬 **Social Media** (Instagram, Facebook, Reddit mentions)

### System Capabilities

1. **Multi-API Search Comparison** - Tests 4 different Google Search APIs
2. **Automated Scheduling** - Daily/hourly data collection
3. **PostgreSQL Storage** - Structured data with sentiment analysis
4. **Combined Analytics** - 182 mentions, 100 unique URLs discovered
5. **Quality Scoring** - Identifies high-quality mentions (found by multiple APIs)

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- PostgreSQL 12+
- Windows/Linux/Mac

### 1. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 2. Setup Database

```powershell
# Connect to PostgreSQL
psql -U postgres

# Run in psql:
CREATE DATABASE brand_intelligence;
\c brand_intelligence
\i storage/schema.sql
\i storage/schema_api_comparison.sql
\q
```

### 3. Configure Environment

Edit `.env` file with your API keys:

```env
# Database
POSTGRES_PASSWORD=your_password

# Google Custom Search (100 queries/day FREE)
GOOGLE_API_KEY=your_key
GOOGLE_CSE_ID=your_cse_id

# Serper API (2,500 queries/month FREE)
SERPER_API_KEY=your_key

# SearchAPI (100 queries/month FREE)
SEARCHAPI_API_KEY=your_key

# SerpApi (100 queries/month FREE)
SERPAPI_API_KEY=your_key

# NewsAPI (100 requests/day FREE)
NEWS_API_KEY=your_key

# YouTube Data API (10,000 quota/day FREE)
YOUTUBE_API_KEY=your_key
```

---

## 📊 Current System Status

### ✅ **Fully Operational Features**

| Component              | Status    | Details                            |
| ---------------------- | --------- | ---------------------------------- |
| **API Comparison**     | ✅ Live   | 4 search APIs tested & benchmarked |
| **Database Schema**    | ✅ Ready  | PostgreSQL with 8 tables           |
| **Google Search**      | ✅ Active | 23 mentions collected              |
| **Serper API**         | ✅ Active | 62 mentions (fastest at 7.9s)      |
| **SearchAPI**          | ✅ Active | 61 mentions                        |
| **SerpApi**            | ✅ Active | 36 mentions                        |
| **Combined Analytics** | ✅ Live   | 100 unique URLs identified         |
| **Quality Scoring**    | ✅ Active | 7 high-quality URLs found          |

### ⏳ **Available But Not Configured**

| Feature            | Status          | Setup Required             |
| ------------------ | --------------- | -------------------------- |
| **NewsAPI**        | ⏳ Setup needed | Get key at newsapi.org     |
| **YouTube API**    | ⏳ Setup needed | Enable at Google Console   |
| **Scheduled Jobs** | ⏳ Ready        | Run with `--schedule` flag |
| **Zomato Scraper** | 🔧 Disabled     | Anti-scraping protection   |
| **Google Maps**    | 🔧 Manual CSV   | Awaiting export            |
| **JustDial**       | 🔧 Needs URL    | Update config file         |

---

## 🎮 Usage

### Run API Comparison (Recommended First Run)

```powershell
python run_api_comparison.py
```

**Output:** Compares 4 APIs, stores 180+ mentions, generates detailed report

### Run Single Collection

```powershell
python run.py
```

**Output:** Runs all enabled scrapers once

### Start Scheduled Monitoring

```powershell
python run.py --schedule
```

**Output:** Background monitoring (daily/hourly based on config)

### Health Check

```powershell
python run.py --health
```

**Output:** Verifies database connection, API keys, configurations

### View Results

```powershell
python show_combined_results.py
```

**Output:** Displays combined statistics from all APIs

---

## 📊 Latest Results (Dec 29, 2025)

### API Performance Comparison

| API               | Mentions | Response Time | Free Tier | Recommendation     |
| ----------------- | -------- | ------------- | --------- | ------------------ |
| **Serper API** ⭐ | 62       | 7.9s ⚡       | 2,500/mo  | **Best overall**   |
| **SearchAPI**     | 61       | 20.3s         | 100/mo    | Good alternative   |
| **SerpApi**       | 36       | 233.5s        | 100/mo    | Comprehensive data |
| **Google Search** | 23       | 161.9s        | 100/day   | Official source    |

### Platform Distribution (182 Total Mentions)

- 🍽️ **Zomato:** 37 mentions (20.3%)
- 📞 **JustDial:** 29 mentions (15.9%)
- 📸 **Instagram:** 14 mentions (7.7%)
- 👥 **Facebook:** 12 mentions (6.6%)
- 🛵 **Swiggy:** 9 mentions (4.9%)
- ✈️ **TripAdvisor:** 8 mentions (4.4%)
- 💬 **Reddit:** 7 mentions (3.8%)
- 📺 **YouTube:** 3 mentions (1.6%)

### High-Quality URLs (Found by All 4 APIs)

1. Official Website: geethamveg.com
2. Instagram: @geethamvegrestaurant
3. Swiggy delivery page
4. Zomato T. Nagar listing + reviews
5. Zomato Medavakkam reviews
6. Crispy Fried Opinions blog review

---

## �️ Database Queries

### Check Total Mentions

```powershell
$env:PGPASSWORD="your_password"; psql -U postgres -d brand_intelligence -c "SELECT COUNT(*) FROM mentions;"
```

### View Latest Mentions

```sql
SELECT id, LEFT(title, 60) as title, source_id
FROM mentions
ORDER BY id DESC
LIMIT 10;
```

### Platform Breakdown

```sql
SELECT
    CASE
        WHEN url LIKE '%zomato%' THEN 'Zomato'
        WHEN url LIKE '%youtube%' THEN 'YouTube'
        WHEN url LIKE '%instagram%' THEN 'Instagram'
        WHEN url LIKE '%facebook%' THEN 'Facebook'
        WHEN url LIKE '%swiggy%' THEN 'Swiggy'
        WHEN url LIKE '%justdial%' THEN 'JustDial'
        ELSE 'Other'
    END as platform,
    COUNT(*) as mentions
FROM mentions
GROUP BY platform
ORDER BY mentions DESC;
```

### Compare All 4 APIs

```sql
-- Run query_combined_results.sql for comprehensive analysis
\i query_combined_results.sql
```

---

## 📁 Project Structure

```
BIS/
├── 📄 run.py                          # Main entry point
├── 📄 run_api_comparison.py           # API comparison runner
├── 📄 show_combined_results.py        # Results visualization
├── 📄 test_serpapi.py                 # SerpApi testing script
├── 📄 query_combined_results.sql      # Combined analytics queries
│
├── 📂 config/
│   ├── brands.yaml                    # Brand: Geetham Veg Restaurant
│   ├── sources.yaml                   # 11 data sources configured
│   ├── kpis.yaml                      # Metrics & KPIs
│   └── api_comparison.yaml            # API comparison config
│
├── 📂 scrapers/
│   ├── base_scraper.py                # Base scraper class
│   ├── google_search_scraper.py       # Google Custom Search (✅ Active)
│   ├── serper_api_scraper.py          # Serper API (✅ Active)
│   ├── searchapi_scraper.py           # SearchAPI (✅ Active)
│   ├── serpapi_scraper.py             # SerpApi (✅ Active)
│   ├── newsapi_scraper.py             # NewsAPI (⏳ Setup needed)
│   ├── youtube_scraper.py             # YouTube (⏳ Setup needed)
│   ├── google_maps_scraper.py         # Manual CSV import
│   ├── justdial_scraper.py            # JustDial (🔧 Needs URL)
│   ├── zomato_scraper.py              # Zomato (🔧 Disabled)
│   └── rss_scraper.py                 # RSS feeds
│
├── 📂 storage/
│   ├── db_manager.py                  # Main database manager
│   ├── db_manager_comparison.py       # API comparison DB manager
│   ├── json_backup.py                 # JSON backup utility
│   ├── schema.sql                     # Main database schema
│   └── schema_api_comparison.sql      # API comparison schema
│
├── 📂 orchestrator/
│   ├── scheduler.py                   # Job scheduling (APScheduler)
│   └── health_check.py                # System health monitoring
│
├── 📂 utils/
│   ├── config_loader.py               # YAML config loader
│   ├── logger.py                      # Logging utilities
│   └── multilingual.py                # Language detection
│
├── 📂 reports/                        # Generated reports
│   └── api_comparison_test_*.txt      # 8 comparison reports
│
├── 📂 logs/                           # Application logs
│
├── 📄 .env                            # API keys & credentials
├── 📄 requirements.txt                # Python dependencies (16 packages)
│
└── 📚 Documentation/
    ├── README.md                      # This file
    ├── API_COMPARISON_README.md       # API comparison guide
    ├── COMBINED_RESULTS_SUMMARY.md    # Latest results analysis
    └── NEWSAPI_YOUTUBE_SETUP.md       # Setup instructions
```

---

## 🔧 Configuration Files

### brands.yaml

Defines the monitored brand with:

- **Name:** Geetham Veg Restaurant
- **Aliases:** 24 variations (Geetham, Geethams, @geethamveg, etc.)
- **Keywords:** 50+ search terms (menu items, locations, services)
- **Products:** 20+ menu items tracked
- **Locations:** 3 branches (T. Nagar, Velachery, Medavakkam)

### sources.yaml

Configures 11 data sources:

1. ✅ **google_search** - Google Custom Search API
2. ✅ **serper_api** - Serper.dev API
3. ✅ **searchapi** - SearchAPI.io
4. ✅ **serpapi** - SerpApi
5. ⏳ **news_api** - NewsAPI (setup needed)
6. ⏳ **youtube_mentions** - YouTube Data API (setup needed)
7. 🔧 **zomato_reviews** - Disabled (anti-scraping)
8. 🔧 **google_maps_reviews** - Manual CSV import
9. 🔧 **justdial_reviews** - Needs listing URL
10. 🔧 **food_blogs_rss** - Disabled (not specific)
11. 🔧 **reddit_india** - Optional (requires credentials)

### kpis.yaml

Tracks metrics:

- Brand visibility score
- Sentiment distribution
- Platform reach
- Response time to mentions

---

## 🛠️ Technical Stack

### Core Technologies

- **Python 3.11** - Main language
- **PostgreSQL 18** - Database
- **APScheduler** - Job scheduling
- **PRAW** - Reddit API client
- **Selenium** - Browser automation
- **BeautifulSoup4** - HTML parsing

### Key Python Packages (69 total)

```
pyyaml>=6.0                      # Configuration
requests>=2.28.0                 # HTTP requests
python-dotenv>=0.19.0            # Environment variables
psycopg2-binary>=2.9.5           # PostgreSQL driver
apscheduler>=3.10.0              # Scheduling
beautifulsoup4>=4.12.0           # Web scraping
selenium>=4.15.0                 # Browser automation
feedparser>=6.0.10               # RSS parsing
google-api-python-client>=2.100.0 # Google APIs
newsapi-python>=0.2.7            # NewsAPI client
google-search-results>=2.4.2     # SerpApi client
vaderSentiment>=3.3.2            # Sentiment analysis
langdetect>=1.0.9                # Language detection
```

### Database Schema

- **8 tables** in PostgreSQL
- **4 API-specific tables:** mentions_google_search, mentions_serper_api, mentions_searchapi, mentions_serpapi
- **Main table:** mentions (unified storage)
- **Supporting tables:** brand, data_sources, kpis, kpi_values, alerts

---

## 📊 API Comparison Features

### What Gets Compared

1. **Result Count** - Number of mentions found
2. **Response Time** - API latency
3. **Coverage** - Unique vs duplicate URLs
4. **Quality** - URLs found by multiple APIs
5. **Platform Distribution** - Where mentions appear
6. **Cost Efficiency** - Free tier limits vs results

### Comparison Output

- **Console Report** - Real-time progress
- **Text Report** - Detailed analysis in reports/
- **Database Storage** - Separate tables per API
- **SQL Analytics** - 12 pre-built queries

### View Comparison Results

```powershell
# Python script (formatted output)
python show_combined_results.py

# SQL queries (pgAdmin or psql)
psql -U postgres -d brand_intelligence -f query_combined_results.sql

# Latest report
type reports\api_comparison_test_*.txt | Select-Object -Last 1
```

---

## 🎯 Use Cases

### 1. Brand Monitoring

Track mentions across web, social media, reviews

- Daily automated collection
- Sentiment analysis
- Alert on negative reviews

### 2. Competitive Analysis

Compare with competitor restaurants

- Market share by platform
- Customer sentiment comparison
- Service quality benchmarks

### 3. Marketing Insights

Understand customer discussions

- Popular menu items
- Customer preferences
- Service improvement areas

### 4. API Selection

Choose best search API for your needs

- Cost vs results analysis
- Response time requirements
- Data quality priorities

---

## 🚨 Known Issues & Solutions

### Issue: Zomato Scraper Disabled

**Reason:** Anti-scraping protection (Cloudflare, rate limits)  
**Solution:** Use manual CSV export or paid data partnership

### Issue: Google Maps Manual CSV

**Reason:** Dynamic content, complex authentication  
**Solution:** Export reviews manually from Google My Business

### Issue: JustDial Returns 0 Results

**Reason:** Invalid listing URL in sources.yaml  
**Solution:** Update `listing_url` with actual JustDial page

### Issue: SerpApi Slow (233s)

**Reason:** Comprehensive data collection  
**Solution:** Acceptable for thorough analysis; use Serper for speed

---

## 📚 Documentation

### Main Documents

- **README.md** (this file) - System overview & quick start
- **API_COMPARISON_README.md** - API comparison detailed guide
- **COMBINED_RESULTS_SUMMARY.md** - Latest analysis (Dec 29, 2025)
- **NEWSAPI_YOUTUBE_SETUP.md** - Setup instructions for additional APIs

### Getting API Keys (All FREE Tiers)

#### 1. Google Custom Search

```
1. Visit: https://developers.google.com/custom-search
2. Create project in Google Cloud Console
3. Enable Custom Search API
4. Create API key
5. Create search engine at: https://programmablesearchengine.google.com/
6. Get CSE ID
7. Add to .env: GOOGLE_API_KEY, GOOGLE_CSE_ID
```

#### 2. Serper API (Recommended ⭐)

```
1. Visit: https://serper.dev
2. Sign up with email
3. Copy API key from dashboard
4. Add to .env: SERPER_API_KEY
5. Free tier: 2,500 queries/month
```

#### 3. SearchAPI

```
1. Visit: https://www.searchapi.io
2. Sign up
3. Copy API key
4. Add to .env: SEARCHAPI_API_KEY
5. Free tier: 100 queries/month
```

#### 4. SerpApi

```
1. Visit: https://serpapi.com
2. Sign up
3. Copy API key
4. Add to .env: SERPAPI_API_KEY
5. Free tier: 100 queries/month
```

#### 5. NewsAPI

```
1. Visit: https://newsapi.org/register
2. Enter email
3. Choose "Individual" plan (FREE)
4. Copy API key
5. Add to .env: NEWS_API_KEY
6. Free tier: 100 requests/day
```

#### 6. YouTube Data API

```
1. Visit: https://console.cloud.google.com/apis/library
2. Search "YouTube Data API v3"
3. Click Enable
4. Create credentials (API key)
5. Add to .env: YOUTUBE_API_KEY
6. Free tier: 10,000 quota units/day
```

---

## 🔐 Security & Best Practices

### Environment Variables

- ✅ All API keys in `.env` (not committed to git)
- ✅ `.gitignore` configured to exclude sensitive files
- ✅ Database password secured

### API Rate Limits

- Google Search: 100/day - Auto-throttled
- Serper API: 2,500/month - Monitored
- SearchAPI: 100/month - Tracked
- SerpApi: 100/month - Rate limited
- NewsAPI: 100/day - Scheduled optimally
- YouTube: 10,000 quota/day - Efficient queries

### Best Practices

1. **Start with API comparison** to choose best API
2. **Monitor free tier limits** (logs show usage)
3. **Schedule jobs during low-traffic hours** (2-8 AM)
4. **Backup database regularly** (JSON backup included)
5. **Review logs** for errors and performance

---

## 🤝 Contributing

### Report Issues

Found a bug or have suggestions? Create an issue on GitHub.

### Add New Data Sources

1. Create scraper in `scrapers/` extending `BaseScraper`
2. Add configuration to `config/sources.yaml`
3. Register in `orchestrator/scheduler.py`
4. Test with `python run.py`

### Improve Existing Scrapers

1. Check `scrapers/` for implementation
2. Follow existing patterns (error handling, logging, rate limiting)
3. Test thoroughly before committing

---

## 📞 Support & Resources

### Internal Resources

- **Logs:** Check `logs/` directory for detailed execution logs
- **Reports:** View `reports/` for API comparison results
- **SQL Queries:** Use `query_combined_results.sql` for analytics
- **Health Check:** Run `python run.py --health` for diagnostics

### External Resources

- **Google Custom Search:** https://developers.google.com/custom-search
- **Serper API Docs:** https://serper.dev/docs
- **SearchAPI Docs:** https://www.searchapi.io/docs
- **SerpApi Docs:** https://serpapi.com/docs
- **NewsAPI Docs:** https://newsapi.org/docs
- **YouTube API Docs:** https://developers.google.com/youtube/v3

### Troubleshooting

1. **Database connection failed:** Verify PostgreSQL is running, check password
2. **API key invalid:** Regenerate key, check `.env` syntax (no spaces)
3. **No results returned:** Check API quotas, verify brand name in config
4. **Scraper timeout:** Increase timeout in scraper config, check internet connection

---

## 📈 Future Enhancements

### Planned Features

- [ ] Real-time dashboard (Streamlit/Dash)
- [ ] Email alerts for negative sentiment
- [ ] Competitor tracking module
- [ ] Advanced sentiment analysis (BERT models)
- [ ] Multi-brand support
- [ ] Mobile app integration
- [ ] WhatsApp alerts

### Nice-to-Have

- [ ] Machine learning for trend prediction
- [ ] Automated response suggestions
- [ ] Image recognition for food photos
- [ ] Voice of customer analysis
- [ ] API cost optimizer

---

## 📄 License

Open-source for educational and commercial use.

---

## 🎉 Credits

**Developed for:** Geetham Veg Restaurant  
**Purpose:** Automated brand intelligence & reputation monitoring  
**Date:** December 2025  
**Version:** 2.0 (API Comparison Edition)

---

## 🚀 Getting Started Checklist

- [x] Python 3.11 installed
- [x] PostgreSQL 18 running
- [x] Database created
- [x] Dependencies installed (`pip install -r requirements.txt`)
- [x] `.env` configured with API keys
- [x] Run API comparison (`python run_api_comparison.py`)
- [x] Review results (`python show_combined_results.py`)
- [ ] Add NewsAPI key (optional)
- [ ] Add YouTube API key (optional)
- [ ] Schedule jobs (`python run.py --schedule`)
- [ ] Setup monitoring dashboard (future)

**System Status:** ✅ **FULLY OPERATIONAL** (4 APIs active, 182 mentions collected, 100 unique URLs)

**Next Steps:**

1. Add remaining API keys (NewsAPI, YouTube)
2. Review collected mentions in database
3. Start scheduled monitoring
4. Analyze platform-specific insights
