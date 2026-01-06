"""
Google Custom Search API Scraper (100 searches/day free)
Uses Google Custom Search Engine to find brand mentions

Setup:
1. Enable Custom Search API: https://console.cloud.google.com/apis/library
2. Create Search Engine: https://programmablesearchengine.google.com/
3. Add to .env:
   GOOGLE_CSE_API_KEY=your_api_key
   GOOGLE_CSE_ID=your_search_engine_id
"""

import requests
import logging
import os
from typing import List, Dict, Any
from datetime import datetime
from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class GoogleCSEScraper(BaseScraper):
    """Scrapes web search results using Google Custom Search API."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        self.api_key = os.getenv('GOOGLE_CSE_API_KEY', '')
        self.search_engine_id = os.getenv('GOOGLE_CSE_ID', '')
        self.brand_name = brand_config['monitored_brand']['name']
        self.base_url = "https://www.googleapis.com/customsearch/v1"
    
    def scrape(self) -> List[Dict[str, Any]]:
        """Search Google using Custom Search API for brand mentions."""
        if not self.api_key or not self.search_engine_id:
            logger.error("Google Custom Search API not configured")
            logger.info("Configure in .env file:")
            logger.info("  GOOGLE_CSE_API_KEY=your_key")
            logger.info("  GOOGLE_CSE_ID=your_search_engine_id")
            logger.info("Setup guide: https://developers.google.com/custom-search/v1/overview")
            return []
        
        all_items = []
        
        # Search queries
        queries = [
            f'"{self.brand_name}" review',
            f'"{self.brand_name}" Chennai restaurant',
            f'"{self.brand_name}" rating feedback',
            f'{self.brand_name} food quality',
            f'{self.brand_name} T Nagar'
        ]
        
        for query in queries:
            try:
                logger.info(f"Searching Google CSE: {query}")
                
                params = {
                    'key': self.api_key,
                    'cx': self.search_engine_id,
                    'q': query,
                    'num': 10,  # Results per query (max 10)
                    'gl': 'in',  # Country: India
                    'lr': 'lang_en',  # Language: English
                }
                
                response = requests.get(self.base_url, params=params, timeout=10)
                response.raise_for_status()
                data = response.json()
                
                # Check for API quota exceeded
                if 'error' in data:
                    logger.error(f"Google CSE API error: {data['error'].get('message')}")
                    if 'quota' in str(data['error'].get('message', '')).lower():
                        logger.warning("Daily quota (100 searches) may be exceeded")
                    continue
                
                # Process search results
                for item in data.get('items', []):
                    title = item.get('title', '')
                    snippet = item.get('snippet', '')
                    url = item.get('link', '')
                    
                    # Check if relevant
                    matched_keywords = self.matches_keywords(f"{title} {snippet}")
                    if matched_keywords:
                        # Get sentiment
                        sentiment = self.analyze_sentiment(snippet)
                        
                        result = {
                            'title': title,
                            'content': snippet,
                            'url': url,
                            'author': item.get('displayLink', 'Unknown'),
                            'published_at': datetime.utcnow(),
                            'mention_date': datetime.utcnow().date(),
                            'sentiment_score': sentiment['score'],
                            'sentiment_category': sentiment['category'],
                            'matched_keywords': matched_keywords,
                            'source_metadata': {
                                'source': 'google_cse',
                                'query': query,
                                'domain': item.get('displayLink', ''),
                                'search_type': 'web'
                            }
                        }
                        
                        all_items.append(result)
                        logger.info(f"Found mention: {title[:50]}...")
                
                # Log search info
                search_info = data.get('searchInformation', {})
                total_results = search_info.get('totalResults', 0)
                logger.info(f"Query '{query}' found {total_results} total results")
                
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 429:
                    logger.error("Google CSE API rate limit exceeded (100/day)")
                else:
                    logger.error(f"HTTP error for query '{query}': {str(e)}")
                continue
            except Exception as e:
                logger.error(f"Error searching Google CSE with query '{query}': {str(e)}")
                continue
        
        logger.info(f"Found {len(all_items)} mentions from Google Custom Search")
        return all_items
