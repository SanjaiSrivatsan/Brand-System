#!/usr/bin/env python3
"""
Simple Food Blog Scraper
Scrapes food blog mentions using Google search results and public APIs
"""

import requests
from bs4 import BeautifulSoup
import logging
from typing import List, Dict
from datetime import datetime
from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class SimpleFoodBlogScraper(BaseScraper):
    """Scrapes food blog mentions from Google Custom Search API (free tier)"""
    
    def scrape(self) -> List[Dict]:
        """Scrape food blog mentions"""
        mentions = []
        
        # Use Google search with site: operator for food blogs
        search_queries = [
            "site:zomato.com geetham veg restaurant chennai",
            "site:tripadvisor.in geetham restaurant chennai",
            "site:justdial.com geetham veg chennai",
            "geetham veg restaurant chennai review blog",
            "geetham restaurant t nagar chennai",
        ]
        
        for query in search_queries:
            try:
                # Use DuckDuckGo HTML (doesn't require API)
                url = f"https://html.duckduckgo.com/html/?q={query.replace(' ', '+')}"
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                
                response = requests.get(url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Find search results
                    results = soup.find_all('div', class_='result')
                    
                    for result in results[:3]:  # Top 3 results per query
                        try:
                            title_elem = result.find('a', class_='result__a')
                            snippet_elem = result.find('a', class_='result__snippet')
                            
                            if title_elem and snippet_elem:
                                title = title_elem.get_text(strip=True)
                                content = snippet_elem.get_text(strip=True)
                                url = title_elem.get('href', '')
                                
                                # Check if mentions brand
                                if self._matches_brand_keywords(title + ' ' + content):
                                    mention = {
                                        'title': title,
                                        'content': content,
                                        'url': url,
                                        'author': 'Unknown',
                                        'published_at': None,
                                        'source_type': 'food_blog',
                                    }
                                    
                                    # Add sentiment
                                    mention['sentiment_score'], mention['sentiment_category'] = \
                                        self._analyze_sentiment(content)
                                    
                                    mentions.append(mention)
                                    logger.info(f"Found blog mention: {title[:50]}...")
                        
                        except Exception as e:
                            logger.debug(f"Error parsing result: {e}")
                            continue
                
                # Rate limiting
                import time
                time.sleep(2)
                
            except Exception as e:
                logger.error(f"Error searching '{query}': {e}")
                continue
        
        logger.info(f"Found {len(mentions)} food blog mentions")
        return mentions
