"""
Reddit API Scraper (100% Free)
Searches Reddit for brand mentions using PRAW (Python Reddit API Wrapper)

Setup:
1. Create Reddit app: https://www.reddit.com/prefs/apps
2. Add credentials to .env:
   REDDIT_CLIENT_ID=your_id
   REDDIT_CLIENT_SECRET=your_secret
   REDDIT_USER_AGENT=BrandMonitor/1.0 by YourUsername
"""

import logging
import os
from typing import List, Dict, Any
from datetime import datetime
from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)

try:
    import praw
    PRAW_AVAILABLE = True
except ImportError:
    PRAW_AVAILABLE = False
    logger.warning("praw not installed. Install: pip install praw")


class RedditScraper(BaseScraper):
    """Scrapes Reddit for brand mentions using official API."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        self.brand_name = brand_config['monitored_brand']['name']
        
        # Get API credentials from environment
        self.client_id = os.getenv('REDDIT_CLIENT_ID', '')
        self.client_secret = os.getenv('REDDIT_CLIENT_SECRET', '')
        self.user_agent = os.getenv('REDDIT_USER_AGENT', 'BrandMonitor/1.0')
        
        # Search configuration
        self.subreddits = source_config.get('subreddits', ['all'])
        self.max_results = source_config.get('max_results', 25)
        self.time_filter = source_config.get('time_filter', 'week')  # hour, day, week, month, year, all
    
    def scrape(self) -> List[Dict[str, Any]]:
        """Search Reddit for brand mentions."""
        if not PRAW_AVAILABLE:
            logger.error("praw library not installed")
            return []
        
        if not self.client_id or not self.client_secret:
            logger.error("Reddit API credentials not configured in .env file")
            logger.info("Setup instructions:")
            logger.info("1. Create app at: https://www.reddit.com/prefs/apps")
            logger.info("2. Add to .env: REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT")
            return []
        
        try:
            # Initialize Reddit client
            reddit = praw.Reddit(
                client_id=self.client_id,
                client_secret=self.client_secret,
                user_agent=self.user_agent
            )
            
            logger.info(f"Connected to Reddit API as: {self.user_agent}")
            
            all_items = []
            
            # Search queries
            search_queries = [
                f'"{self.brand_name}"',
                f'{self.brand_name} Chennai',
                f'{self.brand_name} restaurant',
                f'{self.brand_name} review'
            ]
            
            for query in search_queries:
                try:
                    logger.info(f"Searching Reddit: {query}")
                    
                    # Search across specified subreddits
                    subreddit = reddit.subreddit('+'.join(self.subreddits))
                    results = subreddit.search(
                        query,
                        limit=self.max_results,
                        time_filter=self.time_filter,
                        sort='relevance'
                    )
                    
                    for submission in results:
                        # Check if relevant using keyword matching
                        text = f"{submission.title} {submission.selftext}"
                        matched_keywords = self.matches_keywords(text)
                        
                        if matched_keywords:
                            # Get sentiment
                            sentiment = self.analyze_sentiment(text)
                            
                            item = {
                                'title': submission.title,
                                'content': submission.selftext if submission.selftext else submission.title,
                                'url': f"https://reddit.com{submission.permalink}",
                                'author': str(submission.author) if submission.author else 'Unknown',
                                'published_at': datetime.fromtimestamp(submission.created_utc),
                                'mention_date': datetime.fromtimestamp(submission.created_utc).date(),
                                'sentiment_score': sentiment['score'],
                                'sentiment_category': sentiment['category'],
                                'matched_keywords': matched_keywords,
                                'source_metadata': {
                                    'source': 'reddit',
                                    'subreddit': submission.subreddit.display_name,
                                    'score': submission.score,
                                    'num_comments': submission.num_comments,
                                    'upvote_ratio': submission.upvote_ratio,
                                    'query': query
                                }
                            }
                            
                            all_items.append(item)
                            logger.info(f"Found Reddit post: r/{submission.subreddit.display_name} - {submission.title[:50]}...")
                
                except Exception as e:
                    logger.error(f"Error searching Reddit with query '{query}': {str(e)}")
                    continue
            
            logger.info(f"Found {len(all_items)} Reddit mentions")
            return all_items
            
        except Exception as e:
            logger.error(f"Reddit API error: {str(e)}")
            return []
