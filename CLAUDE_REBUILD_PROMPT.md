# Claude AI Prompt: Rebuild Brand Intelligence System (100% Free, No APIs)

## 🎯 Project Overview

Build a **Brand Intelligence System** for monitoring online mentions of **Geetham Veg Restaurant** (Chennai, India) using **100% FREE methods with NO API dependencies**. The system should collect brand mentions from public websites through web scraping only and any other sources

---

## 📋 Core Requirements

### 1. **NO APIs Allowed**

- ❌ No Google Custom Search API
- ❌ No Serper API / SearchAPI / SerpApi
- ❌ No NewsAPI
- ❌ No YouTube Data API
- ✅ Use web scraping with Selenium/BeautifulSoup only
- ✅ Use RSS feeds (free, no authentication)
- ✅ Use public HTML parsing

### 2. **Data Sources to Scrape** (Priority Order)

#### **A. Direct Web Scraping (High Priority)**

1. **Zomato Reviews** - `https://www.zomato.com/chennai/geetham-veg-restaurant-t-nagar`

   - Extract: Reviews, ratings, review dates, reviewer names
   - Method: Selenium (handles dynamic content)

2. **JustDial Listings** - Search "Geetham Veg Restaurant Chennai"

   - Extract: Customer reviews, ratings, phone numbers, addresses
   - Method: BeautifulSoup (static HTML)

3. **Google Maps Reviews** - Search restaurant on Google Maps

   - Extract: Reviews, ratings, photos, review dates
   - Method: Selenium (scroll to load all reviews)

4. **TripAdvisor** - Search "Geetham Chennai"
   - Extract: Traveler reviews, ratings, photos
   - Method: BeautifulSoup

#### **B. Social Media Scraping (Public Only)**

5. **Instagram** - `https://www.instagram.com/geethamvegrestaurant/`

   - Extract: Posts, captions, hashtags, post dates, likes
   - Method: Instaloader (open-source library)

6. **Facebook Public Page** - If available

   - Extract: Public posts, comments, reactions
   - Method: facebook-scraper library (no API)

7. **Reddit** - Search `r/Chennai`, `r/IndianFood` for "Geetham"
   - Extract: Posts, comments, upvotes, post dates
   - Method: PRAW (Reddit API - FREE tier, no credit card)

#### **C. RSS Feeds (No Authentication)**

8. **Food Blogs** - Chennai food bloggers

   - Extract: Blog posts mentioning restaurant
   - Method: feedparser library

9. **News Sites RSS**
   - Times of India Chennai
   - The Hindu Chennai
   - Method: feedparser

#### **D. Search Engine Scraping (Use Carefully)**

10. **DuckDuckGo Search** (No API needed)
    - Query: "Geetham Veg Restaurant Chennai"
    - Extract: Search result URLs, titles, snippets
    - Method: duckduckgo-search library

### 3. **Data Collection Requirements**

Each collected mention MUST include:

```python
{
    "id": 1,
    "source": "zomato",  # Source platform name
    "title": "Great South Indian Food",
    "content": "Full review text here...",
    "url": "https://www.zomato.com/...",
    "author": "Rajesh Kumar",
    "rating": 4.5,  # If available
    "published_date": "2025-12-15",  # ⚠️ CRITICAL: Date of original post/review
    "scraped_date": "2025-12-30",  # Date when we collected this data
    "sentiment_score": 0.8,  # Calculated using VADER
    "sentiment_category": "positive",  # positive/negative/neutral
    "platform_type": "review_site",  # review_site/social_media/news/blog
    "location": "T. Nagar",  # If mentioned
    "has_images": true,  # If images present
    "metadata": {
        "likes": 45,
        "comments": 12,
        "shares": 5
    }
}
```

**⚠️ CRITICAL FIELDS:**

- `published_date` - Extract from original post/review (not scrape date!)
- `scraped_date` - Timestamp when we collected this mention
- `source` - Which platform (zomato, instagram, reddit, etc.)
- `url` - Direct link to the mention

---

## 🛠️ Technical Architecture

### **Technology Stack**

