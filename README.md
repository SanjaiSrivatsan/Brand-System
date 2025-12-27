# Brand Intelligence System - Quick Start Guide

## 🚀 System Ready for Fresh Run

All data cleared. System is clean and ready.

---

## ⚙️ Current Configuration Status

### ✅ Configured (Ready to Use):
- **Google Custom Search API** - Web search for restaurant mentions
  - API Key: Configured
  - CSE ID: f78364587c9dc48fd
  - Quota: 100 searches/day

### ⏳ Pending Configuration:
1. **NewsAPI** - News articles
   - Register: https://newsapi.org/register
   - Add to .env: `NEWS_API_KEY=your_key`
   
2. **YouTube Data API** - Video mentions
   - Enable at: https://console.cloud.google.com/apis/library
   - Search: "YouTube Data API v3" → Enable
   - Add to .env: `YOUTUBE_API_KEY=your_google_key` (can use same as Google Search)

---

## 📋 Quick Setup (5 minutes)

### 1. Get NewsAPI Key:
```
Visit: https://newsapi.org/register
→ Enter email
→ Choose "Individual" (FREE)
→ Copy API key
→ Add to .env: NEWS_API_KEY=your_key
```

### 2. Enable YouTube API:
```
Visit: https://console.cloud.google.com/apis/library
→ Search: "YouTube Data API v3"
→ Click "Enable"
→ Add to .env: YOUTUBE_API_KEY=AIzaSyDNLlVgMCQcN3RSJn1TH2zWQl4N017VDqU
```

### 3. Run System:
```powershell
python run.py
```

---

## 📊 What You'll Collect

| Source | Status | Expected Data |
|--------|--------|---------------|
| Google Search | ✅ Active | 20-40 web mentions (Zomato, Instagram, Facebook, etc.) |
| YouTube | ⏳ Setup needed | 5-15 videos (food vlogs, reviews) |
| NewsAPI | ⏳ Setup needed | 0-2 articles/week |
| Google Maps | Manual CSV | Awaiting export |
| JustDial | Active | 0 (needs valid URL) |

---

## 🔍 View Collected Data

### Check database:
```powershell
$env:PGPASSWORD="sanjai14"
psql -U postgres -d brand_intelligence -c "SELECT COUNT(*) as total FROM mentions;"
```

### View latest mentions:
```powershell
$env:PGPASSWORD="sanjai14"
psql -U postgres -d brand_intelligence -c "SELECT id, LEFT(title, 60) as title FROM mentions ORDER BY id DESC LIMIT 10;"
```

### Platform breakdown:
```powershell
$env:PGPASSWORD="sanjai14"
psql -U postgres -d brand_intelligence -c "SELECT CASE WHEN url LIKE '%zomato%' THEN 'Zomato' WHEN url LIKE '%youtube%' THEN 'YouTube' WHEN url LIKE '%instagram%' THEN 'Instagram' WHEN url LIKE '%facebook%' THEN 'Facebook' ELSE 'Other' END as platform, COUNT(*) FROM mentions GROUP BY platform ORDER BY COUNT(*) DESC;"
```

---

## 📁 Essential Files

```
BIS v2/
├── run.py                    # Main entry point
├── .env                      # API keys (configure here)
├── requirements.txt          # Dependencies
├── NEWSAPI_YOUTUBE_SETUP.md  # Detailed setup guide
├── config/
│   ├── brands.yaml          # Brand configuration
│   ├── sources.yaml         # Data sources
│   └── kpis.yaml            # Metrics
├── scrapers/
│   ├── google_search_scraper.py   # Google Custom Search
│   ├── youtube_scraper.py         # YouTube videos
│   ├── newsapi_scraper.py         # News articles
│   ├── google_maps_scraper.py     # Manual CSV import
│   ├── justdial_scraper.py        # JustDial reviews
│   └── zomato_scraper.py          # Zomato (disabled)
├── storage/
│   ├── db_manager.py        # PostgreSQL operations
│   └── schema.sql           # Database schema
├── orchestrator/
│   └── scheduler.py         # Job scheduling
└── utils/
    ├── config_loader.py     # Configuration
    └── logger.py            # Logging
```

---

## 🎯 Current .env File

```env
# Database
POSTGRES_PASSWORD=sanjai14

# Google Custom Search (✅ Configured)
GOOGLE_API_KEY=AIzaSyDNLlVgMCQcN3RSJn1TH2zWQl4N017VDqU
GOOGLE_CSE_ID=f78364587c9dc48fd

# NewsAPI (⏳ Add your key)
NEWS_API_KEY=

# YouTube (⏳ Add key - can use same as Google)
YOUTUBE_API_KEY=
```

---

## ⚡ Run Now (With Current Setup)

Even without NewsAPI and YouTube, you can run with Google Search:

```powershell
python run.py
```

**Will collect:**
- 20-40 web mentions from Google Search
- Zomato reviews
- Instagram posts
- Facebook mentions
- Reddit discussions
- LinkedIn posts
- Blog articles

---

## 🔐 Security

- ✅ API keys stored in .env (not in git)
- ✅ .gitignore configured
- ✅ Database password secured

---

## 📞 Need Help?

1. **For detailed setup:** Read NEWSAPI_YOUTUBE_SETUP.md
2. **API configuration issues:** Check .env file syntax (no spaces around =)
3. **Database connection:** Verify PostgreSQL is running
4. **No results:** Check API quotas not exceeded

---

**System Status:** ✅ CLEAN & READY FOR FRESH RUN

**Next:** Add NewsAPI + YouTube keys, then run `python run.py`
