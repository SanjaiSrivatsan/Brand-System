# Brand Intelligence System (BIS)

**Automated brand monitoring and sentiment analysis platform for Geetham Veg Restaurant**

---

## 📋 Overview

Brand Intelligence System is a dual-pipeline data collection and analysis platform that automatically monitors online mentions, reviews, and discussions about **Geetham Veg Restaurant** across 10+ digital channels. The system collects 200-280 mentions daily, performs AI-powered sentiment analysis, and stores data in PostgreSQL databases for real-time insights.

### Key Features

- 🔄 **Dual Architecture**: Separate pipelines for free (FREEBIS) and paid (PAIDBIS) sources
- 🤖 **AI Sentiment Analysis**: VADER algorithm optimized for social media and reviews
- 📊 **Multi-Channel Coverage**: 12 data sources across social media, news, reviews, and search
- 💰 **Zero Cost**: Operates on free API tiers and web scraping
- ⚡ **Automated**: 24/7 scheduled collection with APScheduler
- 🌐 **Multilingual**: Supports Tamil, Hindi, and English

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────┐
│           Brand Intelligence System (BIS)               │
├─────────────────────────────────────────────────────────┤
│  ┌──────────────────┐      ┌──────────────────┐       │
│  │   FREE SOURCES   │      │   PAID SOURCES   │       │
│  │   Web Scraping   │      │   API Services   │       │
│  └────────┬─────────┘      └────────┬─────────┘       │
│           │                         │                   │
│           ▼                         ▼                   │
│  ┌──────────────────┐      ┌──────────────────┐       │
│  │  FREEBIS DB      │      │   PAIDBIS DB     │       │
│  │  PostgreSQL      │      │   PostgreSQL     │       │
│  └──────────────────┘      └──────────────────┘       │
│                                                          │
│  ┌────────────────────────────────────────────┐       │
│  │     Analytics & Reporting Layer            │       │
│  │  • Sentiment Analysis (VADER)              │       │
│  │  • Date Extraction & Validation            │       │
│  │  • KPI Calculation                         │       │
│  │  • Trend Detection                         │       │
│  └────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────┘
```

---

## 📡 Data Sources

### FREE Sources (FREEBIS Database)

- **Google Custom Search API** - 100 searches/day
- **Reddit API** - Unlimited (requires registration)
- **DuckDuckGo** - Web scraping
- **Twitter (Nitter)** - RSS feeds
- **Facebook** - Public posts
- **Food Blogs** - RSS aggregation

### PAID Sources (PAIDBIS Database)

- **Serper API** - 2,500 searches/month (free tier)
- **SearchAPI** - 100 searches/month (free tier)
- **SerpAPI** - 100 searches/month (free tier)
- **YouTube Data API** - 10,000 units/day (free)
- **NewsAPI** - 100 requests/day (free tier)

**Total Daily Collection**: 200-280 mentions at **$0/month**

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- PostgreSQL 12+
- Internet connection

### Installation

1. **Clone/Download the repository**

```bash
cd BIS
```

2. **Create virtual environment**

```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

Create a `.env` file in the project root:

```env
# Database Configuration
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password

# Free APIs
GOOGLE_CSE_API_KEY=your_google_api_key
GOOGLE_CSE_ID=your_search_engine_id
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USERNAME=your_reddit_username

# Paid APIs (Free Tiers)
SERPER_API_KEY=your_serper_key
SEARCHAPI_API_KEY=your_searchapi_key
SERPAPI_API_KEY=your_serpapi_key
YOUTUBE_API_KEY=your_youtube_key
NEWS_API_KEY=your_newsapi_key
```

5. **Initialize databases**

```bash
python run_dual_pipeline.py --init-db
```

### Running the System

```bash
# Run both free and paid sources
python run_dual_pipeline.py

# Run only free sources
python run_free_pipeline.py

# Run only paid sources
python run_paid_pipeline.py
```

---

## 📊 Configuration

### Brand Configuration (`config/brands.yaml`)

Define the brand, aliases, keywords, and products to monitor:

```yaml
monitored_brand:
  name: "Geetham Veg Restaurant"
  aliases: ["Geetham", "Geetham Veg", "Geetham Hotel"]
  keywords: ["Geetham review", "Geetham food quality", ...]
  products: ["dosa", "thali", "filter coffee", ...]
  locations: ["T Nagar", "Chennai"]
```

