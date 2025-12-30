"""
Google Custom Search API Scraper.
FREE tier: 100 queries/day
Perfect for searching specific restaurant mentions across the web.

Setup:
1. Get API key: https://developers.google.com/custom-search/v1/introduction
2. Create Custom Search Engine: https://programmablesearchengine.google.com/
3. Add to .env:
   GOOGLE_API_KEY=your_api_key
   GOOGLE_CSE_ID=your_search_engine_id
"""

import requests
from typing import List, Dict, Any
from datetime import datetime
import logging
import os
import time
from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class GoogleSearchScraper(BaseScraper):
    """Scrapes web search results for restaurant mentions using Google Custom Search API."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        self.api_key = os.getenv('GOOGLE_API_KEY', '')
        self.cse_id = os.getenv('GOOGLE_CSE_ID', '')
        self.brand_name = brand_config['monitored_brand']['name']
        
    def scrape(self) -> List[Dict[str, Any]]:
        """Search Google for brand mentions."""
        if not self.api_key or not self.cse_id:
            logger.error("Google Custom Search API not configured")
            logger.info("Configure in .env file:")
            logger.info("  GOOGLE_API_KEY=your_key")
            logger.info("  GOOGLE_CSE_ID=your_cse_id")
            logger.info("Get free API key at: https://developers.google.com/custom-search/v1/introduction")
            return []
        
        all_items = []
        
        # Search queries
        queries = [
            f'"{self.brand_name}" review',
            f'"{self.brand_name}" Chennai',
            f'"{self.brand_name}" rating',
            f'{self.brand_name} food quality',
        ]
        
        for query in queries:
            try:
                logger.info(f"Searching Google: {query}")
                
                url = "https://www.googleapis.com/customsearch/v1"
                params = {
                    'key': self.api_key,
                    'cx': self.cse_id,
                    'q': query,
                    'num': 10  # Results per query
                }
                
                # Retry logic with exponential backoff
                max_retries = 3
                for retry in range(max_retries):
                    try:
                        response = requests.get(url, params=params, timeout=30)
                        response.raise_for_status()
                        data = response.json()
                        break
                    except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
                        if retry < max_retries - 1:
                            wait_time = 2 ** retry
                            logger.warning(f"Timeout/Connection error on attempt {retry + 1}, retrying in {wait_time}s...")
                            time.sleep(wait_time)
                        else:
                            logger.error(f"Failed after {max_retries} attempts: {str(e)}")
                            continue  # Skip this query
                else:
                    continue  # Skip to next query if all retries failed
                
                for item in data.get('items', []):
                    title = item.get('title', '')
                    snippet = item.get('snippet', '')
                    url_link = item.get('link', '')
                    
                    # Check if relevant
                    matched_keywords = self.matches_keywords(f"{title} {snippet}")
                    if matched_keywords:
                        result = {
                            'title': title,
                            'content': snippet,
                            'url': url_link,
                            'author': 'Unknown',
                            'published_at': datetime.utcnow(),
                            'matched_keywords': matched_keywords,
                            'metadata': {
                                'source': 'google_search',
                                'query': query
                            }
                        }
                        
                        normalized = self.normalize_item(result)
                        all_items.append(normalized)
                        logger.info(f"Found mention: {title[:50]}...")
                
            except requests.RequestException as e:
                logger.error(f"Google Search API error: {str(e)}")
            except Exception as e:
                logger.error(f"Error processing search results: {str(e)}")
        
        logger.info(f"Found {len(all_items)} mentions from Google Search")
        return all_items