```yaml
Language: Python 3.11+
Database: PostgreSQL (free, self-hosted)

Core Libraries:
  - selenium==4.15.0 # Dynamic content scraping
  - beautifulsoup4==4.12.0 # HTML parsing
  - lxml==4.9.0 # XML parsing
  - feedparser==6.0.10 # RSS feeds
  - psycopg2-binary==2.9.5 # PostgreSQL
  - praw==7.7.0 # Reddit (free API)
  - instaloader==4.10.3 # Instagram scraping
  - facebook-scraper==0.2.59 # Facebook public data
  - duckduckgo-search==3.9.6 # Search without API
  - requests==2.32.0 # HTTP requests
  - vaderSentiment==3.3.2 # Sentiment analysis
  - langdetect==1.0.9 # Language detection
  - webdriver-manager==4.0.0 # ChromeDriver auto-install
  - apscheduler==3.10.0 # Job scheduling
  - python-dotenv==1.0.0 # Environment variables

Optional:
  - playwright==1.40.0 # Alternative to Selenium
```

### **Database Schema**

```sql
-- PostgreSQL Schema
CREATE TABLE mentions (
    id SERIAL PRIMARY KEY,
    source VARCHAR(50) NOT NULL,           -- zomato, instagram, reddit, etc.
    title TEXT,
    content TEXT,
    url TEXT UNIQUE,                       -- Prevent duplicates
    author VARCHAR(255),
    rating FLOAT,

    -- ⚠️ CRITICAL DATE FIELDS
    published_date DATE,                   -- When was the post/review created
    scraped_date TIMESTAMP DEFAULT NOW(),  -- When we collected it

    sentiment_score FLOAT,
    sentiment_category VARCHAR(20),
    platform_type VARCHAR(30),             -- review_site, social_media, news, blog
    location VARCHAR(100),
    has_images BOOLEAN DEFAULT FALSE,

    metadata JSONB,                        -- Store likes, comments, etc.

    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_mentions_source ON mentions(source);
CREATE INDEX idx_mentions_published_date ON mentions(published_date);
CREATE INDEX idx_mentions_scraped_date ON mentions(scraped_date);
CREATE INDEX idx_mentions_url ON mentions(url);
CREATE INDEX idx_mentions_sentiment ON mentions(sentiment_category);
```

### **Project Structure**

```
BIS_Free/
├── scrapers/
│   ├── zomato_scraper.py           # Selenium-based Zomato scraper
│   ├── justdial_scraper.py         # JustDial reviews
│   ├── google_maps_scraper.py      # Google Maps reviews (Selenium)
│   ├── tripadvisor_scraper.py      # TripAdvisor reviews
│   ├── instagram_scraper.py        # Instaloader for Instagram
│   ├── facebook_scraper.py         # facebook-scraper library
│   ├── reddit_scraper.py           # PRAW for Reddit
│   ├── rss_scraper.py              # RSS feed parser
│   ├── duckduckgo_scraper.py       # DuckDuckGo search
│   └── base_scraper.py             # Abstract base class
│
├── storage/
│   ├── db_manager.py               # PostgreSQL operations
│   └── schema.sql                  # Database schema
│
├── utils/
│   ├── date_extractor.py           # ⚠️ Extract dates from text/HTML
│   ├── sentiment_analyzer.py      # VADER sentiment analysis
│   ├── text_cleaner.py            # Clean scraped text
│   └── logger.py                  # Logging utility
│
├── scheduler/
│   └── job_scheduler.py           # APScheduler for automation
│
├── config/
│   ├── brands.yaml                # Brand keywords
│   └── sources.yaml               # Scraping configs
│
├── .env                           # Credentials (Reddit, etc.)
├── requirements.txt
└── run.py                         # Main entry point
```

---

## 📝 Implementation Guidelines

### **1. Date Extraction Strategy** ⚠️ CRITICAL

Each scraper must implement **date extraction logic**:

```python
# Example: Zomato Review Date Extraction
def extract_review_date(review_element):
    """
    Zomato shows dates like:
    - "2 days ago"
    - "1 week ago"
    - "Dec 15, 2025"
    - "15th December"
    """
    date_text = review_element.find('time').get('datetime')  # Try structured data first

    if not date_text:
        date_text = review_element.find(class_='review-date').text

    # Convert relative dates to absolute
    if "days ago" in date_text:
        days = int(date_text.split()[0])
        return datetime.now() - timedelta(days=days)
    elif "weeks ago" in date_text:
        weeks = int(date_text.split()[0])
        return datetime.now() - timedelta(weeks=weeks)
    else:
        return parse_date(date_text)  # Use dateutil.parser
```

**Date Extraction Requirements:**

- ✅ Convert relative dates ("2 days ago") to absolute dates
- ✅ Handle multiple date formats (DD/MM/YYYY, Month Day, Year, etc.)
- ✅ Store in `YYYY-MM-DD` format in database
- ✅ Always separate `published_date` from `scraped_date`

