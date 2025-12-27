"""
NewsAPI Scraper - Free tier for news articles.
FREE tier: 100 requests/day, 1 month history
Perfect for tracking news mentions of restaurants.

Setup:
1. Get free API key: https://newsapi.org/register
2. Add to .env:
   NEWS_API_KEY=your_api_key
"""

import requests
from typing import List, Dict, Any
from datetime import datetime, timedelta
import logging
import os
from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class NewsAPIScraper(BaseScraper):
    """Scrapes news articles for restaurant mentions using NewsAPI."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        self.api_key = os.getenv('NEWS_API_KEY', '')
        self.brand_name = brand_config['monitored_brand']['name']
        self.location = source_config.get('location', 'Chennai India')
        
    def scrape(self) -> List[Dict[str, Any]]:
        """Search news for brand mentions."""
        if not self.api_key:
            logger.error("NewsAPI not configured")
            logger.info("Get free API key at: https://newsapi.org/register")
            logger.info("Add to .env: NEWS_API_KEY=your_key")
            return []
        
        all_items = []
        
        try:
            # Search last 7 days
            from_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
            
            logger.info(f"Searching NewsAPI for: {self.brand_name}")
            
            url = "https://newsapi.org/v2/everything"
            params = {
                'apiKey': self.api_key,
                'q': f'"{self.brand_name}" OR "{self.location} restaurant"',
                'language': 'en',
                'sortBy': 'publishedAt',
                'from': from_date,
                'pageSize': 20
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            for article in data.get('articles', []):
                title = article.get('title', '')
                description = article.get('description', '')
                content = article.get('content', '')
                
                # Combine text for keyword matching
                full_text = f"{title} {description} {content}"
                matched_keywords = self.matches_keywords(full_text)
                
                if matched_keywords:
                    result = {
                        'title': title,
                        'content': description or content[:500],
                        'url': article.get('url', ''),
                        'author': article.get('author', 'Unknown'),
                        'published_at': self._parse_date(article.get('publishedAt')),
                        'matched_keywords': matched_keywords,
                        'metadata': {
                            'source': 'newsapi',
                            'source_name': article.get('source', {}).get('name', 'Unknown')
                        }
                    }
                    
                    normalized = self.normalize_item(result)
                    all_items.append(normalized)
                    logger.info(f"Found article: {title[:50]}...")
            
            logger.info(f"Found {len(all_items)} news articles")
            
        except requests.RequestException as e:
            logger.error(f"NewsAPI error: {str(e)}")
        except Exception as e:
            logger.error(f"Error processing news articles: {str(e)}")
        
        return all_items
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parse ISO date from NewsAPI."""
        try:
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except:
            return datetime.utcnow()
