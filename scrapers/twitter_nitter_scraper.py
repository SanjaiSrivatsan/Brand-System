"""
Twitter/X Public Search via Nitter (FREE RSS)
Scrapes public tweets mentioning the brand using Nitter instances
"""

import feedparser
import logging
from typing import List, Dict, Any
from datetime import datetime
import time
from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class TwitterNitterScraper(BaseScraper):
    """Scrapes Twitter/X mentions using Nitter RSS feeds."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        self.nitter_instance = source_config.get('nitter_instance', 'https://nitter.net')
        self.search_terms = source_config.get('search_terms', [])
        
        if not self.search_terms:
            brand_name = brand_config['monitored_brand']['name']
            self.search_terms = [brand_name, brand_name.replace(' ', '')]
    
    def scrape(self) -> List[Dict[str, Any]]:
        """Scrape Twitter mentions via Nitter RSS."""
        all_items = []
        
        for search_term in self.search_terms:
            try:
                # Construct Nitter RSS search URL
                rss_url = f"{self.nitter_instance}/search/rss?f=tweets&q={search_term.replace(' ', '%20')}"
                logger.info(f"Fetching Nitter RSS: {rss_url}")
                
                feed = feedparser.parse(rss_url)
                
                for entry in feed.entries[:20]:
                    try:
                        item = {
                            'title': f"Tweet: {entry.get('title', '')[:100]}",
                            'content': entry.get('summary', entry.get('description', '')),
                            'url': entry.get('link', ''),
                            'author': entry.get('author', 'Unknown'),
                            'published_at': self._parse_date(entry.get('published', '')),
                            'mention_date': datetime.now().date(),
                            'source_metadata': {
                                'source': 'twitter',
                                'via': 'nitter',
                                'search_term': search_term
                            }
                        }
                        
                        # Add sentiment analysis
                        item.update(self.analyze_sentiment(
                            item['title'],
                            item['content']
                        ))
                        
                        all_items.append(item)
                        
                    except Exception as e:
                        logger.debug(f"Error parsing RSS entry: {str(e)}")
                        continue
                
                time.sleep(2)  # Rate limiting
                
            except Exception as e:
                logger.error(f"Error fetching Nitter RSS for '{search_term}': {str(e)}")
                logger.info("Note: Nitter instances may be unreliable or blocked")
                continue
        
        logger.info(f"Found {len(all_items)} tweets via Nitter")
        return all_items
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parse date from RSS feed."""
        try:
            from dateutil import parser
            return parser.parse(date_str)
        except:
            return datetime.now()
