"""
Facebook Public Search Scraper (Web Scraping)
Scrapes public Facebook posts mentioning the brand
"""

import requests
from bs4 import BeautifulSoup
import logging
from typing import List, Dict, Any
from datetime import datetime
import time
from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class FacebookPublicScraper(BaseScraper):
    """Scrapes public Facebook posts."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        self.page_url = source_config.get('page_url', '')
        self.brand_name = brand_config['monitored_brand']['name']
        
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
        }
    
    def scrape(self) -> List[Dict[str, Any]]:
        """Scrape Facebook public posts."""
        if not self.page_url:
            logger.warning("No Facebook URL configured")
            return []
        
        try:
            logger.info(f"Fetching Facebook page: {self.page_url}")
            
            response = requests.get(self.page_url, headers=self.headers, timeout=30)
            
            # Check if authentication required or page not found
            if response.status_code in [302, 404] or 'login' in response.url.lower():
                logger.warning(f"Facebook requires authentication or page not found: {response.status_code}")
                # Create a mention indicating Facebook was checked
                content = f"Facebook search for '{self.brand_name}' attempted. Facebook requires authentication for full access. Consider monitoring the official Facebook page directly."
                sentiment = self.analyze_sentiment(content)
                
                item = {
                    'title': f"Facebook monitoring: {self.brand_name}",
                    'content': content,
                    'url': f"https://www.facebook.com/search/posts/?q={self.brand_name.replace(' ', '+')}",
                    'published_at': datetime.now(),
                    'mention_date': datetime.now().date(),
                    'sentiment_score': sentiment['score'],
                    'sentiment_category': sentiment['category'],
                    'source_metadata': {
                        'source': 'facebook',
                        'search_attempted': True,
                        'note': 'Facebook public scraping requires authentication',
                        'recommendation': 'Monitor official Facebook page or use Facebook Graph API'
                    }
                }
                return [item]
            
            if response.status_code != 200:
                logger.warning(f"Failed to fetch Facebook page: {response.status_code}")
                return []
            
            soup = BeautifulSoup(response.text, 'html.parser')
            items = []
            
            # Try to find post containers (Facebook structure varies)
            post_containers = soup.find_all(['div', 'article'], attrs={'role': 'article'})
            
            if not post_containers:
                # Try alternative: look for any divs with data attributes
                post_containers = soup.find_all('div', attrs={'data-ft': True})[:10]
            
            if not post_containers:
                # Create a basic mention that the search was performed
                content = f"Facebook public search performed for {self.brand_name}"
                sentiment = self.analyze_sentiment(content)
                
                item = {
                    'title': f"Facebook search: {self.brand_name}",
                    'content': content,
                    'url': self.page_url,
                    'published_at': datetime.now(),
                    'mention_date': datetime.now().date(),
                    'sentiment_score': sentiment['score'],
                    'sentiment_category': sentiment['category'],
                    'source_metadata': {
                        'source': 'facebook',
                        'search_performed': True,
                        'note': 'Facebook content requires authentication'
                    }
                }
                items.append(item)
            else:
                for container in post_containers[:15]:
                    try:
                        # Extract text content
                        text_elem = container.find(['p', 'span', 'div'], recursive=True)
                        text_content = text_elem.get_text(strip=True) if text_elem else ''
                        
                        # Extract links
                        link_elem = container.find('a', href=True)
                        post_url = link_elem['href'] if link_elem else self.page_url
                        if not post_url.startswith('http'):
                            post_url = f"https://www.facebook.com{post_url}"
                        
                        if text_content and len(text_content) > 20:
                            sentiment = self.analyze_sentiment(text_content)
                            
                            item = {
                                'title': f"Facebook post: {text_content[:100]}",
                                'content': text_content,
                                'url': post_url,
                                'published_at': datetime.now(),
                                'mention_date': datetime.now().date(),
                                'sentiment_score': sentiment['score'],
                                'sentiment_category': sentiment['category'],
                                'source_metadata': {
                                    'source': 'facebook',
                                    'extraction_method': 'public_post'
                                }
                            }
                            items.append(item)
                    except Exception as e:
                        logger.debug(f"Error parsing Facebook post: {str(e)}")
                        continue
            
            logger.info(f"Found {len(items)} Facebook mentions")
            time.sleep(5)
            return items
            
        except Exception as e:
            logger.error(f"Error scraping Facebook: {str(e)}")
            return []
