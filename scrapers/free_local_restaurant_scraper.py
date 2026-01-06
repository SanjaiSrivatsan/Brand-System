#!/usr/bin/env python3
"""
Free Source Scraper for Local Restaurants
Uses only free, public sources without API keys.

Implements the complete strategy:
1. Source selection (free only)
2. URL-based date extraction
3. No hallucination policy
4. Structured output
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time
import logging
from typing import List, Dict
from scrapers.base_scraper import BaseScraper
from utils.free_date_extractor import FreeDateExtractor

logger = logging.getLogger(__name__)


class FreeLocalRestaurantScraper(BaseScraper):
    """
    Scrapes free sources for local restaurant mentions.
    
    Sources used:
    - DuckDuckGo (no API needed)
    - Public web scraping
    - Blog aggregators
    """
    
    def scrape(self) -> List[Dict]:
        """
        Scrape free sources for restaurant mentions.
        Returns list of mentions with extracted dates.
        """
        mentions = []
        brand_name = self.brand_config['monitored_brand']['name']
        
        # Initialize date extractor
        date_extractor = FreeDateExtractor()
        
        # Search queries for free sources
        search_queries = [
            f"{brand_name} review",
            f"{brand_name} Chennai",
            f"{brand_name} restaurant",
        ]
        
        for query in search_queries:
            logger.info(f"Searching for: {query}")
            
            # Use DuckDuckGo HTML (no API, no rate limits)
            search_results = self._search_duckduckgo(query)
            
            for result in search_results[:5]:  # Top 5 per query
                url = result.get('url')
                title = result.get('title')
                snippet = result.get('snippet')
                
                # Check if mentions brand
                if not self.matches_keywords(title + ' ' + snippet):
                    continue
                
                logger.info(f"Found mention: {title[:50]}...")
                
                # Extract date from URL
                date_result = date_extractor.extract_date(url, brand_name)
                
                # Create mention object
                mention = {
                    'title': title,
                    'content': snippet,
                    'url': url,
                    'author': 'Unknown',
                    'source_type': 'free_web',
                    
                    # Date extraction results
                    'mention_date': date_result.get('mention_date'),
                    'date_source': date_result.get('date_source'),
                    'date_confidence': date_result.get('confidence'),
                }
                
                # Add sentiment
                mention['sentiment_score'], mention['sentiment_category'] = \
                    self._analyze_sentiment(snippet)
                
                mentions.append(mention)
                
                # Rate limiting
                time.sleep(1)
        
        logger.info(f"Found {len(mentions)} free source mentions")
        return mentions
    
    def _search_duckduckgo(self, query: str) -> List[Dict]:
        """
        Search using DuckDuckGo HTML (free, no API needed).
        
        Returns:
            List of {'url', 'title', 'snippet'}
        """
        results = []
        
        try:
            # DuckDuckGo HTML search
            url = f"https://html.duckduckgo.com/html/?q={query.replace(' ', '+')}"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Parse search results
                for result_div in soup.find_all('div', class_='result'):
                    try:
                        title_elem = result_div.find('a', class_='result__a')
                        snippet_elem = result_div.find('a', class_='result__snippet')
                        
                        if title_elem:
                            title = title_elem.get_text(strip=True)
                            result_url = title_elem.get('href', '')
                            snippet = snippet_elem.get_text(strip=True) if snippet_elem else ''
                            
                            results.append({
                                'url': result_url,
                                'title': title,
                                'snippet': snippet
                            })
                    
                    except Exception as e:
                        logger.debug(f"Error parsing result: {e}")
                        continue
        
        except Exception as e:
            logger.error(f"Error searching DuckDuckGo: {e}")
        
        return results


class GoogleMapsFreeScraper(BaseScraper):
    """
    Scrapes Google Maps reviews without API (free, HTML only).
    Note: Limited by anti-scraping measures, best used with specific URLs.
    """
    
    def scrape(self) -> List[Dict]:
        """
        Scrape Google Maps public reviews.
        Requires place_url in config.
        """
        mentions = []
        
        place_url = self.source_config.get('place_url')
        if not place_url:
            logger.warning("No place_url provided for Google Maps scraping")
            return []
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(place_url, headers=headers, timeout=15)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Parse reviews (HTML structure may change)
                # This is a simplified example
                review_elements = soup.find_all('div', class_='review')
                
                for review in review_elements[:10]:  # Top 10 reviews
                    text = review.get_text(strip=True)
                    
                    if self._matches_brand_keywords(text):
                        mention = {
                            'title': f"Google Maps Review",
                            'content': text[:500],
                            'url': place_url,
                            'author': 'Anonymous',
                            'source_type': 'google_maps_review',
                        }
                        
                        # Add sentiment
                        mention['sentiment_score'], mention['sentiment_category'] = \
                            self._analyze_sentiment(text)
                        
                        mentions.append(mention)
            
            else:
                logger.warning(f"Google Maps returned {response.status_code}")
        
        except Exception as e:
            logger.error(f"Error scraping Google Maps: {e}")
        
        return mentions


class TripAdvisorFreeScraper(BaseScraper):
    """
    Scrapes TripAdvisor reviews without API (free, HTML only).
    """
    
    def scrape(self) -> List[Dict]:
        """
        Scrape TripAdvisor public reviews.
        """
        mentions = []
        
        search_url = self.source_config.get('restaurant_url')
        if not search_url:
            logger.warning("No restaurant_url for TripAdvisor")
            return []
        
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(search_url, headers=headers, timeout=15)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                date_extractor = FreeDateExtractor()
                
                # Find review containers
                reviews = soup.find_all('div', class_='review-container')
                
                for review in reviews[:10]:
                    try:
                        title_elem = review.find('a', class_='title')
                        text_elem = review.find('p', class_='partial_entry')
                        
                        if title_elem and text_elem:
                            title = title_elem.get_text(strip=True)
                            text = text_elem.get_text(strip=True)
                            
                            # Extract date from review
                            date_result = date_extractor._extract_relative_date(review)
                            
                            mention = {
                                'title': title,
                                'content': text,
                                'url': search_url,
                                'author': 'TripAdvisor User',
                                'source_type': 'tripadvisor_review',
                                'mention_date': date_result.get('mention_date') if date_result else None,
                                'date_confidence': date_result.get('confidence') if date_result else 'none',
                            }
                            
                            # Add sentiment
                            mention['sentiment_score'], mention['sentiment_category'] = \
                                self._analyze_sentiment(text)
                            
                            mentions.append(mention)
                    
                    except Exception as e:
                        logger.debug(f"Error parsing review: {e}")
                        continue
        
        except Exception as e:
            logger.error(f"Error scraping TripAdvisor: {e}")
        
        return mentions


# PSEUDOCODE AND EXAMPLES
"""
===============================================================================
STEP-BY-STEP EXTRACTION LOGIC
===============================================================================

