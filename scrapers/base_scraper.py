"""
Base scraper abstract class for brand intelligence system.
All scrapers inherit from this and implement scrape() method.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """Abstract base class for all data scrapers."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        """
        Initialize scraper with configuration.
        
        Args:
            source_config: Source-specific configuration from sources.yaml
            brand_config: Brand keywords and aliases from brands.yaml
        """
        self.source_config = source_config
        self.brand_config = brand_config
        self.source_name = source_config.get('name', self.__class__.__name__)
        self.enabled = source_config.get('enabled', True)
        
        # Extract keywords for matching
        self.keywords = self._extract_keywords()
        logger.info(f"Initialized {self.source_name} scraper with {len(self.keywords)} keywords")
    
    def _extract_keywords(self) -> List[str]:
        """Extract all keywords from brand config for matching."""
        keywords = []
        
        # Primary brand keywords
        primary = self.brand_config.get('primary_brand', {})
        keywords.extend(primary.get('keywords', []))
        keywords.extend(primary.get('aliases', []))
        keywords.append(primary.get('name', ''))
        
        # Competitor keywords
        for competitor in self.brand_config.get('competitors', []):
            keywords.extend(competitor.get('keywords', []))
            keywords.extend(competitor.get('aliases', []))
            keywords.append(competitor.get('name', ''))
        
        # Industry keywords
        keywords.extend(self.brand_config.get('industry_keywords', []))
        
        # Remove empty strings and deduplicate
        return list(set(filter(None, keywords)))
    
    def matches_keywords(self, text: str) -> List[str]:
        """
        Check if text contains any monitored keywords.
        
        Args:
            text: Text to search for keywords
            
        Returns:
            List of matched keywords
        """
        if not text:
            return []
        
        text_lower = text.lower()
        matched = []
        
        for keyword in self.keywords:
            if keyword.lower() in text_lower:
                matched.append(keyword)
        
        # Filter out negative keywords
        negative = self.brand_config.get('negative_keywords', [])
        if any(neg.lower() in text_lower for neg in negative):
            return []
        
        return matched
    
    def normalize_item(self, raw_item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize scraped item to standard format.
        
        Args:
            raw_item: Raw scraped data
            
        Returns:
            Normalized data dict with standard fields
        """
        return {
            'title': raw_item.get('title', ''),
            'content': raw_item.get('content', raw_item.get('text', '')),
            'url': raw_item.get('url', ''),
            'author': raw_item.get('author', 'Unknown'),
            'published_at': raw_item.get('published_at', datetime.utcnow()),
            'scraped_at': datetime.utcnow(),
            'source_metadata': raw_item.get('metadata', {}),
            'matched_keywords': raw_item.get('matched_keywords', [])
        }
    
    @abstractmethod
    def scrape(self) -> List[Dict[str, Any]]:
        """
        Scrape data from source.
        Must be implemented by subclasses.
        
        Returns:
            List of normalized data items
        """
        pass
    
    def run(self) -> Dict[str, Any]:
        """
        Execute scraping with error handling and logging.
        
        Returns:
            Result summary dict
        """
        if not self.enabled:
            logger.info(f"{self.source_name} is disabled, skipping")
            return {
                'status': 'skipped',
                'source': self.source_name,
                'items_scraped': 0
            }
        
        start_time = datetime.utcnow()
        logger.info(f"Starting scrape: {self.source_name}")
        
        try:
            items = self.scrape()
            end_time = datetime.utcnow()
            duration = (end_time - start_time).total_seconds()
            
            logger.info(f"Completed {self.source_name}: {len(items)} items in {duration}s")
            
            return {
                'status': 'success',
                'source': self.source_name,
                'items_scraped': len(items),
                'items': items,
                'execution_time': duration,
                'started_at': start_time,
                'completed_at': end_time
            }
            
        except Exception as e:
            end_time = datetime.utcnow()
            duration = (end_time - start_time).total_seconds()
            
            logger.error(f"Error in {self.source_name}: {str(e)}", exc_info=True)
            
            return {
                'status': 'failed',
                'source': self.source_name,
                'items_scraped': 0,
                'error': str(e),
                'execution_time': duration,
                'started_at': start_time,
                'completed_at': end_time
            }