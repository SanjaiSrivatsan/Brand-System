"""
YouTube Mentions Scraper using YouTube Data API v3.
FREE tier: 10,000 quota units/day (100 search queries = 100 units each)

Setup:
1. Get API key: https://console.cloud.google.com/apis/credentials
2. Enable YouTube Data API v3
3. Add to .env:
   YOUTUBE_API_KEY=your_api_key
"""

import requests
from typing import List, Dict, Any
from datetime import datetime
import logging
import os
from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class YouTubeScraper(BaseScraper):
    """Scrapes YouTube videos and comments for restaurant mentions."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        self.api_key = os.getenv('YOUTUBE_API_KEY', '')
        self.brand_name = brand_config['monitored_brand']['name']
        self.aliases = brand_config['monitored_brand'].get('aliases', [])
        self.max_results = source_config.get('max_results', 10)
        
    def scrape(self) -> List[Dict[str, Any]]:
        """Search YouTube for brand mentions."""
        if not self.api_key:
            logger.error("YouTube API not configured")
            logger.info("Get free API key at: https://console.cloud.google.com/apis/credentials")
            logger.info("Enable YouTube Data API v3")
            logger.info("Add to .env: YOUTUBE_API_KEY=your_key")
            return []
        
        all_items = []
        
        # Search queries - brand name + common aliases
        search_terms = [self.brand_name] + self.aliases[:3]  # Top 3 aliases
        
        for search_term in search_terms:
            try:
                logger.info(f"Searching YouTube: {search_term}")
                
                # Search for videos
                videos = self._search_videos(search_term)
                all_items.extend(videos)
                
                # Limit API calls to stay within quota
                if len(all_items) >= 20:
                    break
                    
            except Exception as e:
                logger.error(f"Error searching YouTube for '{search_term}': {str(e)}")
        
        logger.info(f"Found {len(all_items)} YouTube mentions")
        return all_items
    
    def _search_videos(self, query: str) -> List[Dict[str, Any]]:
        """Search YouTube videos."""
        try:
            url = "https://www.googleapis.com/youtube/v3/search"
            params = {
                'part': 'snippet',
                'q': query,
                'key': self.api_key,
                'type': 'video',
                'maxResults': self.max_results,
                'order': 'relevance'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            items = []
            for video in data.get('items', []):
                snippet = video.get('snippet', {})
                video_id = video.get('id', {}).get('videoId', '')
                
                title = snippet.get('title', '')
                description = snippet.get('description', '')
                
                # Check if relevant
                matched_keywords = self.matches_keywords(f"{title} {description}")
                if matched_keywords or query.lower() in title.lower():
                    result = {
                        'title': title,
                        'content': description,
                        'url': f'https://www.youtube.com/watch?v={video_id}',
                        'author': snippet.get('channelTitle', 'Unknown'),
                        'published_at': self._parse_youtube_date(snippet.get('publishedAt')),
                        'matched_keywords': matched_keywords or [query],
                        'metadata': {
                            'platform': 'youtube',
                            'video_id': video_id,
                            'channel': snippet.get('channelTitle', ''),
                            'thumbnail': snippet.get('thumbnails', {}).get('default', {}).get('url', '')
                        }
                    }
                    
                    normalized = self.normalize_item(result)
                    items.append(normalized)
                    # Safe logging - encode to ASCII to avoid Windows console errors
                    safe_title = title[:50].encode('ascii', 'replace').decode('ascii')
                    logger.info(f"Found video: {safe_title}...")
            
            return items
            
        except requests.RequestException as e:
            logger.error(f"YouTube API request error: {str(e)}")
            return []
    
    def _parse_youtube_date(self, date_str: str) -> datetime:
        """Parse YouTube ISO date format."""
        try:
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except:
            return datetime.utcnow()