**110 keywords tracked across:**

- Brand names & aliases (15)
- Products/menu items (35)
- Locations (10)
- Service aspects (25)
- General terms (25)

### Source Configuration

**Free Sources** (`config/sources_free.yaml`):

```yaml
google_cse:
  name: "Google Custom Search"
  enabled: true
  schedule: "0 9 * * *" # Daily at 9 AM
  daily_quota: 100
```

**Paid Sources** (`config/sources_paid.yaml`):

```yaml
serper_api:
  name: "Serper API"
  enabled: true
  schedule: "0 */6 * * *" # Every 6 hours
  monthly_quota: 2500
```

---

## 🔧 Technology Stack

| Component        | Technology                        | Purpose                         |
| ---------------- | --------------------------------- | ------------------------------- |
| **Language**     | Python 3.11                       | Core programming                |
| **Database**     | PostgreSQL 15                     | Data storage (2 databases)      |
| **Scheduler**    | APScheduler                       | Automated job scheduling        |
| **Sentiment**    | VADER                             | Social media sentiment analysis |
| **Web Scraping** | BeautifulSoup, Selenium           | HTML parsing, dynamic content   |
| **APIs**         | requests, praw, google-api-client | API integration                 |

### Key Libraries

```
pyyaml              # Configuration management
requests            # HTTP requests
beautifulsoup4      # HTML parsing
selenium            # Dynamic content scraping
feedparser          # RSS feed parsing
praw                # Reddit API
psycopg2-binary     # PostgreSQL connector
vaderSentiment      # Sentiment analysis
python-dotenv       # Environment variables
apscheduler         # Job scheduling
```

---

## 📂 Project Structure

```
BIS/
├── run_dual_pipeline.py        # Main execution script (both sources)
├── run_free_pipeline.py        # Free sources only
├── run_paid_pipeline.py        # Paid sources only
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (create this)
│
├── config/                     # Configuration files
│   ├── brands.yaml            # Brand keywords (110 keywords)
│   ├── sources_free.yaml      # Free sources config (7 sources)
│   ├── sources_paid.yaml      # Paid sources config (5 sources)
│   ├── sources.yaml           # Combined sources
│   └── kpis.yaml             # KPI definitions
│
├── scrapers/                   # Data collection modules
│   ├── base_scraper.py        # Abstract base class
│   ├── google_cse_scraper.py  # Google Custom Search
│   ├── reddit_scraper.py      # Reddit API
│   ├── serper_api_scraper.py  # Serper API
│   ├── youtube_scraper.py     # YouTube Data API
│   └── ... (15 scrapers total)
│
├── storage/                    # Database management
│   ├── dual_db_manager.py     # Connection pooling & operations
│   ├── schema_freebis.sql     # FREEBIS database schema
│   └── schema_paidbis.sql     # PAIDBIS database schema
│
├── utils/                      # Helper functions
│   ├── config_loader.py       # YAML configuration loader
│   ├── date_extractor.py      # URL date extraction (4 layers)
│   ├── logger.py              # Logging configuration
│   └── multilingual.py        # Translation support
│
├── orchestrator/               # Scheduling & health checks
│   ├── scheduler.py           # APScheduler configuration
│   └── health_check.py        # System monitoring
│
├── data/                       # Data storage
│   ├── mentions/              # JSON backups
│   └── logs/                  # Execution logs
│
└── logs/                       # Application logs
```

---

## 💾 Database Schema

### FREEBIS & PAIDBIS Structure

Both databases share the same schema:

```sql
-- Brand information
CREATE TABLE brand (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL UNIQUE,
    aliases TEXT[],
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Data sources
CREATE TABLE data_sources (
    id SERIAL PRIMARY KEY,
    source_name VARCHAR(100) NOT NULL UNIQUE,
    source_type VARCHAR(50),
    is_free BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Collected mentions
CREATE TABLE mentions (
    id SERIAL PRIMARY KEY,
    title TEXT,
    content TEXT,
    url TEXT UNIQUE,
    author VARCHAR(255),
    mention_date TIMESTAMP,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sentiment_score FLOAT,
    sentiment_category VARCHAR(20),
    source_id INTEGER REFERENCES data_sources(id),
    brand_id INTEGER REFERENCES brand(id),
    platform VARCHAR(50),
    matched_keywords TEXT[],
    location VARCHAR(255),
    rating FLOAT,
    metadata JSONB
);
```

