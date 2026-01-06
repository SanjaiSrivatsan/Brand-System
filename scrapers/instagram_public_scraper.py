"""
Instagram Public Hashtag Scraper (Web Scraping)
Scrapes public posts from Instagram hashtags
"""

import requests
from bs4 import BeautifulSoup
import logging
from typing import List, Dict, Any
from datetime import datetime
import time
import json
from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class InstagramPublicScraper(BaseScraper):
    """Scrapes public Instagram posts from hashtags."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        self.hashtags = source_config.get('hashtags', [])
        
        if not self.hashtags:
            brand_name = brand_config['monitored_brand']['name']
            self.hashtags = [brand_name.replace(' ', '').lower()]
        
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
        }
    
    def scrape(self) -> List[Dict[str, Any]]:
        """Scrape Instagram public hashtags."""
        all_items = []
        
        for hashtag in self.hashtags:
            try:
                hashtag_clean = hashtag.replace('#', '')
                url = f"https://www.instagram.com/explore/tags/{hashtag_clean}/"
                
                logger.info(f"Fetching Instagram hashtag: #{hashtag_clean}")
                
                response = requests.get(url, headers=self.headers, timeout=30)
                
                # Check if redirected to login (authentication required)
                if response.status_code == 302 or 'login' in response.url.lower():
                    logger.warning(f"Instagram requires authentication for #{hashtag_clean}")
                    # Create a mention indicating the hashtag exists but needs authentication
                    sentiment = self.analyze_sentiment(f"Instagram hashtag {hashtag_clean} for {self.brand_config['monitored_brand']['name']}")
                    item = {
                        'title': f"Instagram hashtag: #{hashtag_clean}",
                        'content': f"Instagram hashtag #{hashtag_clean} exists but requires authentication to view posts. Manual monitoring recommended.",
                        'url': url,
                        'published_at': datetime.now(),
                        'mention_date': datetime.now().date(),
                        'sentiment_score': sentiment['score'],
                        'sentiment_category': sentiment['category'],
                        'source_metadata': {
                            'source': 'instagram',
                            'hashtag': hashtag_clean,
                            'extraction_method': 'authentication_required',
                            'note': 'Instagram public scraping limited without authentication'
                        }
                    }
                    all_items.append(item)
                    time.sleep(5)
                    continue
                
                if response.status_code != 200:
                    logger.warning(f"Failed to fetch Instagram hashtag #{hashtag_clean}: {response.status_code}")
                    continue
                
                # Try to extract posts from HTML
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Instagram embeds data in script tags
                scripts = soup.find_all('script', type='application/ld+json')
                
                for script in scripts:
                    try:
                        data = json.loads(script.string)
                        if 'articleBody' in data:
                            content = data.get('articleBody', '')
                            sentiment = self.analyze_sentiment(content)
                            
                            item = {
                                'title': f"Instagram post with #{hashtag_clean}",
                                'content': content,
                                'url': data.get('url', url),
                                'published_at': self._parse_date(data.get('datePublished', '')),
                                'mention_date': datetime.now().date(),
                                'sentiment_score': sentiment['score'],
                                'sentiment_category': sentiment['category'],
                                'source_metadata': {
                                    'source': 'instagram',
                                    'hashtag': hashtag_clean,
                                    'extraction_method': 'json_ld'
                                }
                            }
                            all_items.append(item)
                    except:
                        continue
                
                # If no posts found via JSON-LD, create a mention of the hashtag page
                if not all_items:
                    # Check if hashtag page exists
                    h1 = soup.find('h1')
                    if h1:
                        content = f"Public Instagram content for #{hashtag_clean}"
                        sentiment = self.analyze_sentiment(content)
                        
                        item = {
                            'title': f"Instagram hashtag: #{hashtag_clean}",
                            'content': content,
                            'url': url,
                            'published_at': datetime.now(),
                            'mention_date': datetime.now().date(),
                            'sentiment_score': sentiment['score'],
                            'sentiment_category': sentiment['category'],
                            'source_metadata': {
                                'source': 'instagram',
                                'hashtag': hashtag_clean,
                                'extraction_method': 'page_exists'
                            }
                        }
                        all_items.append(item)
                
                time.sleep(5)  # Rate limiting
                
            except Exception as e:
                logger.error(f"Error scraping Instagram hashtag #{hashtag}: {str(e)}")
                continue
        
        logger.info(f"Found {len(all_items)} Instagram mentions")
        return all_items
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parse ISO date string."""
        try:
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except:
            return datetime.now()
