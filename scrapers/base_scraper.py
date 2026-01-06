"""
Base scraper abstract class for brand intelligence system.
All scrapers inherit from this and implement scrape() method.
Includes sentiment analysis using VADER (optimized for social media/reviews).
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import logging
from datetime import datetime

# Try importing VADER sentiment analyzer
try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    VADER_AVAILABLE = True
except ImportError:
    VADER_AVAILABLE = False

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """Abstract base class for all data scrapers with sentiment analysis."""
    
    # Shared sentiment analyzer instance
    _sentiment_analyzer = None
    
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
        
        # Initialize sentiment analyzer (shared across all instances)
        if VADER_AVAILABLE and BaseScraper._sentiment_analyzer is None:
            BaseScraper._sentiment_analyzer = SentimentIntensityAnalyzer()
            logger.info("VADER sentiment analyzer initialized")
        elif not VADER_AVAILABLE:
            logger.warning("VADER not available, sentiment analysis disabled")
        
        # Extract keywords for matching
        self.keywords = self._extract_keywords()
        logger.info(f"Initialized {self.source_name} scraper with {len(self.keywords)} keywords")
    
    def _extract_keywords(self) -> List[str]:
        """Extract all keywords from single monitored brand config."""
        keywords = []
        
        # SINGLE MONITORED BRAND (competitors section removed)
        brand = self.brand_config.get('monitored_brand', {})
        keywords.extend(brand.get('keywords', []))
        keywords.extend(brand.get('aliases', []))
        keywords.extend(brand.get('products', []))  # Menu items/products
        keywords.extend(brand.get('locations', []))  # Physical locations
        keywords.extend(brand.get('service_aspects', []))  # Service keywords
        keywords.append(brand.get('name', ''))
        
        # Local context keywords (Indian English, Tamil-English mix)
        keywords.extend(self.brand_config.get('local_context_keywords', []))
        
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
    
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Analyze sentiment of text using VADER.
        VADER is optimized for social media/reviews and handles emojis, slang, etc.
        
        Args:
            text: Text to analyze
            
        Returns:
            Dict with sentiment score and category
        """
        if not text or not VADER_AVAILABLE:
            return {
                'score': 0.0,
                'category': 'neutral',
                'confidence': 0.0
            }
        
        try:
            # Get VADER scores
            scores = BaseScraper._sentiment_analyzer.polarity_scores(text)
            
            # Extract compound score (-1 to +1)
            compound = scores['compound']
            
            # Categorize sentiment (VADER recommended thresholds)
            if compound >= 0.05:
                category = 'positive'
            elif compound <= -0.05:
                category = 'negative'
            else:
                category = 'neutral'
            
            # Calculate confidence based on how far from neutral
            confidence = abs(compound)
            
            return {
                'score': round(compound, 3),
                'category': category,
                'confidence': round(confidence, 3),
                'positive': round(scores['pos'], 3),
                'negative': round(scores['neg'], 3),
                'neutral': round(scores['neu'], 3)
            }
        
        except Exception as e:
            logger.warning(f"Error in sentiment analysis: {str(e)}")
            return {
                'score': 0.0,
                'category': 'neutral',
                'confidence': 0.0
            }
    
    def extract_rating_from_text(self, text: str) -> Optional[float]:
        """
        Extract numerical rating from text (e.g., '4.5 stars', 'Rating: 5/5').
        
        Args:
            text: Text potentially containing rating
            
        Returns:
            Float rating or None
        """
        import re
        
        # Pattern for ratings like "4.5", "4/5", "5 stars"
        patterns = [
            r'(\d+\.?\d*)\s*\/\s*5',  # 4.5/5
            r'(\d+\.?\d*)\s*stars?',  # 4.5 stars
            r'rating:?\s*(\d+\.?\d*)',  # Rating: 4.5
            r'(\d+\.?\d*)\s*out of\s*5',  # 4.5 out of 5
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                try:
                    return float(match.group(1))
                except:
                    continue
        
        return None

    
    def normalize_item(self, raw_item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize scraped item to standard format with sentiment analysis.
        
        Args:
            raw_item: Raw scraped data
            
        Returns:
            Normalized data dict with standard fields and sentiment
        """
        content = raw_item.get('content', raw_item.get('text', ''))
        title = raw_item.get('title', '')
        
        # Analyze sentiment on content (or title if no content)
        text_to_analyze = content if content else title
        sentiment = self.analyze_sentiment(text_to_analyze)
        
        # Extract rating if present in metadata or text
        rating = raw_item.get('metadata', {}).get('rating')
        if not rating:
            rating = self.extract_rating_from_text(text_to_analyze)
        
        # Extract mention_date from published_at
        published_at = raw_item.get('published_at', datetime.utcnow())
        mention_date = published_at.date() if isinstance(published_at, datetime) else datetime.utcnow().date()
        
        return {
            'title': title,
            'content': content,
            'url': raw_item.get('url', ''),
            'author': raw_item.get('author', 'Unknown'),
            'mention_date': mention_date,
            'published_at': published_at,
            'scraped_at': datetime.utcnow(),
            'source_metadata': raw_item.get('metadata', {}),
            'matched_keywords': raw_item.get('matched_keywords', []),
            'sentiment_score': sentiment['score'],
            'sentiment_category': sentiment['category'],
            'rating': rating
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