---

## 🤖 How It Works

### Workflow

1. **Initialization**

   - Load configurations (brands, sources, KPIs)
   - Connect to FREEBIS and PAIDBIS databases
   - Initialize VADER sentiment analyzer
   - Create scraper instances

2. **Data Collection**

   - For each enabled source:
     - Execute scraper.scrape()
     - Collect raw data (title, content, url, author)

3. **Processing**

   - **Keyword Filtering**: Match against 110 keywords
   - **Sentiment Analysis**: VADER compound score (-1 to +1)
   - **Date Extraction**: 4-layer strategy (API → meta tags → HTML → fallback)
   - **Normalization**: Clean HTML, truncate content, format dates

4. **Storage**

   - Check for duplicates (by URL)
   - Insert new mentions to appropriate database
   - Log results (X collected, Y new stored)

5. **Analysis** (On-Demand)
   - Run SQL queries in pgAdmin
   - Calculate KPIs and trends
   - Generate reports

### Data Flow

```
Scraper → Raw Data → Keyword Filter → Sentiment Analysis →
Date Extraction → Normalization → Duplicate Check → Database Insert
```

---

## 📈 Sentiment Analysis

### VADER (Valence Aware Dictionary and sEntiment Reasoner)

- **Optimized for**: Social media, reviews, informal text
- **Handles**: Emojis, slang, capitalization, punctuation
- **Accuracy**: 82% on social media data

**Scoring:**

```python
{
    'compound': 0.75,      # Overall score: -1 to +1
    'pos': 0.8,           # Positive component: 0 to 1
    'neu': 0.1,           # Neutral component: 0 to 1
    'neg': 0.1            # Negative component: 0 to 1
}
```

**Categorization:**

- `compound >= 0.05` → **Positive**
- `compound <= -0.05` → **Negative**
- `-0.05 < compound < 0.05` → **Neutral**

**Examples:**

```python
"Amazing dosa! 😍 Best in Chennai!"
→ Score: +0.87 (Very Positive)

"Food was okay, nothing special"
→ Score: +0.12 (Slightly Positive)

"Terrible service, will never return"
→ Score: -0.72 (Very Negative)
```

---

## 🔍 Date Extraction

### 4-Layer Strategy

The system uses a sophisticated multi-layer approach to extract publication dates:

**Layer 1: Platform APIs**

- Reddit: `post.created_utc`
- YouTube: `video.publishedAt`
- NewsAPI: `article.publishedAt`
- **Confidence**: HIGH

**Layer 2: HTML Meta Tags**

```html
<meta property="article:published_time" content="2026-01-05" />
<meta name="publish_date" content="2026-01-05" />
<meta itemprop="datePublished" content="2026-01-05" />
```

- **Confidence**: HIGH

**Layer 3: HTML Text Parsing**

- Searches for date patterns in visible text
- Formats: "January 5, 2026", "05/01/2026", "2026-01-05"
- **Confidence**: MEDIUM

**Layer 4: Fallback**

- Uses current timestamp
- **Confidence**: LOW

---

## 📊 SQL Queries for Analysis

### View Recent Mentions

```sql
SELECT title, sentiment_score, url, scraped_at
FROM mentions
ORDER BY scraped_at DESC
LIMIT 20;
```

### Sentiment Distribution

```sql
SELECT
    sentiment_category,
    COUNT(*) as count,
    ROUND(AVG(sentiment_score), 2) as avg_score
FROM mentions
GROUP BY sentiment_category;
```

### Top Sources

```sql
SELECT
    ds.source_name,
    COUNT(m.id) as mentions,
    ROUND(AVG(m.sentiment_score), 2) as avg_sentiment
FROM mentions m
JOIN data_sources ds ON m.source_id = ds.id
GROUP BY ds.source_name
ORDER BY mentions DESC;
```

### Daily Trend

```sql
SELECT
    DATE(scraped_at) as date,
    COUNT(*) as mentions,
    ROUND(AVG(sentiment_score), 2) as avg_sentiment
FROM mentions
WHERE scraped_at >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY DATE(scraped_at)
ORDER BY date DESC;
```

### Product-Specific Sentiment