For each URL:

1. FETCH HTML
   response = requests.get(url, headers=user_agent, timeout=10)
   if response.status_code != 200:
       return {"confidence": "none", "mention_date": null}
   
   soup = BeautifulSoup(response.content, 'html.parser')

2. LAYER 1: Try Metadata (HIGH confidence)
   # JSON-LD
   script = soup.find('script', type='application/ld+json')
   if script:
       data = json.loads(script.string)
       if 'datePublished' in data:
           return {
               "mention_date": data['datePublished'],
               "confidence": "high",
               "date_source": "metadata"
           }
   
   # Open Graph
   meta = soup.find('meta', property='article:published_time')
   if meta and meta['content']:
       return {
           "mention_date": parse_date(meta['content']),
           "confidence": "high",
           "date_source": "metadata"
       }

3. LAYER 2: Try HTML Elements (MEDIUM confidence)
   # <time> tags
   time_tag = soup.find('time', datetime=True)
   if time_tag:
       return {
           "mention_date": parse_date(time_tag['datetime']),
           "confidence": "medium",
           "date_source": "html"
       }
   
   # CSS selectors
   date_elem = soup.select_one('.published-date, .post-date')
   if date_elem:
       text = date_elem.get_text()
       date = parse_date(text)
       if date:
           return {
               "mention_date": date,
               "confidence": "medium",
               "date_source": "html"
           }

