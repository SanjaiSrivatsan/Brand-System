"""
SerpApi Scraper - Uses SerpApi for Google Search results.
Provides comprehensive search results with rich metadata.
"""

from serpapi import GoogleSearch
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import time
import os
from .base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class SerpApiScraper(BaseScraper):
    """Scraper using SerpApi for Google Search results."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        """
        Initialize SerpApi scraper.
        
        Args:
            source_config: Source configuration dictionary
            brand_config: Configuration dictionary with brand and keyword info
        """
        super().__init__(source_config, brand_config)
        
        self.api_key = os.getenv('SERPAPI_API_KEY')
        if not self.api_key:
            raise ValueError("SERPAPI_API_KEY not found in environment variables")
        
        self.base_url = "https://serpapi.com/search"
        self.results_per_query = 10
    
    def scrape(self) -> List[Dict[str, Any]]:
        """
        Scrape mentions using SerpApi.
        
        Returns:
            List of mention dictionaries
        """
        all_mentions = []
        brand_name = self.brand_config['monitored_brand']['name']
        
        # Search queries
        queries = [
            f'"{brand_name}" review',
            f'"{brand_name}" Chennai restaurant',
            f'"{brand_name}" rating feedback',
            f'{brand_name} food quality service',
            f'{brand_name} T Nagar restaurant',
        ]
        
        for query in queries:
            try:
                logger.info(f"Searching via SerpApi: {query}")
                results = self._search_serpapi(query)
                
                if results:
                    mentions = self._parse_results(results, query)
                    all_mentions.extend(mentions)
                    
                time.sleep(1)  # Rate limiting
                
            except Exception as e:
                logger.error(f"Error searching SerpApi for '{query}': {str(e)}")
                continue
        
        logger.info(f"Found {len(all_mentions)} mentions from SerpApi")
        return all_mentions
    
    def _search_serpapi(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Execute search via SerpApi using official package.
        
        Args:
            query: Search query string
            
        Returns:
            API response dictionary or None
        """
        params = {
            'q': query,
            'engine': 'google',
            'num': self.results_per_query,
            'location': 'Chennai, Tamil Nadu, India',
            'gl': 'in',  # India
            'hl': 'en',
            'google_domain': 'google.co.in',
            'api_key': self.api_key
        }
        
        try:
            search = GoogleSearch(params)
            results = search.get_dict()
            return results
        except Exception as e:
            logger.error(f"SerpApi request failed: {str(e)}")
            return None
    
    def _parse_results(self, data: Dict[str, Any], query: str) -> List[Dict[str, Any]]:
        """
        Parse SerpApi response into mentions.
        
        Args:
            data: API response data
            query: Original search query
            
        Returns:
            List of mention dictionaries
        """
        mentions = []
        timestamp = datetime.now()
        
        # Parse organic results
        organic_results = data.get('organic_results', [])
        for idx, result in enumerate(organic_results, 1):
            try:
                mention = {
                    'source': 'SerpApi',
                    'title': result.get('title', '')[:500],
                    'content': result.get('snippet', '')[:2000],
                    'url': result.get('link', ''),
                    'published_date': timestamp,
                    'scraped_date': timestamp,
                    'sentiment_score': 0.0,
                    'metadata': {
                        'query': query,
                        'position': result.get('position', idx),
                        'displayed_link': result.get('displayed_link', ''),
                        'cached_page_link': result.get('cached_page_link', ''),
                        'rich_snippet': result.get('rich_snippet', {}),
                        'sitelinks': result.get('sitelinks', [])
                    }
                }
                
                if mention['title'] and mention['url']:
                    mentions.append(mention)
                    logger.info(f"Found mention: {mention['title'][:50]}... (Position: {mention['metadata']['position']})")
                    
            except Exception as e:
                logger.error(f"Error parsing organic result: {str(e)}")
                continue
        
        # Parse knowledge graph
        if 'knowledge_graph' in data:
            kg = data['knowledge_graph']
            mention = {
                'source': 'SerpApi',
                'title': f"Knowledge Graph: {kg.get('title', '')}",
                'content': kg.get('description', '')[:2000],
                'url': kg.get('website', ''),
                'published_date': timestamp,
                'scraped_date': timestamp,
                'sentiment_score': 0.0,
                'metadata': {
                    'query': query,
                    'type': 'knowledge_graph',
                    'rating': kg.get('rating', ''),
                    'reviews': kg.get('reviews', ''),
                    'type_info': kg.get('type', '')
                }
            }
            if mention['url']:
                mentions.append(mention)
                logger.info(f"Found Knowledge Graph: {kg.get('title', '')}")
        
        # Parse People Also Ask
        if 'related_questions' in data:
            for question in data['related_questions']:
                mention = {
                    'source': 'SerpApi',
                    'title': f"PAA: {question.get('question', '')}",
                    'content': question.get('snippet', '')[:2000],
                    'url': question.get('link', ''),
                    'published_date': timestamp,
                    'scraped_date': timestamp,
                    'sentiment_score': 0.0,
                    'metadata': {
                        'query': query,
                        'type': 'people_also_ask',
                        'title': question.get('title', ''),
                        'displayed_link': question.get('displayed_link', '')
                    }
                }
                if mention['url']:
                    mentions.append(mention)
                    logger.info(f"Found PAA: {question.get('question', '')[:50]}...")
        
        # Parse local results
        if 'local_results' in data:
            local_results = data['local_results']
            # Handle both dict and list of dicts
            if isinstance(local_results, dict):
                local_results = local_results.get('places', [])
            
            for local in local_results:
                # Skip if not a dictionary
                if not isinstance(local, dict):
                    continue
                    
                mention = {
                    'source': 'SerpApi',
                    'title': f"Local: {local.get('title', '')}",
                    'content': local.get('description', '')[:2000],
                    'url': local.get('link', ''),
                    'published_date': timestamp,
                    'scraped_date': timestamp,
                    'sentiment_score': 0.0,
                    'metadata': {
                        'query': query,
                        'type': 'local_result',
                        'rating': local.get('rating', ''),
                        'reviews': local.get('reviews', ''),
                        'address': local.get('address', ''),
                        'phone': local.get('phone', '')
                    }
                }
                if mention['title']:
                    mentions.append(mention)
                    logger.info(f"Found local result: {local.get('title', '')}")
        
        return mentions
