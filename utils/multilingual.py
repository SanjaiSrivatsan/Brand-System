"""
Multilingual Support Utilities for Indian Context.
Handles Tamil, Hindi, and Hinglish (Hindi-English mix) content.

Uses FREE open-source libraries:
- langdetect for language detection
- googletrans (free, unofficial Google Translate API)
- textblob for sentiment analysis
"""

import logging
from typing import Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class MultilingualProcessor:
    """Process multilingual content common in Indian reviews."""
    
    def __init__(self):
        self.translator = None
        self.language_detector = None
        self._init_tools()
    
    def _init_tools(self):
        """Initialize NLP tools lazily."""
        try:
            from googletrans import Translator
            self.translator = Translator()
            logger.info("Translator initialized (using free googletrans)")
        except ImportError:
            logger.warning("googletrans not installed. Install: pip install googletrans==4.0.0-rc1")
        except Exception as e:
            logger.warning(f"Could not initialize translator: {str(e)}")
        
        try:
            from langdetect import detect, detect_langs
            self.language_detector = detect
            logger.info("Language detector initialized")
        except ImportError:
            logger.warning("langdetect not installed. Install: pip install langdetect")
    
    def process_text(self, text: str) -> Dict[str, str]:
        """
        Process multilingual text: detect language and translate if needed.
        
        Args:
            text: Input text (may be in Tamil, Hindi, English, or mix)
        
        Returns:
            Dict with original text, detected language, and English translation
        """
        if not text or not text.strip():
            return {
                'original': '',
                'language': 'unknown',
                'english': '',
                'needs_translation': False
            }
        
        result = {
            'original': text,
            'language': 'en',
            'english': text,
            'needs_translation': False
        }
        
        # Detect language
        if self.language_detector:
            try:
                detected_lang = self.language_detector(text)
                result['language'] = detected_lang
                
                # Translate if not English
                if detected_lang != 'en' and self.translator:
                    result['needs_translation'] = True
                    translated = self.translator.translate(text, src=detected_lang, dest='en')
                    result['english'] = translated.text
                    logger.debug(f"Translated {detected_lang} -> en: {text[:50]}...")
            except Exception as e:
                logger.warning(f"Language detection/translation failed: {str(e)}")
        
        return result
    
    def detect_hinglish_patterns(self, text: str) -> bool:
        """
        Detect Hinglish (Hindi-English mix) patterns.
        
        Common patterns:
        - "Yaar this place is superb"
        - "Bahut accha food"
        - "Ekdum mast dosa"
        """
        hinglish_keywords = [
            'yaar', 'bahut', 'accha', 'kya', 'hai', 'nahi', 
            'bilkul', 'ekdum', 'mast', 'bhai', 'dost',
            'zaroor', 'pakka', 'thik', 'badiya'
        ]
        
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in hinglish_keywords)
    
    def detect_tamil_english_mix(self, text: str) -> bool:
        """
        Detect Tamil-English mix (Tanglish).
        
        Common patterns:
        - "Romba nalla food"
        - "Semma taste"
        - "Super aaruche"
        """
        tamil_keywords = [
            'romba', 'nalla', 'semma', 'super', 'da', 'pa',
            'illa', 'iruku', 'irundhuchu', 'sapadu', 'saapaadu',
            'aaruche', 'taste', 'oru', 'konjam'
        ]
        
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in tamil_keywords)
    
    def normalize_indian_english(self, text: str) -> str:
        """
        Normalize Indian English variations.
        
        Examples:
        - "paisa vasool" -> "value for money"
        - "time pass" -> "waste of time"
        - "too much costly" -> "too expensive"
        """
        replacements = {
            'paisa vasool': 'value for money',
            'paisa-wasool': 'value for money',
            'timepass': 'waste of time',
            'time pass': 'waste of time',
            'too much costly': 'too expensive',
            'very costly': 'very expensive',
            'prepone': 'reschedule earlier',
            'out of station': 'out of town',
            'do the needful': 'take necessary action',
        }
        
        normalized = text.lower()
        for indian_phrase, standard_phrase in replacements.items():
            normalized = normalized.replace(indian_phrase, standard_phrase)
        
        return normalized


class SentimentAnalyzer:
    """Simple sentiment analysis for restaurant reviews."""
    
    def __init__(self):
        self.sentiment_tool = None
        self._init_sentiment()
    
    def _init_sentiment(self):
        """Initialize sentiment analysis tool."""
        try:
            from textblob import TextBlob
            self.sentiment_tool = TextBlob
            logger.info("Sentiment analyzer initialized (TextBlob)")
        except ImportError:
            logger.warning("textblob not installed. Install: pip install textblob")
            logger.info("After install, run: python -m textblob.download_corpora")
    
    def analyze(self, text: str) -> Dict[str, float]:
        """
        Analyze sentiment of text.
        
        Args:
            text: Review text
        
        Returns:
            Dict with polarity (-1 to 1) and subjectivity (0 to 1)
        """
        if not self.sentiment_tool:
            return {'polarity': 0.0, 'subjectivity': 0.0, 'category': 'neutral'}
        
        try:
            blob = self.sentiment_tool(text)
            polarity = blob.sentiment.polarity
            subjectivity = blob.sentiment.subjectivity
            
            # Categorize sentiment
            if polarity > 0.3:
                category = 'positive'
            elif polarity < -0.3:
                category = 'negative'
            else:
                category = 'neutral'
            
            return {
                'polarity': polarity,
                'subjectivity': subjectivity,
                'category': category
            }
        except Exception as e:
            logger.warning(f"Sentiment analysis failed: {str(e)}")
            return {'polarity': 0.0, 'subjectivity': 0.0, 'category': 'neutral'}
    
    def analyze_with_rating(self, text: str, rating: Optional[float] = None) -> Dict[str, float]:
        """
        Enhanced sentiment analysis using both text and rating.
        
        For restaurant reviews, rating is often more reliable than text sentiment.
        """
        sentiment = self.analyze(text)
        
        # If rating provided, use it to adjust sentiment
        if rating is not None:
            # Rating scale: 1-5 stars
            # Convert to -1 to 1 scale: (rating - 3) / 2
            rating_polarity = (rating - 3) / 2
            
            # Weighted average: 40% text sentiment, 60% rating
            combined_polarity = (sentiment['polarity'] * 0.4) + (rating_polarity * 0.6)
            
            sentiment['polarity'] = combined_polarity
            sentiment['rating_based'] = True
            
            # Recategorize
            if combined_polarity > 0.3:
                sentiment['category'] = 'positive'
            elif combined_polarity < -0.3:
                sentiment['category'] = 'negative'
            else:
                sentiment['category'] = 'neutral'
        
        return sentiment


# Utility functions for easy import
def translate_if_needed(text: str) -> str:
    """Quick function to translate non-English text."""
    processor = MultilingualProcessor()
    result = processor.process_text(text)
    return result['english']


def get_sentiment(text: str, rating: Optional[float] = None) -> float:
    """Quick function to get sentiment score."""
    analyzer = SentimentAnalyzer()
    result = analyzer.analyze_with_rating(text, rating)
    return result['polarity']