4. LAYER 3: Try Relative Text (LOW confidence)
   text = soup.get_text()
   match = re.search(r'(\d+) months ago', text)
   if match:
       months = int(match.group(1))
       date = now() - timedelta(days=30 * months)
       return {
           "mention_date": date.strftime("%Y-%m-%d"),
           "confidence": "low",
           "date_source": "relative_text"
       }

5. NO DATE FOUND
   return {
       "mention_date": null,
       "confidence": "none",
       "date_source": "not_found"
   }

===============================================================================
EDGE CASES
===============================================================================

1. Invalid dates:
   - Date in future (beyond current year): REJECT
   - Date before 2000: REJECT
   - Unparseable format: SKIP to next layer

2. Multiple dates found:
   - Use FIRST valid date found in order: metadata → HTML → relative

3. Relative dates without context:
   - "2 months ago" → Calculate from crawl_time
   - "yesterday" → crawl_time - 1 day
   - No crawl_time → Use current time

4. Network errors:
   - Timeout: Return confidence="none"
   - 403/404: Return confidence="none"
   - Encoding errors: Try different parsers

===============================================================================
SUCCESS EXAMPLES
===============================================================================

Example 1: Blog Post with Metadata
URL: https://blog.example.com/geetham-review
HTML: <meta property="article:published_time" content="2024-06-12T10:00:00Z">
OUTPUT:
{
    "url": "https://blog.example.com/geetham-review",
    "brand": "Geetham Veg Restaurant",
    "mention_date": "2024-06-12",
    "date_source": "metadata",
    "confidence": "high"
}

Example 2: Review Site with HTML Date
URL: https://reviews.example.com/restaurant/123
HTML: <time datetime="2024-03-15">March 15, 2024</time>
OUTPUT:
{
    "url": "https://reviews.example.com/restaurant/123",
    "brand": "Geetham Veg Restaurant",
    "mention_date": "2024-03-15",
    "date_source": "html",
    "confidence": "medium"
}

Example 3: Forum Post with Relative Date
URL: https://forum.example.com/post/456
HTML: <span>Posted 3 months ago</span>
Crawl Time: 2024-06-01
OUTPUT:
{
    "url": "https://forum.example.com/post/456",
    "brand": "Geetham Veg Restaurant",
    "mention_date": "2024-03-01",
    "date_source": "relative_text",
    "confidence": "low"
}

===============================================================================
FAILURE EXAMPLES
===============================================================================

Example 1: No Date Available
URL: https://static-page.example.com
HTML: No date metadata, no <time> tags, no visible dates
OUTPUT:
{
    "url": "https://static-page.example.com",
    "brand": "Geetham Veg Restaurant",
    "mention_date": null,
    "date_source": "not_found",
    "confidence": "none"
}

Example 2: Invalid Date (Future)
URL: https://bad-data.example.com
HTML: <meta property="article:published_time" content="2099-12-31">
OUTPUT:
{
    "url": "https://bad-data.example.com",
    "brand": "Geetham Veg Restaurant",
    "mention_date": null,
    "date_source": "not_found",
    "confidence": "none"
}
Reason: Date in far future rejected by sanity check

Example 3: Fetch Failed
URL: https://blocked-site.example.com
Error: Connection timeout / 403 Forbidden
OUTPUT:
{
    "url": "https://blocked-site.example.com",
    "brand": "Geetham Veg Restaurant",
    "mention_date": null,
    "date_source": "not_found",
    "confidence": "none"
}
"""
