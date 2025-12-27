"""
RSS Feed Scraper using feedparser.
Monitors RSS feeds for brand mentions.
"""

import feedparser
from typing import List, Dict, Any
from datetime import datetime
import logging
from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class RSSFeedScraper(BaseScraper):
    """Scrapes RSS feeds for brand mentions."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        self.feeds = source_config.get('feeds', [])
    
    def scrape(self) -> List[Dict[str, Any]]:
        """Scrape all configured RSS feeds."""
        all_items = []
        
        for feed_config in self.feeds:
            feed_url = feed_config.get('url')
            feed_name = feed_config.get('name', feed_url)
            
            logger.info(f"Fetching RSS feed: {feed_name}")
            
            try:
                feed = feedparser.parse(feed_url)
                
                if feed.bozo:
                    logger.warning(f"RSS feed {feed_name} has parsing issues: {feed.bozo_exception}")
                
                if not feed.entries:
                    logger.warning(f"RSS feed {feed_name} returned 0 entries. Feed status: {feed.get('status', 'unknown')}")
                    if hasattr(feed, 'headers'):
                        logger.debug(f"Feed headers: {feed.headers}")
                    continue
                
                for entry in feed.entries:
                    # Build searchable text
                    title = entry.get('title', '')
                    summary = entry.get('summary', entry.get('description', ''))
                    search_text = f"{title} {summary}"
                    
                    # Check for keyword matches
                    matched_keywords = self.matches_keywords(search_text)
                    
                    if matched_keywords:
                        item = {
                            'title': title,
                            'content': summary,
                            'url': entry.get('link', ''),
                            'author': entry.get('author', 'Unknown'),
                            'published_at': self._parse_date(entry),
                            'matched_keywords': matched_keywords,
                            'metadata': {
                                'feed_name': feed_name,
                                'feed_url': feed_url,
                                'category': feed_config.get('category', 'general')
                            }
                        }
                        
                        normalized = self.normalize_item(item)
                        all_items.append(normalized)
                        logger.debug(f"Match found: {title[:50]}...")
                
                logger.info(f"Processed {len(feed.entries)} entries from {feed_name}, "
                           f"found {len([i for i in all_items if i['source_metadata']['feed_name'] == feed_name])} matches")
                
            except Exception as e:
                logger.error(f"Error fetching RSS feed {feed_name}: {str(e)}")
                continue
        
        return all_items
    
    def _parse_date(self, entry: Dict[str, Any]) -> datetime:
        """Parse publication date from RSS entry."""
        # Try different date fields
        date_fields = ['published_parsed', 'updated_parsed', 'created_parsed']
        
        for field in date_fields:
            if field in entry and entry[field]:
                try:
                    time_tuple = entry[field]
                    return datetime(*time_tuple[:6])
                except:
                    continue
        
        # Fallback to current time
        return datetime.utcnow()