```sql
SELECT
    UNNEST(matched_keywords) as product,
    COUNT(*) as mentions,
    ROUND(AVG(sentiment_score), 2) as avg_sentiment
FROM mentions
WHERE 'dosa' = ANY(matched_keywords)
   OR 'thali' = ANY(matched_keywords)
GROUP BY product
ORDER BY mentions DESC;
```

---

## 🔧 API Setup Guide

### 1. Google Custom Search API

**Steps:**

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable "Custom Search API"
4. Create credentials (API Key)
5. Go to [Programmable Search Engine](https://programmablesearchengine.google.com/)
6. Create search engine → Get Search Engine ID
7. Add to `.env`: `GOOGLE_CSE_API_KEY` and `GOOGLE_CSE_ID`

**Quota**: 100 searches/day (free)

### 2. Reddit API

**Steps:**

1. Go to [reddit.com/prefs/apps](https://www.reddit.com/prefs/apps)
2. Click "Create App" or "Create Another App"
3. Fill in:
   - **Name**: Geetham Brand Monitor
   - **Type**: script
   - **Redirect URI**: http://localhost:8080
4. Copy **Client ID** (14 characters under app name)
5. Copy **Client Secret**
6. Add to `.env`: `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `REDDIT_USERNAME`

**Quota**: Unlimited (rate limit: 60 requests/minute)

### 3. YouTube Data API

**Steps:**

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable "YouTube Data API v3"
3. Create credentials (API Key)
4. Add to `.env`: `YOUTUBE_API_KEY`

**Quota**: 10,000 units/day (free)

### 4. NewsAPI

**Steps:**

1. Go to [newsapi.org](https://newsapi.org/)
2. Sign up for free account
3. Copy API key
4. Add to `.env`: `NEWS_API_KEY`

**Quota**: 100 requests/day (free tier)

### 5. Serper API

**Steps:**

1. Go to [serper.dev](https://serper.dev/)
2. Sign up for free account
3. Copy API key
4. Add to `.env`: `SERPER_API_KEY`

**Quota**: 2,500 searches/month (free)

### 6. SearchAPI

**Steps:**

1. Go to [searchapi.io](https://www.searchapi.io/)
2. Sign up for free account
3. Copy API key
4. Add to `.env`: `SEARCHAPI_API_KEY`

**Quota**: 100 searches/month (free tier)

### 7. SerpAPI

**Steps:**

1. Go to [serpapi.com](https://serpapi.com/)
2. Sign up for free account
3. Copy API key
4. Add to `.env`: `SERPAPI_API_KEY`

**Quota**: 100 searches/month (free tier)

---

## 🎯 Usage Examples

### Test API Configuration

Create `test_api_config.py`:

```python
from dotenv import load_dotenv
import os

load_dotenv()

# Test Google CSE
print("✓ Google CSE API Key:", os.getenv('GOOGLE_CSE_API_KEY')[:10] + "...")
print("✓ Google CSE ID:", os.getenv('GOOGLE_CSE_ID')[:10] + "...")

# Test Reddit
print("✓ Reddit Client ID:", os.getenv('REDDIT_CLIENT_ID'))
print("✓ Reddit Client Secret:", os.getenv('REDDIT_CLIENT_SECRET')[:5] + "...")
```

### Manual Scraper Test

```python
from scrapers.google_cse_scraper import GoogleCSEScraper
from utils.config_loader import ConfigLoader

config = ConfigLoader()
brands = config.load_brands()
sources = config.load_sources()

scraper = GoogleCSEScraper(
    sources['free_sources']['google_cse'],
    brands
)

mentions = scraper.scrape()
print(f"Collected {len(mentions)} mentions")
```

---

## 📊 Performance Metrics

### Current System Performance

| Metric                | Value                |
| --------------------- | -------------------- |
| **Total Sources**     | 12 (7 free + 5 paid) |
| **Daily Mentions**    | 200-280              |
| **Monthly Mentions**  | 6,000-8,400          |
| **Platforms Covered** | 10+                  |
| **Operating Cost**    | $0/month             |
| **Execution Time**    | 30-60 seconds        |
| **Database Size**     | ~18 MB/month         |

### Sentiment Distribution (Sample)

- **Positive**: 65-70%
- **Neutral**: 20-25%
- **Negative**: 5-10%

---

## 🚀 Expansion Opportunities

### Additional Free Sources

- **Mastodon** - Decentralized social media (RSS)
- **Quora** - Q&A platform (web scraping)
- **Medium** - Blogging platform (RSS)
- **Telegram** - Messaging channels (API)
- **Google News RSS** - News aggregation (RSS)
- **WordPress Blogs** - Food blogs (API)

**Potential Gain**: +25-50 mentions/day at $0 cost

### Premium Sources ($110-130/mo)

- **Twitter API v2** - Full Twitter access ($100/mo)
- **Facebook Graph API** - Authentic Facebook data ($50/mo)
- **Instagram Graph API** - Instagram posts and stories
- **LinkedIn API** - B2B mentions

**Potential Gain**: +80-150 mentions/day

---

## 🛠️ Troubleshooting

### Database Connection Issues

```bash
# Check PostgreSQL is running
psql -U postgres -c "SELECT version();"

# Initialize databases manually
psql -U postgres -f storage/schema_freebis.sql
psql -U postgres -f storage/schema_paidbis.sql
```

### API Quota Exceeded

```python
# Check current quota usage
# Run: python run_paid_pipeline.py
# Output shows: "Daily quota: X/100 used"
```

### Scraper Failures

```bash
# Check logs
cat logs/bis_20260106.log

# Test individual scraper
python -c "from scrapers.google_cse_scraper import *; # test code"
```

### Sentiment Analysis Not Working

```bash
# Install VADER
pip install vaderSentiment

# Test sentiment
python -c "from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer; print(SentimentIntensityAnalyzer().polarity_scores('Great food!'))"
```

---

## 📋 Requirements

### System Requirements

- **OS**: Windows 10/11, Linux, or macOS
- **Python**: 3.8 or higher (3.11 recommended)
- **RAM**: 4 GB minimum, 8 GB recommended
- **Storage**: 10 GB free space
- **Database**: PostgreSQL 12 or higher
- **Internet**: Stable broadband connection

### Python Dependencies

See `requirements.txt` for complete list. Key dependencies:

```
pyyaml>=6.0
requests>=2.28.0
psycopg2-binary>=2.9.5
beautifulsoup4>=4.12.0
selenium>=4.15.0
praw>=7.7.0
vaderSentiment>=3.3.2
apscheduler>=3.10.0
```

---

## 📝 License

This project is proprietary software developed for Geetham Veg Restaurant.

---

## 🤝 Support

For technical support or questions:

- Check logs in `logs/` directory
- Review configuration in `config/` files
- Test API connections with provided scripts
- Refer to inline code documentation

---

## 🔄 Maintenance

### Regular Tasks

- **Daily**: Monitor execution logs
- **Weekly**: Backup databases
- **Monthly**: Clean old log files, update dependencies
- **Quarterly**: Review API quotas and costs

### Database Backup

```bash
# Backup FREEBIS
pg_dump -U postgres FREEBIS > backup_freebis_$(date +%Y%m%d).sql

# Backup PAIDBIS
pg_dump -U postgres PAIDBIS > backup_paidbis_$(date +%Y%m%d).sql
```

### Log Cleanup

```bash
# Remove logs older than 30 days
find logs/ -name "*.log" -mtime +30 -delete
```

---

## 📈 Future Enhancements

### Planned Features

- [ ] Web dashboard with real-time analytics
- [ ] Email/SMS alerts for negative sentiment
- [ ] Competitor tracking (expandable to multi-brand)
- [ ] Image analysis from Instagram/Pinterest
- [ ] GPT-4 integration for advanced sentiment
- [ ] Mobile app for notifications
- [ ] Custom ML model trained on restaurant reviews

---

## 🎯 Success Metrics

**Current Achievement:**

- [OK] 200+ daily mentions at zero cost
- [OK] 82% sentiment analysis accuracy
- [OK] 10+ platforms monitored
- [OK] Fully automated 24/7 collection
- [OK] Dual database architecture for cost optimization

**Target Goals:**

- [TARGET] 400+ daily mentions (Phase 2 expansion)
- [TARGET] 15+ data sources
- [TARGET] 92% sentiment accuracy (BERT upgrade)
- [TARGET] Real-time dashboard
- [TARGET] Competitor analysis module

---

**Version**: 1.0  
**Last Updated**: January 6, 2026  
**Status**: Production Ready
