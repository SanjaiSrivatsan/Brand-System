"""
TripAdvisor Reviews Scraper (Web Scraping)
Scrapes public reviews from TripAdvisor without API
"""

import requests
from bs4 import BeautifulSoup
import logging
from typing import List, Dict, Any
from datetime import datetime
import time
from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class TripAdvisorScraper(BaseScraper):
    """Scrapes public reviews from TripAdvisor."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        self.restaurant_url = source_config.get('restaurant_url', '')
        self.rate_limit = source_config.get('rate_limit', 10)
        
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5'
        }
    
    def scrape(self) -> List[Dict[str, Any]]:
        """Scrape TripAdvisor search results."""
        if not self.restaurant_url:
            logger.warning("No TripAdvisor URL configured")
            return []
        
        try:
            logger.info(f"Fetching TripAdvisor page: {self.restaurant_url}")
            
            response = requests.get(
                self.restaurant_url,
                headers=self.headers,
                timeout=30
            )
            
            if response.status_code != 200:
                logger.error(f"Failed to fetch TripAdvisor page: {response.status_code}")
                return []
            
            soup = BeautifulSoup(response.text, 'html.parser')
            items = []
            
            # Look for search results or listings
            result_containers = soup.find_all(['div', 'article'], class_=lambda x: x and ('result' in x.lower() or 'listing' in x.lower()))
            
            if not result_containers:
                # Try alternative selectors
                result_containers = soup.find_all('div', attrs={'data-test': True})
            
            for container in result_containers[:15]:
                try:
                    # Extract title
                    title_elem = container.find(['h2', 'h3', 'a'])
                    title = title_elem.get_text(strip=True) if title_elem else ''
                    
                    # Extract description/snippet
                    desc_elem = container.find(['p', 'div'], class_=lambda x: x and ('desc' in x.lower() or 'snippet' in x.lower()))
                    description = desc_elem.get_text(strip=True) if desc_elem else ''
                    
                    # Extract URL
                    link_elem = container.find('a', href=True)
                    url = f"https://www.tripadvisor.in{link_elem['href']}" if link_elem else self.restaurant_url
                    
                    # Extract rating
                    rating_elem = container.find(['span', 'div'], class_=lambda x: x and 'rating' in x.lower())
                    rating_text = rating_elem.get_text(strip=True) if rating_elem else ''
                    
                    if title or description:
                        item = {
                            'title': title or 'TripAdvisor Listing',
                            'content': description or title,
                            'url': url,
                            'rating': self._extract_rating(rating_text),
                            'published_at': datetime.now(),
                            'mention_date': datetime.now().date(),
                            'source_metadata': {
                                'source': 'tripadvisor',
                                'rating_text': rating_text
                            }
                        }
                        
                        item.update(self.analyze_sentiment(item['title'], item['content']))
                        items.append(item)
                        
                except Exception as e:
                    logger.debug(f"Error parsing TripAdvisor container: {str(e)}")
                    continue
            
            logger.info(f"Scraped {len(items)} items from TripAdvisor")
            time.sleep(self.rate_limit)
            return items
            
        except Exception as e:
            logger.error(f"Error scraping TripAdvisor: {str(e)}")
            return []
    
    def _extract_rating(self, rating_text: str) -> float:
        """Extract numeric rating from text."""
        try:
            import re
            match = re.search(r'(\d+\.?\d*)', rating_text)
            if match:
                return float(match.group(1))
        except:
            pass
        return None
