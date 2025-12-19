"""
Reddit Scraper using PRAW (Python Reddit API Wrapper).
Monitors subreddits for brand mentions.

NOTE: Requires free Reddit API credentials:
1. Go to https://www.reddit.com/prefs/apps
2. Create an app (script type)
3. Set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET env vars
"""

import os
from typing import List, Dict, Any
from datetime import datetime
import logging
from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)

try:
    import praw
    PRAW_AVAILABLE = True
except ImportError:
    PRAW_AVAILABLE = False
    logger.warning("PRAW not installed. Install with: pip install praw")


class RedditScraper(BaseScraper):
    """Scrapes Reddit using PRAW for brand mentions."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        
        if not PRAW_AVAILABLE:
            self.enabled = False
            logger.warning("Reddit scraper disabled: PRAW not available")
            return
        
        self.subreddits = source_config.get('subreddits', [])
        self.limit = source_config.get('limit', 100)
        
        # Initialize PRAW client
        credentials = source_config.get('credentials', {})
        client_id = os.getenv('REDDIT_CLIENT_ID', credentials.get('client_id', ''))
        client_secret = os.getenv('REDDIT_CLIENT_SECRET', credentials.get('client_secret', ''))
        user_agent = credentials.get('user_agent', 'brand_intelligence_bot/1.0')
        
        if not client_id or not client_secret:
            self.enabled = False
            logger.warning("Reddit scraper disabled: Missing API credentials")
            logger.info("Set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET environment variables")
            return
        
        try:
            self.reddit = praw.Reddit(
                client_id=client_id,
                client_secret=client_secret,
                user_agent=user_agent
            )
            # Test connection
            self.reddit.user.me()
            logger.info("Reddit API authenticated successfully")
        except Exception as e:
            self.enabled = False
            logger.error(f"Reddit authentication failed: {str(e)}")
    
    def scrape(self) -> List[Dict[str, Any]]:
        """Scrape configured subreddits for brand mentions."""
        if not self.enabled:
            return []
        
        all_items = []
        
        for subreddit_name in self.subreddits:
            logger.info(f"Scraping r/{subreddit_name}")
            
            try:
                subreddit = self.reddit.subreddit(subreddit_name)
                
                # Get hot posts
                for submission in subreddit.hot(limit=self.limit):
                    # Build searchable text
                    title = submission.title or ''
                    selftext = submission.selftext or ''
                    search_text = f"{title} {selftext}"
                    
                    # Check for keyword matches
                    matched_keywords = self.matches_keywords(search_text)
                    
                    if matched_keywords:
                        item = {
                            'title': title,
                            'content': selftext,
                            'url': f"https://reddit.com{submission.permalink}",
                            'author': str(submission.author) if submission.author else 'Unknown',
                            'published_at': datetime.fromtimestamp(submission.created_utc),
                            'matched_keywords': matched_keywords,
                            'metadata': {
                                'subreddit': subreddit_name,
                                'score': submission.score,
                                'num_comments': submission.num_comments,
                                'post_id': submission.id
                            }
                        }
                        
                        normalized = self.normalize_item(item)
                        all_items.append(normalized)
                        logger.debug(f"Match found: {title[:50]}...")
                
                logger.info(f"Processed r/{subreddit_name}: "
                           f"{len([i for i in all_items if i['source_metadata'].get('subreddit') == subreddit_name])} matches")
                
            except Exception as e:
                logger.error(f"Error scraping r/{subreddit_name}: {str(e)}")
                continue
        
        return all_items