### **2. Polite Scraping**

```python
# Respect robots.txt
from urllib.robotparser import RobotFileParser

# Rate limiting
import time
time.sleep(random.uniform(2, 5))  # Random delay between requests

# Rotate user agents
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36...',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)...',
]

# Use headless browser for stealth
chrome_options.add_argument('--headless')
chrome_options.add_argument('--disable-blink-features=AutomationControlled')
```

### **3. Error Handling**

```python
import logging

def scrape_with_retry(scraper_func, max_retries=3):
    for attempt in range(max_retries):
        try:
            return scraper_func()
        except Exception as e:
            logging.error(f"Attempt {attempt+1} failed: {e}")
            time.sleep(5 * attempt)  # Exponential backoff
    return None
```

### **4. Duplicate Detection**

```python
# Use URL as unique constraint
def store_mention(mention):
    try:
        cur.execute("""
            INSERT INTO mentions (source, title, url, published_date, scraped_date, ...)
            VALUES (%s, %s, %s, %s, NOW(), ...)
            ON CONFLICT (url) DO NOTHING
        """, (mention['source'], mention['title'], mention['url'], mention['published_date'], ...))
    except Exception as e:
        logging.error(f"Duplicate or error: {e}")
```

### **5. Sentiment Analysis**

```python
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()

def analyze_sentiment(text):
    scores = analyzer.polarity_scores(text)
    compound = scores['compound']

    if compound >= 0.05:
        category = 'positive'
    elif compound <= -0.05:
        category = 'negative'
    else:
        category = 'neutral'

    return compound, category
```

---

## 🎯 Specific Scraper Requirements

### **Zomato Scraper** (Priority: HIGH)

```python
# File: scrapers/zomato_scraper.py

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

class ZomatoScraper:
    def __init__(self):
        self.url = "https://www.zomato.com/chennai/geetham-veg-restaurant-t-nagar"
        self.driver = self.setup_selenium()

    def scrape_reviews(self):
        self.driver.get(self.url)

        # Scroll to load all reviews
        for _ in range(5):
            self.driver.execute_script("window.scrollBy(0, 1000)")
            time.sleep(2)

        reviews = self.driver.find_elements(By.CLASS_NAME, 'review-item')

        mentions = []
        for review in reviews:
            mention = {
                'source': 'zomato',
                'title': review.find_element(By.CLASS_NAME, 'review-title').text,
                'content': review.find_element(By.CLASS_NAME, 'review-text').text,
                'author': review.find_element(By.CLASS_NAME, 'reviewer-name').text,
                'rating': float(review.find_element(By.CLASS_NAME, 'rating-value').text),
                'url': self.url,
                'published_date': self.extract_date(review),  # ⚠️ CRITICAL
                'platform_type': 'review_site'
            }
            mentions.append(mention)

        return mentions
```

### **Instagram Scraper** (Priority: MEDIUM)

```python
# File: scrapers/instagram_scraper.py

import instaloader

class InstagramScraper:
    def __init__(self):
        self.loader = instaloader.Instaloader()
        self.profile_name = "geethamvegrestaurant"

    def scrape_posts(self, max_posts=50):
        profile = instaloader.Profile.from_username(self.loader.context, self.profile_name)

        mentions = []
        for post in profile.get_posts():
            if len(mentions) >= max_posts:
                break

            mention = {
                'source': 'instagram',
                'title': post.caption[:100] if post.caption else '',
                'content': post.caption,
                'url': f"https://www.instagram.com/p/{post.shortcode}/",
                'author': self.profile_name,
                'published_date': post.date.date(),  # ⚠️ Instaloader provides this
                'platform_type': 'social_media',
                'has_images': True,
                'metadata': {
                    'likes': post.likes,
                    'comments': post.comments
                }
            }
            mentions.append(mention)

        return mentions
```

### **Reddit Scraper** (Priority: MEDIUM)

```python
# File: scrapers/reddit_scraper.py

import praw

class RedditScraper:
    def __init__(self):
        # Reddit API is FREE, needs registration
        self.reddit = praw.Reddit(
            client_id=os.getenv('REDDIT_CLIENT_ID'),
            client_secret=os.getenv('REDDIT_CLIENT_SECRET'),
            user_agent='BrandIntelligence/1.0'
        )

    def search_mentions(self, query="Geetham Restaurant Chennai", limit=100):
        mentions = []

        for submission in self.reddit.subreddit("Chennai+IndianFood").search(query, limit=limit):
            mention = {
                'source': 'reddit',
                'title': submission.title,
                'content': submission.selftext,
                'url': submission.url,
                'author': str(submission.author),
                'published_date': datetime.fromtimestamp(submission.created_utc).date(),  # ⚠️
                'platform_type': 'social_media',
                'metadata': {
                    'upvotes': submission.score,
                    'comments': submission.num_comments
                }
            }
            mentions.append(mention)

        return mentions
```

