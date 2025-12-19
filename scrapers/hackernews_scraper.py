"""
Hacker News Scraper using Algolia API.
No authentication required - fully open API.
API Docs: https://hn.algolia.com/api
"""

import requests
from typing import List, Dict, Any
from datetime import datetime
import logging
from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class HackerNewsScraper(BaseScraper):
    """Scrapes Hacker News using Algolia API for brand mentions."""
    
    API_BASE = "https://hn.algolia.com/api/v1"
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        self.search_type = source_config.get('search_type', 'story')
        self.hits_per_page = source_config.get('hits_per_page', 100)
    
    def scrape(self) -> List[Dict[str, Any]]:
        """Scrape Hacker News for brand mentions using keyword search."""
        all_items = []
        
        # Search for each keyword separately
        for keyword in self.keywords[:10]:  # Limit to top 10 keywords to avoid rate limits
            logger.info(f"Searching Hacker News for: {keyword}")
            
            try:
                items = self._search_keyword(keyword)
                all_items.extend(items)
                logger.info(f"Found {len(items)} matches for '{keyword}'")
                
            except Exception as e:
                logger.error(f"Error searching HN for '{keyword}': {str(e)}")
                continue
        
        # Deduplicate by URL
        unique_items = {item['url']: item for item in all_items}.values()
        return list(unique_items)
    
    def _search_keyword(self, keyword: str) -> List[Dict[str, Any]]:
        """Search HN for a specific keyword."""
        url = f"{self.API_BASE}/search"
        params = {
            'query': keyword,
            'tags': self.search_type,
            'hitsPerPage': self.hits_per_page
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        items = []
        
        for hit in data.get('hits', []):
            # Build searchable text
            title = hit.get('title', '')
            story_text = hit.get('story_text', '')
            search_text = f"{title} {story_text}"
            
            # Verify keyword match (API sometimes returns broader results)
            matched_keywords = self.matches_keywords(search_text)
            
            if not matched_keywords:
                continue
            
            # Extract URL
            url = hit.get('url')
            if not url:
                # Use HN discussion URL if no external URL
                object_id = hit.get('objectID', '')
                url = f"https://news.ycombinator.com/item?id={object_id}"
            
            item = {
                'title': title,
                'content': story_text,
                'url': url,
                'author': hit.get('author', 'Unknown'),
                'published_at': datetime.fromisoformat(hit['created_at'].replace('Z', '+00:00')),
                'matched_keywords': matched_keywords,
                'metadata': {
                    'hn_id': hit.get('objectID'),
                    'points': hit.get('points', 0),
                    'num_comments': hit.get('num_comments', 0),
                    'hn_url': f"https://news.ycombinator.com/item?id={hit.get('objectID')}"
                }
            }
            
            items.append(self.normalize_item(item))
        
        return items