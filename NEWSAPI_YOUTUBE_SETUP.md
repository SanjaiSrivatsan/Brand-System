# Complete API Setup Guide
## NewsAPI + YouTube Configuration

---

## 📰 NewsAPI Setup (2 minutes)

### What It Does:
Searches news articles for restaurant mentions

### Free Tier:
- 100 requests/day
- 1 month of news history
- No credit card required

### Setup Steps:

1. **Register:**
   - Go to: https://newsapi.org/register
   - Enter your email and name
   - Choose "Individual" (FREE plan)
   - Verify your email

2. **Get API Key:**
   - Log in to: https://newsapi.org/account
   - Copy your API key from the dashboard

3. **Add to .env file:**
   - Open: `D:\Internship Works\BIS v2\.env`
   - Find the line: `NEWS_API_KEY=`
   - Paste your key: `NEWS_API_KEY=abc123...your_key`

4. **Test:**
   ```powershell
   python run.py
   ```
   Look for: `Found X news articles`

---

## 🎥 YouTube Data API Setup (5 minutes)

### What It Does:
Finds YouTube videos mentioning your restaurant (reviews, vlogs, food tours)

### Free Tier:
- 10,000 quota units/day
- 100 video searches = 10,000 units
- Sufficient for daily monitoring

### Setup Steps:

1. **Go to Google Cloud Console:**
   - Visit: https://console.cloud.google.com/apis/credentials
   - Use same project as Google Custom Search ("Restaurant Monitor")

2. **Enable YouTube Data API v3:**
   - Click "Enable APIs and Services"
   - Search for "YouTube Data API v3"
   - Click "Enable"

3. **Get API Key:**
   - Go to: https://console.cloud.google.com/apis/credentials
   - Your existing API key can be used for both Google Search AND YouTube
   - OR create a new one: Click "Create Credentials" → "API Key"
   - Copy the key

4. **Add to .env file:**
   - Open: `D:\Internship Works\BIS v2\.env`
   - Option A (same key as Google Search): 
     ```env
     YOUTUBE_API_KEY=AIzaSyDNLlVgMCQcN3RSJn1TH2zWQl4N017VDqU
     ```
   - Option B (separate key): Paste your new YouTube key

5. **Test:**
   ```powershell
   python run.py
   ```
   Look for: `Found X YouTube mentions`

---

## ✅ Your Current .env File

After configuration, it should look like:

```env
# PostgreSQL Database
POSTGRES_PASSWORD=sanjai14

# Google Custom Search (✅ Already configured)
GOOGLE_API_KEY=AIzaSyDNLlVgMCQcN3RSJn1TH2zWQl4N017VDqU
GOOGLE_CSE_ID=f78364587c9dc48fd

# NewsAPI (⏳ Configure this)
NEWS_API_KEY=your_newsapi_key_here

# YouTube Data API (⏳ Configure this - can use same key as Google)
YOUTUBE_API_KEY=AIzaSyDNLlVgMCQcN3RSJn1TH2zWQl4N017VDqU
```

**Note:** YouTube and Google Custom Search can share the same API key!

---

## 🚀 Run the System

After adding both API keys:

```powershell
python run.py
```

**Expected Output:**
```
✅ Found 22 mentions from Google Search
✅ Found 5 YouTube mentions  
✅ Found 2 news articles
Total: 29 new mentions stored
```

---

## 📊 Check Results

```powershell
$env:PGPASSWORD="sanjai14"
psql -U postgres -d brand_intelligence -c "SELECT CASE WHEN url LIKE '%youtube%' THEN 'YouTube' WHEN url LIKE '%news%' THEN 'News' WHEN url LIKE '%zomato%' THEN 'Zomato' ELSE 'Other' END as source, COUNT(*) FROM mentions GROUP BY source ORDER BY COUNT(*) DESC;"
```

---

## 💡 What You'll Get

### From NewsAPI:
- ⚠️ Low volume for small restaurants (0-2 mentions/week)
- ✅ Food safety reports (if applicable)
- ✅ Restaurant awards/features (if applicable)
- ✅ Local Chennai news mentions

### From YouTube:
- ✅ Food vlogger reviews (if your restaurant was featured)
- ✅ "Best restaurants in Chennai" compilation videos
- ✅ Food delivery reviews
- ✅ Travel/tourism videos mentioning your restaurant
- ✅ Customer-uploaded dining experiences

**Expected Volume:**
- YouTube: 5-15 videos (one-time finds, then 0-2 new/week)
- NewsAPI: 0-2 articles/week

---

## 🔑 API Key Quick Reference

| Service | Same as Google Search? | Get Key From |
|---------|----------------------|--------------|
| Google Custom Search | N/A (primary) | https://console.cloud.google.com/apis/credentials |
| YouTube Data API | ✅ YES (can share) | Same console, enable YouTube API |
| NewsAPI | ❌ NO (separate) | https://newsapi.org/register |

---

## 🎯 Full System Status

After all configurations:

| Source | Status | Data Volume |
|--------|--------|-------------|
| Google Custom Search | ✅ Active | 20-40 mentions/run |
| YouTube Videos | ⏳ Pending setup | 5-15 videos |
| NewsAPI | ⏳ Pending setup | 0-2 articles/week |
| JustDial | ⚠️ Needs URL | 0 (placeholder URL) |
| Google Maps | ⚠️ Manual CSV | Awaiting export |

---

## 📞 Troubleshooting

### NewsAPI returns 0 results:
- ✅ Normal for small restaurants
- Major news doesn't cover local eateries
- Keep enabled for future mentions

### YouTube returns 0 results:
- ✅ Normal if no food vloggers reviewed your restaurant
- Try enabling different search terms in config
- Consider creating YouTube presence

### "API key not configured" error:
1. Check .env file has no spaces: `KEY=value` (not `KEY = value`)
2. Restart terminal after editing .env
3. Verify key is on same line (no line breaks)

---

## 🎬 Next Steps

1. **Get NewsAPI key** (2 min): https://newsapi.org/register
2. **Use existing Google API key for YouTube** (already have it!)
3. **Add both to .env**
4. **Run:** `python run.py`
5. **Check:** View results in database

**Your system will then monitor:**
- ✅ Web search results (Google)
- ✅ YouTube videos
- ✅ News articles
- ✅ Social media (via Google Search)
- ✅ Review platforms (via Google Search)
