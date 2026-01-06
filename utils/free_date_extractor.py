#!/usr/bin/env python3
"""
Free Source Date Extraction System
Production-ready implementation using only free sources without API keys.

Strategy:
1. Scrape public pages (Google Maps, TripAdvisor, blogs)
2. Extract dates using metadata → HTML → relative text
3. Never hallucinate dates
4. Return structured output with confidence levels
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import re
import logging
from typing import Dict, Optional, List
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FreeDateExtractor:
    """
    Extracts dates from free sources without APIs.
    Follows strict no-hallucination policy.
    """
    
    def __init__(self, crawl_time: Optional[datetime] = None):
        """
        Args:
            crawl_time: Time when URL was crawled (for relative dates)
        """
        self.crawl_time = crawl_time or datetime.now()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def extract_date(self, url: str, brand: str = "Geetham Veg Restaurant") -> Dict:
        """
        Extract date from URL using layered strategy.
        
        Returns:
            {
                "url": str,
                "brand": str,
                "mention_date": "YYYY-MM-DD" or None,
                "date_source": "metadata | html | relative_text | not_found",
                "confidence": "high | medium | low | none"
            }
        """
        result = {
            "url": url,
            "brand": brand,
            "mention_date": None,
            "date_source": "not_found",
            "confidence": "none"
        }
        
        try:
            # Fetch HTML
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code != 200:
                logger.warning(f"Failed to fetch {url}: {response.status_code}")
                return result
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # LAYER 1: Structured metadata (HIGH confidence)
            date_result = self._extract_metadata(soup, url)
            if date_result:
                result.update(date_result)
                return result
            
            # LAYER 2: HTML visible elements (MEDIUM confidence)
            date_result = self._extract_from_html(soup)
            if date_result:
                result.update(date_result)
                return result
            
            # LAYER 3: Relative text (LOW confidence)
            date_result = self._extract_relative_date(soup)
            if date_result:
                result.update(date_result)
                return result
            
            # No date found
            logger.info(f"No date found for {url}")
            
        except Exception as e:
            logger.error(f"Error extracting date from {url}: {e}")
        
        return result
    
    def _extract_metadata(self, soup: BeautifulSoup, url: str) -> Optional[Dict]:
        """
        LAYER 1: Extract from structured metadata.
        Returns HIGH confidence dates.
        """
        # JSON-LD schema.org
        for script in soup.find_all('script', type='application/ld+json'):
            try:
                import json
                data = json.loads(script.string)
                
                # Handle single object or list
                if isinstance(data, list):
                    data = data[0] if data else {}
                
                # Look for datePublished or dateModified
                for field in ['datePublished', 'dateModified', 'uploadDate']:
                    if field in data:
                        date_str = data[field]
                        parsed_date = self._parse_date_string(date_str)
                        if parsed_date:
                            return {
                                "mention_date": parsed_date.strftime("%Y-%m-%d"),
                                "date_source": "metadata",
                                "confidence": "high"
                            }
            except:
                continue
        
        # Open Graph meta tags
        og_date = soup.find('meta', property='article:published_time')
        if og_date and og_date.get('content'):
            parsed_date = self._parse_date_string(og_date['content'])
            if parsed_date:
                return {
                    "mention_date": parsed_date.strftime("%Y-%m-%d"),
                    "date_source": "metadata",
                    "confidence": "high"
                }
        
        # Standard meta tags
        for name in ['pubdate', 'publishdate', 'date', 'DC.date']:
            meta = soup.find('meta', attrs={'name': name})
            if meta and meta.get('content'):
                parsed_date = self._parse_date_string(meta['content'])
                if parsed_date:
                    return {
                        "mention_date": parsed_date.strftime("%Y-%m-%d"),
                        "date_source": "metadata",
                        "confidence": "high"
                    }
        
        return None
    
    def _extract_from_html(self, soup: BeautifulSoup) -> Optional[Dict]:
        """
        LAYER 2: Extract from visible HTML elements.
        Returns MEDIUM confidence dates.
        """
        # <time> tags with datetime attribute
        time_tag = soup.find('time', datetime=True)
        if time_tag:
            parsed_date = self._parse_date_string(time_tag['datetime'])
            if parsed_date:
                return {
                    "mention_date": parsed_date.strftime("%Y-%m-%d"),
                    "date_source": "html",
                    "confidence": "medium"
                }
        
        # Common date CSS selectors
        date_selectors = [
            '.published-date', '.post-date', '.entry-date',
            '.article-date', '.date', '.timestamp'
        ]
        
        for selector in date_selectors:
            elem = soup.select_one(selector)
            if elem:
                date_text = elem.get_text(strip=True)
                parsed_date = self._parse_date_string(date_text)
                if parsed_date:
                    return {
                        "mention_date": parsed_date.strftime("%Y-%m-%d"),
                        "date_source": "html",
                        "confidence": "medium"
                    }
        
        # Search for date patterns in text
        date_pattern = r'\b(\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{4}[-/]\d{1,2}[-/]\d{1,2}|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4})\b'
        
        # Check common containers
        for container in soup.find_all(['article', 'div', 'header']):
            text = container.get_text()
            match = re.search(date_pattern, text, re.IGNORECASE)
            if match:
                parsed_date = self._parse_date_string(match.group(1))
                if parsed_date:
                    return {
                        "mention_date": parsed_date.strftime("%Y-%m-%d"),
                        "date_source": "html",
                        "confidence": "medium"
                    }
        
        return None
    
    def _extract_relative_date(self, soup: BeautifulSoup) -> Optional[Dict]:
        """
        LAYER 3: Extract from relative date text (e.g., "2 months ago").
        Returns LOW confidence dates.
        """
        # Patterns for relative dates
        relative_patterns = [
            (r'(\d+)\s+years?\s+ago', 'years'),
            (r'(\d+)\s+months?\s+ago', 'months'),
            (r'(\d+)\s+weeks?\s+ago', 'weeks'),
            (r'(\d+)\s+days?\s+ago', 'days'),
            (r'yesterday', 'yesterday'),
            (r'today', 'today'),
        ]
        
        text = soup.get_text()
        
        for pattern, unit in relative_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if unit == 'today':
                    date = self.crawl_time
                elif unit == 'yesterday':
                    date = self.crawl_time - timedelta(days=1)
                else:
                    amount = int(match.group(1))
                    if unit == 'years':
                        date = self.crawl_time - timedelta(days=365 * amount)
                    elif unit == 'months':
                        date = self.crawl_time - timedelta(days=30 * amount)
                    elif unit == 'weeks':
                        date = self.crawl_time - timedelta(weeks=amount)
                    elif unit == 'days':
                        date = self.crawl_time - timedelta(days=amount)
                    else:
                        continue
                
                return {
                    "mention_date": date.strftime("%Y-%m-%d"),
                    "date_source": "relative_text",
                    "confidence": "low"
                }
        
        return None
    
    def _parse_date_string(self, date_str: str) -> Optional[datetime]:
        """
        Parse various date formats into datetime.
        Returns None if parsing fails.
        """
        if not date_str:
            return None
        
        # Clean the string
        date_str = str(date_str).strip()
        
        # Try multiple formats
        formats = [
            '%Y-%m-%d',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%dT%H:%M:%S%z',
            '%Y-%m-%dT%H:%M:%S.%f',
            '%Y-%m-%dT%H:%M:%S.%f%z',
            '%d/%m/%Y',
            '%m/%d/%Y',
            '%d-%m-%Y',
            '%m-%d-%Y',
            '%B %d, %Y',
            '%b %d, %Y',
            '%d %B %Y',
            '%d %b %Y',
        ]
        
        for fmt in formats:
            try:
                date = datetime.strptime(date_str, fmt)
                # Sanity check: date should be between 2000 and now + 1 year
                if datetime(2000, 1, 1) <= date <= datetime.now() + timedelta(days=365):
                    return date
            except:
                continue
        
        return None


# Example usage and testing
def test_extractor():
    """Test the free date extractor on real URLs"""
    
    extractor = FreeDateExtractor()
    
    test_urls = [
        # Blog posts (should have metadata)
        "https://crispyfriedopinions.com/2022/06/12/geetham-veg-restaurant-velachery-chennai/",
        
        # Review sites (HTML extraction)
        "https://www.zomato.com/chennai/geetham-veg-restaurant-t-nagar",
        
        # Forum posts (relative dates common)
        "https://www.reddit.com/r/Chennai/comments/1fq1pea/noticed_this_guy_at_geetham_restaurant_today/",
    ]
    
    print("\n" + "=" * 80)
    print("FREE DATE EXTRACTION TEST")
    print("=" * 80)
    
    for url in test_urls:
        print(f"\nTesting: {url[:60]}...")
        result = extractor.extract_date(url)
        
        print(f"  Date: {result['mention_date'] or 'NOT FOUND'}")
        print(f"  Source: {result['date_source']}")
        print(f"  Confidence: {result['confidence']}")
        
        time.sleep(2)  # Rate limiting


if __name__ == "__main__":
    test_extractor()
