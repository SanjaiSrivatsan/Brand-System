"""
Serper.dev API Scraper
Professional Google Search API with 2,500 free searches/month
Provides real-time Google Search, News, Images, and more

Setup:
1. Get API key: https://serper.dev/
2. Add to .env: SERPER_API_KEY=your_api_key

Advantages:
- 2,500 free searches/month (25x more than Google Custom Search)
- Real-time Google results (no cache)
- Includes organic results, knowledge graph, people also ask
- Fast response time
- Good documentation
- Supports multiple search types (web, news, images, places)

Disadvantages:
- Paid plans required for high volume
- Rate limiting on free tier
- Requires API key management
"""

import requests
from typing import List, Dict, Any
from datetime import datetime
import logging
import os
from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class SerperAPIScraper(BaseScraper):
    """Scrapes web search results using Serper.dev API."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        self.api_key = os.getenv('SERPER_API_KEY', '')
        self.brand_name = brand_config['monitored_brand']['name']
        self.base_url = "https://google.serper.dev/search"
        
    def scrape(self) -> List[Dict[str, Any]]:
        """Search Google using Serper API for brand mentions."""
        if not self.api_key:
            logger.error("Serper API not configured")
            logger.info("Configure in .env file: SERPER_API_KEY=your_key")
            logger.info("Get free API key at: https://serper.dev/")
            return []
        
        all_items = []
        
        # Search queries
        queries = [
            f'"{self.brand_name}" review',
            f'"{self.brand_name}" Chennai restaurant',
            f'"{self.brand_name}" rating feedback',
            f'{self.brand_name} food quality service',
            f'{self.brand_name} T Nagar restaurant',
        ]
        
        for query in queries:
            try:
                logger.info(f"Searching via Serper API: {query}")
                
                headers = {
                    'X-API-KEY': self.api_key,
                    'Content-Type': 'application/json'
                }
                
                payload = {
                    'q': query,
                    'num': 10,  # Results per query
                    'gl': 'in',  # Country: India
                    'hl': 'en'   # Language: English
                }
                
                response = requests.post(
                    self.base_url, 
                    json=payload, 
                    headers=headers,
                    timeout=10
                )
                response.raise_for_status()
                data = response.json()
                
                # Process organic results
                for item in data.get('organic', []):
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
                            'author': 'Unknown',
                            'published_at': datetime.utcnow(),
                            'matched_keywords': matched_keywords,
                            'metadata': {
                                'source': 'serper_api',
                                'query': query,
                                'position': position,
                                'search_type': 'web'
                            }
                        }
                        
                        normalized = self.normalize_item(result)
                        all_items.append(normalized)
                        logger.info(f"Found mention: {title[:50]}... (Position: {position})")
                
                # Process knowledge graph if available
                if 'knowledgeGraph' in data:
                    kg = data['knowledgeGraph']
                    if kg.get('title') and self.brand_name.lower() in kg.get('title', '').lower():
                        result = {
                            'title': f"Knowledge Graph: {kg.get('title')}",
                            'content': kg.get('description', ''),
                            'url': kg.get('website', ''),
                            'author': 'Google Knowledge Graph',
                            'published_at': datetime.utcnow(),
                            'matched_keywords': [self.brand_name],
                            'metadata': {
                                'source': 'serper_api',
                                'query': query,
                                'type': 'knowledge_graph',
                                'rating': kg.get('rating', None),
                                'reviews': kg.get('reviews', None)
                            }
                        }
                        all_items.append(self.normalize_item(result))
                        logger.info("Found Knowledge Graph entry")
                
                # Process "People Also Ask" section
                for paa in data.get('peopleAlsoAsk', []):
                    question = paa.get('question', '')
                    answer = paa.get('snippet', '')
                    
                    if self.matches_keywords(f"{question} {answer}"):
                        result = {
                            'title': f"People Also Ask: {question}",
                            'content': answer,
                            'url': paa.get('link', ''),
                            'author': 'Google PAA',
                            'published_at': datetime.utcnow(),
                            'matched_keywords': [self.brand_name],
                            'metadata': {
                                'source': 'serper_api',
                                'query': query,
                                'type': 'people_also_ask'
                            }
                        }
                        all_items.append(self.normalize_item(result))
                        logger.info(f"Found PAA: {question[:50]}...")
                
            except requests.RequestException as e:
                logger.error(f"Serper API error: {str(e)}")
                if hasattr(e.response, 'text'):
                    logger.error(f"Response: {e.response.text}")
            except Exception as e:
                logger.error(f"Error processing Serper results: {str(e)}")
        
        logger.info(f"Found {len(all_items)} mentions from Serper API")
        return all_items