---

## 📊 Deliverables

### **Phase 1: Core Scrapers** (Week 1)

- [ ] Zomato scraper with date extraction
- [ ] JustDial scraper
- [ ] Instagram scraper (Instaloader)
- [ ] Reddit scraper (PRAW)
- [ ] PostgreSQL database setup
- [ ] Basic sentiment analysis

### **Phase 2: Additional Sources** (Week 2)

- [ ] Google Maps scraper (Selenium)
- [ ] TripAdvisor scraper
- [ ] Facebook scraper
- [ ] RSS feed scrapers
- [ ] DuckDuckGo search scraper

### **Phase 3: Automation** (Week 3)

- [ ] APScheduler integration
- [ ] Daily scraping jobs
- [ ] Error logging and monitoring
- [ ] Duplicate detection
- [ ] Data export to CSV/Excel

### **Phase 4: Analytics** (Week 4)

- [ ] SQL queries for insights
- [ ] Sentiment trend analysis
- [ ] Platform comparison
- [ ] Dashboard (optional - Streamlit)

---

## 🚨 Critical Requirements Checklist

- [ ] **NO paid APIs used** (only free libraries)
- [ ] **Date extraction implemented** for every scraper
- [ ] **Separate `published_date` and `scraped_date`** fields
- [ ] **Sentiment analysis** on all text content
- [ ] **URL-based duplicate prevention**
- [ ] **Rate limiting** (2-5 seconds between requests)
- [ ] **Error handling** with retries
- [ ] **Logging** for all operations
- [ ] **PostgreSQL database** with proper indexes
- [ ] **Scheduling** for automated daily collection

---

## 🎯 Success Criteria

1. **Collect 100+ mentions** within first week
2. **Zero API costs** (all free tools)
3. **Accurate date tracking** (published vs scraped)
4. **No duplicate entries** in database
5. **Sentiment analysis** working on all mentions
6. **Automated scheduling** runs daily without manual intervention
7. **Data exportable** to CSV for Excel analysis

---

## 📚 Reference Documentation

- **Selenium:** https://selenium-python.readthedocs.io/
- **BeautifulSoup:** https://www.crummy.com/software/BeautifulSoup/bs4/doc/
- **Instaloader:** https://instaloader.github.io/
- **PRAW (Reddit):** https://praw.readthedocs.io/
- **facebook-scraper:** https://github.com/kevinzg/facebook-scraper
- **duckduckgo-search:** https://github.com/deedy5/duckduckgo_search
- **VADER Sentiment:** https://github.com/cjhutto/vaderSentiment

---

## 🔧 Environment Setup Commands

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install selenium beautifulsoup4 lxml feedparser psycopg2-binary praw instaloader facebook-scraper duckduckgo-search requests vaderSentiment langdetect webdriver-manager apscheduler python-dotenv

# Setup PostgreSQL
psql -U postgres
CREATE DATABASE brand_intelligence_free;
\c brand_intelligence_free
\i storage/schema.sql
\q

# Run scraper
python run.py
```

---

## 💡 Additional Notes

- **Reddit API** is free but requires registration at https://www.reddit.com/prefs/apps
- **Respect robots.txt** on all websites
- **Use VPN/proxies** if IP gets blocked
- **Run during off-peak hours** (2-6 AM IST) for polite scraping
- **Store raw HTML** if needed for later parsing
- **Consider using Playwright** as alternative to Selenium (faster)

---

## 🎯 Final Prompt for Claude

**Please build a Brand Intelligence System that:**

1. Uses **ZERO paid APIs** - only free web scraping
2. Collects mentions from **Zomato, Instagram, Reddit, Google Maps, TripAdvisor**
3. **Extracts and stores both `published_date` (original post date) and `scraped_date` (collection date)**
4. Uses **PostgreSQL** for storage
5. Implements **sentiment analysis** with VADER
6. Has **automated scheduling** for daily collection
7. Includes **22+ SQL queries** for data analysis in pgAdmin
8. Follows **polite scraping practices** (rate limiting, user agents)

Focus on making the system **production-ready, error-resistant, and fully automated**.
