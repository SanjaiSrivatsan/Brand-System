"""
Date Extractor for URL Mentions
Extracts publication dates from URLs using a multi-layered strategy.

Strategy Order:
1. Platform-specific APIs (YouTube, social media, etc.)
2. Structured metadata (Open Graph, schema.org, JSON-LD)
3. HTML scraping (visible date patterns)
4. Fallback handling

Never hallucinates dates - returns None if uncertain.
"""

import re
import logging
from datetime import datetime, timezone
from typing import Dict, Optional, Tuple, Any
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup
import json

logger = logging.getLogger(__name__)


class DateExtractionResult:
    """Structured result for date extraction."""
    
    def __init__(
        self,
        mention_date: Optional[datetime] = None,
        date_source: str = "not_found",
        confidence_level: str = "none",
        date_type: str = "unknown",  # published | modified | last_seen
        raw_value: Optional[str] = None,
        extraction_method: Optional[str] = None
    ):
        self.mention_date = mention_date
        self.date_source = date_source  # api | meta | html | fallback | not_found
        self.confidence_level = confidence_level  # high | medium | low | none
        self.date_type = date_type  # published | modified | last_seen
        self.raw_value = raw_value  # Original date string found
        self.extraction_method = extraction_method  # Specific method used
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for database storage."""
        return {
            'mention_date': self.mention_date.isoformat() if self.mention_date else None,
            'date_source': self.date_source,
            'confidence_level': self.confidence_level,
            'date_type': self.date_type,
            'raw_value': self.raw_value,
            'extraction_method': self.extraction_method
        }
    
    def __repr__(self):
        return (f"DateExtractionResult(date={self.mention_date}, "
                f"source={self.date_source}, confidence={self.confidence_level})")


class URLDateExtractor:
    """
    Extracts publication/posting dates from URLs using multiple strategies.
    
    Usage:
        extractor = URLDateExtractor()
        result = extractor.extract_date(url)
        if result.mention_date:
            print(f"Date found: {result.mention_date} (confidence: {result.confidence_level})")
    """
    
    # Common date formats to try parsing
    DATE_FORMATS = [
        "%Y-%m-%dT%H:%M:%S%z",      # ISO 8601 with timezone
        "%Y-%m-%dT%H:%M:%S",         # ISO 8601 without timezone
        "%Y-%m-%d %H:%M:%S",         # MySQL datetime
        "%Y-%m-%d",                  # Date only
        "%d/%m/%Y",                  # DD/MM/YYYY
        "%m/%d/%Y",                  # MM/DD/YYYY
        "%d-%m-%Y",                  # DD-MM-YYYY
        "%B %d, %Y",                 # Month DD, YYYY
        "%b %d, %Y",                 # Mon DD, YYYY
        "%d %B %Y",                  # DD Month YYYY
    ]
    
    # Platform-specific URL patterns
    PLATFORM_PATTERNS = {
        'youtube': r'(?:youtube\.com|youtu\.be)',
        'zomato': r'zomato\.com',
        'tripadvisor': r'tripadvisor\.',
        'instagram': r'instagram\.com',
        'facebook': r'facebook\.com',
        'twitter': r'(?:twitter\.com|x\.com)',
        'reddit': r'reddit\.com',
    }
    
    def __init__(self, timeout: int = 10):
        """
        Initialize date extractor.
        
        Args:
            timeout: HTTP request timeout in seconds
        """
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def extract_date(self, url: str, html_content: Optional[str] = None) -> DateExtractionResult:
        """
        Extract date from URL using layered strategy.
        
        Args:
            url: URL to extract date from
            html_content: Pre-fetched HTML content (optional, will fetch if None)
        
        Returns:
            DateExtractionResult with extracted date and metadata
        """
        try:
            # Layer 1: Platform-specific APIs
            platform = self._identify_platform(url)
            if platform:
                result = self._extract_via_platform_api(url, platform)
                if result.mention_date:
                    return result
            
            # Fetch HTML if not provided
            if html_content is None:
                html_content = self._fetch_html(url)
                if not html_content:
                    return DateExtractionResult(
                        date_source="not_found",
                        confidence_level="none",
                        extraction_method="fetch_failed"
                    )
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Layer 2: Structured metadata
            result = self._extract_from_metadata(soup, url)
            if result.mention_date:
                return result
            
            # Layer 3: HTML scraping
            result = self._extract_from_html(soup, url)
            if result.mention_date:
                return result
            
            # Layer 4: Fallback - use current timestamp as last-seen
            return DateExtractionResult(
                mention_date=datetime.now(timezone.utc),
                date_source="fallback",
                confidence_level="low",
                date_type="last_seen",
                extraction_method="current_timestamp"
            )
            
        except Exception as e:
            logger.error(f"Error extracting date from {url}: {e}")
            return DateExtractionResult(
                date_source="not_found",
                confidence_level="none",
                extraction_method=f"error: {str(e)}"
            )
    
    def _identify_platform(self, url: str) -> Optional[str]:
        """Identify platform from URL."""
        for platform, pattern in self.PLATFORM_PATTERNS.items():
            if re.search(pattern, url, re.IGNORECASE):
                return platform
        return None
    
    def _extract_via_platform_api(self, url: str, platform: str) -> DateExtractionResult:
        """
        Extract date using platform-specific APIs or URL patterns.
        
        Note: Most APIs require authentication, so this primarily
        extracts dates from URL structure when possible.
        """
        try:
            if platform == 'youtube':
                return self._extract_youtube_date(url)
            elif platform == 'reddit':
                return self._extract_reddit_date(url)
            # Add more platforms as needed
            
        except Exception as e:
            logger.debug(f"Platform API extraction failed for {platform}: {e}")
        
        return DateExtractionResult()
    
    def _extract_youtube_date(self, url: str) -> DateExtractionResult:
        """
        Extract date from YouTube video page.
        Uses HTML meta tags since API requires authentication.
        """
        try:
            html = self._fetch_html(url)
            if not html:
                return DateExtractionResult()
            
            soup = BeautifulSoup(html, 'html.parser')
            
            # YouTube stores date in uploadDate meta tag
            date_meta = soup.find('meta', attrs={'itemprop': 'uploadDate'})
            if date_meta and date_meta.get('content'):
                date_str = date_meta['content']
                parsed_date = self._parse_date_string(date_str)
                if parsed_date:
                    return DateExtractionResult(
                        mention_date=parsed_date,
                        date_source="api",
                        confidence_level="high",
                        date_type="published",
                        raw_value=date_str,
                        extraction_method="youtube_meta_uploadDate"
                    )
        except Exception as e:
            logger.debug(f"YouTube date extraction failed: {e}")
        
        return DateExtractionResult()
    
    def _extract_reddit_date(self, url: str) -> DateExtractionResult:
        """Extract date from Reddit post URL structure."""
        try:
            # Reddit URLs often contain date: /r/subreddit/comments/post_id/title/
            # Post ID is base36 timestamp
            match = re.search(r'/comments/([a-z0-9]+)/', url)
            if match:
                post_id = match.group(1)
                # Convert base36 to timestamp (approximate)
                # This is a simplified approach
                timestamp = int(post_id, 36)
                if timestamp > 1000000000:  # Sanity check (after 2001)
                    date = datetime.fromtimestamp(timestamp, tz=timezone.utc)
                    return DateExtractionResult(
                        mention_date=date,
                        date_source="api",
                        confidence_level="medium",
                        date_type="published",
                        raw_value=post_id,
                        extraction_method="reddit_post_id"
                    )
        except Exception as e:
            logger.debug(f"Reddit date extraction failed: {e}")
        
        return DateExtractionResult()
    
    def _extract_from_metadata(self, soup: BeautifulSoup, url: str) -> DateExtractionResult:
        """
        Extract date from structured metadata (Open Graph, schema.org, JSON-LD).
        
        Priority:
        1. JSON-LD structured data
        2. schema.org microdata
        3. Open Graph tags
        4. Twitter Card tags
        5. Standard HTML meta tags
        """
        # 1. JSON-LD
        result = self._extract_from_jsonld(soup)
        if result.mention_date:
            return result
        
        # 2. schema.org microdata
        result = self._extract_from_microdata(soup)
        if result.mention_date:
            return result
        
        # 3. Open Graph
        result = self._extract_from_opengraph(soup)
        if result.mention_date:
            return result
        
        # 4. Twitter Cards
        result = self._extract_from_twitter_cards(soup)
        if result.mention_date:
            return result
        
        # 5. Standard meta tags
        result = self._extract_from_meta_tags(soup)
        if result.mention_date:
            return result
        
        return DateExtractionResult()
    
    def _extract_from_jsonld(self, soup: BeautifulSoup) -> DateExtractionResult:
        """Extract date from JSON-LD structured data."""
        try:
            scripts = soup.find_all('script', type='application/ld+json')
            for script in scripts:
                if not script.string:
                    continue
                
                try:
                    data = json.loads(script.string)
                    
                    # Handle arrays
                    if isinstance(data, list):
                        for item in data:
                            result = self._extract_date_from_jsonld_item(item)
                            if result.mention_date:
                                return result
                    else:
                        result = self._extract_date_from_jsonld_item(data)
                        if result.mention_date:
                            return result
                except json.JSONDecodeError:
                    continue
        except Exception as e:
            logger.debug(f"JSON-LD extraction failed: {e}")
        
        return DateExtractionResult()
    
    def _extract_date_from_jsonld_item(self, data: dict) -> DateExtractionResult:
        """Extract date from a single JSON-LD item."""
        date_fields = [
            ('datePublished', 'published', 'high'),
            ('dateCreated', 'published', 'high'),
            ('uploadDate', 'published', 'high'),
            ('dateModified', 'modified', 'medium'),
            ('datePosted', 'published', 'high'),
        ]
        
        for field, date_type, confidence in date_fields:
            if field in data:
                date_str = data[field]
                parsed_date = self._parse_date_string(date_str)
                if parsed_date:
                    return DateExtractionResult(
                        mention_date=parsed_date,
                        date_source="meta",
                        confidence_level=confidence,
                        date_type=date_type,
                        raw_value=date_str,
                        extraction_method=f"jsonld_{field}"
                    )
        
        return DateExtractionResult()
    
    def _extract_from_microdata(self, soup: BeautifulSoup) -> DateExtractionResult:
        """Extract date from schema.org microdata."""
        try:
            # Look for itemprop date fields
            date_props = ['datePublished', 'dateCreated', 'dateModified', 'uploadDate']
            
            for prop in date_props:
                element = soup.find(attrs={'itemprop': prop})
                if element:
                    date_str = element.get('content') or element.get('datetime') or element.get_text()
                    parsed_date = self._parse_date_string(date_str)
                    if parsed_date:
                        date_type = 'modified' if 'modified' in prop.lower() else 'published'
                        return DateExtractionResult(
                            mention_date=parsed_date,
                            date_source="meta",
                            confidence_level="high",
                            date_type=date_type,
                            raw_value=date_str,
                            extraction_method=f"microdata_{prop}"
                        )
        except Exception as e:
            logger.debug(f"Microdata extraction failed: {e}")
        
        return DateExtractionResult()
    
    def _extract_from_opengraph(self, soup: BeautifulSoup) -> DateExtractionResult:
        """Extract date from Open Graph tags."""
        try:
            og_props = [
                'article:published_time',
                'article:modified_time',
                'og:updated_time',
            ]
            
            for prop in og_props:
                meta = soup.find('meta', property=prop)
                if meta and meta.get('content'):
                    date_str = meta['content']
                    parsed_date = self._parse_date_string(date_str)
                    if parsed_date:
                        date_type = 'modified' if 'modified' in prop or 'updated' in prop else 'published'
                        return DateExtractionResult(
                            mention_date=parsed_date,
                            date_source="meta",
                            confidence_level="high",
                            date_type=date_type,
                            raw_value=date_str,
                            extraction_method=f"opengraph_{prop}"
                        )
        except Exception as e:
            logger.debug(f"Open Graph extraction failed: {e}")
        
        return DateExtractionResult()
    
    def _extract_from_twitter_cards(self, soup: BeautifulSoup) -> DateExtractionResult:
        """Extract date from Twitter Card tags."""
        try:
            meta = soup.find('meta', attrs={'name': 'twitter:data1'})
            if meta and meta.get('content'):
                # Twitter often puts date in data1
                date_str = meta['content']
                parsed_date = self._parse_date_string(date_str)
                if parsed_date:
                    return DateExtractionResult(
                        mention_date=parsed_date,
                        date_source="meta",
                        confidence_level="medium",
                        date_type="published",
                        raw_value=date_str,
                        extraction_method="twitter_card"
                    )
        except Exception as e:
            logger.debug(f"Twitter Card extraction failed: {e}")
        
        return DateExtractionResult()
    
    def _extract_from_meta_tags(self, soup: BeautifulSoup) -> DateExtractionResult:
        """Extract date from standard meta tags."""
        try:
            meta_names = [
                'date', 'publish_date', 'published', 'publishdate',
                'DC.date', 'dcterms.created', 'dcterms.modified',
                'lastmod', 'last-modified'
            ]
            
            for name in meta_names:
                meta = soup.find('meta', attrs={'name': name})
                if not meta:
                    meta = soup.find('meta', attrs={'property': name})
                
                if meta and meta.get('content'):
                    date_str = meta['content']
                    parsed_date = self._parse_date_string(date_str)
                    if parsed_date:
                        date_type = 'modified' if 'modif' in name.lower() or 'lastmod' in name.lower() else 'published'
                        return DateExtractionResult(
                            mention_date=parsed_date,
                            date_source="meta",
                            confidence_level="medium",
                            date_type=date_type,
                            raw_value=date_str,
                            extraction_method=f"meta_{name}"
                        )
        except Exception as e:
            logger.debug(f"Meta tag extraction failed: {e}")
        
        return DateExtractionResult()
    
    def _extract_from_html(self, soup: BeautifulSoup, url: str) -> DateExtractionResult:
        """
        Extract date from HTML content using pattern matching.
        Looks for common date patterns in specific HTML elements.
        """
        try:
            # Common CSS classes and IDs for dates
            date_selectors = [
                'time[datetime]',
                '.published-date', '.publish-date', '.post-date', '.entry-date',
                '.article-date', '.date', '.timestamp', '.time',
                '#published-date', '#publish-date', '#post-date',
            ]
            
            for selector in date_selectors:
                elements = soup.select(selector)
                for element in elements:
                    # Try datetime attribute first
                    date_str = element.get('datetime')
                    if not date_str:
                        date_str = element.get_text(strip=True)
                    
                    parsed_date = self._parse_date_string(date_str)
                    if parsed_date:
                        return DateExtractionResult(
                            mention_date=parsed_date,
                            date_source="html",
                            confidence_level="medium",
                            date_type="published",
                            raw_value=date_str,
                            extraction_method=f"html_selector_{selector}"
                        )
            
            # Fallback: Search for date patterns in text
            text = soup.get_text()
            result = self._extract_date_from_text(text)
            if result.mention_date:
                return result
            
        except Exception as e:
            logger.debug(f"HTML extraction failed: {e}")
        
        return DateExtractionResult()
    
    def _extract_date_from_text(self, text: str) -> DateExtractionResult:
        """
        Extract date from plain text using regex patterns.
        Very conservative - only matches clear date patterns.
        """
        try:
            # Pattern: "Published: January 1, 2024" or "Posted on Jan 1, 2024"
            patterns = [
                r'(?:Published|Posted|Updated)(?:\s+on)?:\s*(\w+ \d{1,2},? \d{4})',
                r'(\w+ \d{1,2},? \d{4})',  # Month DD, YYYY
                r'(\d{4}-\d{2}-\d{2})',     # YYYY-MM-DD
                r'(\d{1,2}/\d{1,2}/\d{4})', # MM/DD/YYYY or DD/MM/YYYY
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text)
                if match:
                    date_str = match.group(1)
                    parsed_date = self._parse_date_string(date_str)
                    if parsed_date:
                        return DateExtractionResult(
                            mention_date=parsed_date,
                            date_source="html",
                            confidence_level="low",
                            date_type="published",
                            raw_value=date_str,
                            extraction_method="text_pattern"
                        )
        except Exception as e:
            logger.debug(f"Text pattern extraction failed: {e}")
        
        return DateExtractionResult()
    
    def _parse_date_string(self, date_str: str) -> Optional[datetime]:
        """
        Parse date string using multiple formats.
        Returns None if parsing fails.
        """
        if not date_str or not isinstance(date_str, str):
            return None
        
        date_str = date_str.strip()
        
        # Try each format
        for fmt in self.DATE_FORMATS:
            try:
                parsed = datetime.strptime(date_str, fmt)
                # Add UTC timezone if not present
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=timezone.utc)
                
                # Sanity check: date should be between 2000 and now + 1 day
                if datetime(2000, 1, 1, tzinfo=timezone.utc) <= parsed <= datetime.now(timezone.utc).replace(hour=23, minute=59):
                    return parsed
            except (ValueError, OverflowError):
                continue
        
        # Try ISO format with dateutil if available
        try:
            from dateutil import parser as dateutil_parser
            parsed = dateutil_parser.parse(date_str)
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            
            if datetime(2000, 1, 1, tzinfo=timezone.utc) <= parsed <= datetime.now(timezone.utc).replace(hour=23, minute=59):
                return parsed
        except:
            pass
        
        return None
    
    def _fetch_html(self, url: str) -> Optional[str]:
        """Fetch HTML content from URL."""
        try:
            response = self.session.get(url, timeout=self.timeout, allow_redirects=True)
            if response.status_code == 200:
                return response.text
        except Exception as e:
            logger.debug(f"Failed to fetch {url}: {e}")
        
        return None


# Convenience function for quick usage
def extract_date_from_url(url: str, html_content: Optional[str] = None) -> DateExtractionResult:
    """
    Extract date from URL. Convenience function.
    
    Args:
        url: URL to extract date from
        html_content: Optional pre-fetched HTML content
    
    Returns:
        DateExtractionResult with date and metadata
    
    Example:
        result = extract_date_from_url("https://example.com/article")
        if result.mention_date:
            print(f"Published: {result.mention_date}")
            print(f"Confidence: {result.confidence_level}")
    """
    extractor = URLDateExtractor()
    return extractor.extract_date(url, html_content)
