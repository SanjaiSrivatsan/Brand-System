"""
SearchAPI.io Scraper
Professional Search API with real-time Google Search results
100 free searches/month, then paid plans

Setup:
1. Get API key: https://www.searchapi.io/
2. Add to .env: SEARCHAPI_API_KEY=your_api_key

Advantages:
- Real-time Google Search results
- 100 free searches/month
- Comprehensive result data (organic, ads, knowledge panel, local)
- Good response structure
- Supports multiple search engines (Google, Bing, etc.)
- No rate limiting on free tier
- Detailed metadata

Disadvantages:
- Lower free tier limit (100 vs 2,500 for Serper)
- Paid plans required for volume
- API can be slower than Serper
- More complex response structure
"""

import requests
from typing import List, Dict, Any
from datetime import datetime
import logging
import os
from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class SearchAPIScraper(BaseScraper):
    """Scrapes web search results using SearchAPI.io."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        self.api_key = os.getenv('SEARCHAPI_API_KEY', '')
        self.brand_name = brand_config['monitored_brand']['name']
        self.base_url = "https://www.searchapi.io/api/v1/search"
        
    def scrape(self) -> List[Dict[str, Any]]:
        """Search Google using SearchAPI for brand mentions."""
        if not self.api_key:
            logger.error("SearchAPI not configured")
            logger.info("Configure in .env file: SEARCHAPI_API_KEY=your_key")
            logger.info("Get free API key at: https://www.searchapi.io/")
            return []
        
        all_items = []
        
        # Search queries
        queries = [
            f'"{self.brand_name}" review',
            f'"{self.brand_name}" Chennai restaurant',
            f'"{self.brand_name}" rating feedback',
            f'{self.brand_name} food quality service',
            f'{self.brand_name} T Nagar vegetarian',
        ]
        
        for query in queries:
            try:
                logger.info(f"Searching via SearchAPI: {query}")
                
                params = {
                    'api_key': self.api_key,
                    'engine': 'google',
                    'q': query,
                    'num': 10,
                    'gl': 'in',  # Country: India
                    'hl': 'en'   # Language: English
                }
                
                response = requests.get(
                    self.base_url,
                    params=params,
                    timeout=15
                )
                response.raise_for_status()
                data = response.json()
                
                # Process organic results
                for item in data.get('organic_results', []):
                    title = item.get('title', '')
                    snippet = item.get('snippet', '')
                    url_link = item.get('link', '')
                    position = item.get('position', 0)
                    
                    # Check if relevant
                    matched_keywords = self.matches_keywords(f"{title} {snippet}")
                    if matched_keywords:
                        result = {
                            'title': title,
                            'content': snippet,
                            'url': url_link,
                            'author': item.get('displayed_link', 'Unknown'),
                            'published_at': datetime.utcnow(),
                            'matched_keywords': matched_keywords,
                            'metadata': {
                                'source': 'searchapi',
                                'query': query,
                                'position': position,
                                'search_type': 'web'
                            }
                        }
                        
                        normalized = self.normalize_item(result)
                        all_items.append(normalized)
                        logger.info(f"Found mention: {title[:50]}... (Position: {position})")
                
                # Process knowledge graph if available
                if 'knowledge_graph' in data:
                    kg = data['knowledge_graph']
                    if kg.get('title') and self.brand_name.lower() in kg.get('title', '').lower():
                        result = {
                            'title': f"Knowledge Graph: {kg.get('title')}",
                            'content': kg.get('description', ''),
                            'url': kg.get('website', ''),
                            'author': 'Google Knowledge Graph',
                            'published_at': datetime.utcnow(),
                            'matched_keywords': [self.brand_name],
                            'metadata': {
                                'source': 'searchapi',
                                'query': query,
                                'type': 'knowledge_graph',
                                'rating': kg.get('rating', {}).get('rating', None),
                                'reviews': kg.get('rating', {}).get('reviews', None),
                                'address': kg.get('address', None)
                            }
                        }
                        all_items.append(self.normalize_item(result))
                        logger.info("Found Knowledge Graph entry")
                
                # Process related questions
                for rq in data.get('related_questions', []):
                    question = rq.get('question', '')
                    answer = rq.get('answer', '')
                    
                    if self.matches_keywords(f"{question} {answer}"):
                        result = {
                            'title': f"Related Question: {question}",
                            'content': answer,
                            'url': rq.get('source', {}).get('link', ''),
                            'author': rq.get('source', {}).get('title', 'Unknown'),
                            'published_at': datetime.utcnow(),
                            'matched_keywords': [self.brand_name],
                            'metadata': {
                                'source': 'searchapi',
                                'query': query,
                                'type': 'related_question'
                            }
                        }
                        all_items.append(self.normalize_item(result))
                        logger.info(f"Found related question: {question[:50]}...")
                
                # Process local results (if available)
                for local in data.get('local_results', []):
                    title = local.get('title', '')
                    if self.brand_name.lower() in title.lower():
                        result = {
                            'title': f"Local Result: {title}",
                            'content': local.get('description', ''),
                            'url': local.get('link', ''),
                            'author': 'Google Local',
                            'published_at': datetime.utcnow(),
                            'matched_keywords': [self.brand_name],
                            'metadata': {
                                'source': 'searchapi',
                                'query': query,
                                'type': 'local_result',
                                'rating': local.get('rating', None),
                                'reviews': local.get('reviews', None),
                                'address': local.get('address', None),
                                'phone': local.get('phone', None)
                            }
                        }
                        all_items.append(self.normalize_item(result))
                        logger.info(f"Found local result: {title}")
                
            except requests.RequestException as e:
                logger.error(f"SearchAPI error: {str(e)}")
                if hasattr(e, 'response') and e.response:
                    logger.error(f"Response: {e.response.text}")
            except Exception as e:
                logger.error(f"Error processing SearchAPI results: {str(e)}")
        
        logger.info(f"Found {len(all_items)} mentions from SearchAPI")
        return all_items
