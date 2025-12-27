"""
JustDial Review Scraper for Indian Restaurant Monitoring.
Uses web scraping (BeautifulSoup) - FREE, no API required.
JustDial is a popular Indian business directory with reviews.
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from datetime import datetime
import logging
import time
import re
from scrapers.base_scraper import BaseScraper

logger = logging.getLogger(__name__)


class JustDialScraper(BaseScraper):
    """Scrapes JustDial restaurant reviews using web scraping."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        self.listing_url = source_config.get('listing_url', '')
        self.rate_limit = source_config.get('rate_limit', 5)
        self.user_agent = source_config.get('user_agent', 
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        self.headers = {
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Referer': 'https://www.justdial.com/'
        }
    
    def scrape(self) -> List[Dict[str, Any]]:
        """Scrape JustDial restaurant reviews and ratings."""
        if not self.listing_url:
            logger.error("JustDial listing URL not configured")
            return []
        
        all_items = []
        
        try:
            logger.info(f"Fetching JustDial listing from: {self.listing_url}")
            
            # Respectful scraping with rate limiting
            time.sleep(self.rate_limit)
            response = requests.get(self.listing_url, headers=self.headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Parse reviews from JustDial
            # JustDial has both reviews and ratings
            reviews = self._extract_reviews(soup)
            ratings = self._extract_ratings(soup)
            
            # Combine reviews and ratings
            all_items.extend(reviews)
            all_items.extend(ratings)
            
            logger.info(f"Successfully scraped {len(all_items)} items from JustDial")
            
        except requests.RequestException as e:
            logger.error(f"Error fetching JustDial page: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in JustDial scraper: {str(e)}", exc_info=True)
        
        return all_items
    
    def _extract_reviews(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract detailed reviews from JustDial."""
        reviews = []
        
        # Try multiple selectors for reviews
        review_containers = (
            soup.find_all('li', class_=['rlist']) or
            soup.find_all('div', class_=['review-section']) or
            soup.find_all('div', attrs={'data-review': True})
        )
        
        logger.info(f"Found {len(review_containers)} review containers")
        
        for review in review_containers[:20]:  # Limit to 20 reviews
            try:
                # Extract review text
                text_elem = (
                    review.find('p', class_=['newreview']) or
                    review.find('div', class_=['review-text']) or
                    review.find('span', class_=['lng_cmt'])
                )
                review_text = text_elem.get_text(strip=True) if text_elem else ''
                
                if not review_text or len(review_text) < 10:
                    continue
                
                # Extract rating
                rating_elem = review.find('span', class_=['green-box', 'star'])
                rating = rating_elem.get_text(strip=True) if rating_elem else 'N/A'
                
                # Extract reviewer name
                author_elem = (
                    review.find('span', class_=['rname']) or
                    review.find('div', class_=['reviewer-name'])
                )
                author = author_elem.get_text(strip=True) if author_elem else 'Anonymous'
                
                # Extract date
                date_elem = review.find('span', class_=['rdate', 'review-date'])
                review_date = date_elem.get_text(strip=True) if date_elem else ''
                
                # Build item
                item = {
                    'title': f"JustDial Review by {author}",
                    'content': review_text,
                    'url': self.listing_url,
                    'author': author,
                    'published_at': self._parse_justdial_date(review_date),
                    'matched_keywords': ['Geetham Veg Restaurant'],
                    'metadata': {
                        'source': 'justdial',
                        'rating': rating,
                        'review_date': review_date,
                        'platform': 'JustDial',
                        'sentiment_indicator': self._rating_to_sentiment(rating)
                    }
                }
                
                normalized = self.normalize_item(item)
                reviews.append(normalized)
            
            except Exception as e:
                logger.warning(f"Error parsing individual JustDial review: {str(e)}")
                continue
        
        return reviews
    
    def _extract_ratings(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Extract rating summaries and comments from JustDial."""
        ratings = []
        
        # Extract overall rating and count
        rating_summary = soup.find('span', class_=['rate'])
        rating_count = soup.find('span', class_=['rt_count', 'count'])
        
        if rating_summary and rating_count:
            overall_rating = rating_summary.get_text(strip=True)
            count = rating_count.get_text(strip=True)
            
            item = {
                'title': f"JustDial Overall Rating: {overall_rating}",
                'content': f"Restaurant has {overall_rating} rating based on {count} reviews on JustDial",
                'url': self.listing_url,
                'author': 'JustDial',
                'published_at': datetime.utcnow(),
                'matched_keywords': ['Geetham Veg Restaurant'],
                'metadata': {
                    'source': 'justdial',
                    'rating': overall_rating,
                    'review_count': count,
                    'platform': 'JustDial',
                    'type': 'rating_summary'
                }
            }
            
            normalized = self.normalize_item(item)
            ratings.append(normalized)
        
        # Extract quick ratings (thumbs up/down without detailed reviews)
        quick_ratings = soup.find_all('div', class_=['quick-rating', 'user-rating'])
        
        for rating in quick_ratings[:10]:
            try:
                # Extract rating value
                rating_val = rating.find('span', class_=['star', 'rating-value'])
                rating_text = rating_val.get_text(strip=True) if rating_val else ''
                
                # Extract user comment if any
                comment_elem = rating.find('span', class_=['comment'])
                comment = comment_elem.get_text(strip=True) if comment_elem else 'No comment'
                
                if comment and len(comment) > 5:
                    item = {
                        'title': f"JustDial Quick Rating: {rating_text}",
                        'content': comment,
                        'url': self.listing_url,
                        'author': 'User',
                        'published_at': datetime.utcnow(),
                        'matched_keywords': ['Geetham Veg Restaurant'],
                        'metadata': {
                            'source': 'justdial',
                            'rating': rating_text,
                            'platform': 'JustDial',
                            'type': 'quick_rating'
                        }
                    }
                    
                    normalized = self.normalize_item(item)
                    ratings.append(normalized)
            
            except Exception as e:
                logger.warning(f"Error parsing quick rating: {str(e)}")
                continue
        
        return ratings
    
    def _parse_justdial_date(self, date_str: str) -> datetime:
        """Parse JustDial date string to datetime."""
        try:
            date_str = date_str.lower().strip()
            now = datetime.utcnow()
            
            # JustDial uses formats like "2 days ago", "1 week ago", or actual dates
            if 'today' in date_str or 'hours ago' in date_str:
                return now
            elif 'yesterday' in date_str:
                return now.replace(hour=0, minute=0, second=0, microsecond=0) - datetime.timedelta(days=1)
            elif 'days ago' in date_str:
                days = int(re.search(r'\d+', date_str).group())
                return now - datetime.timedelta(days=days)
            elif 'week' in date_str:
                weeks = 1
                if re.search(r'\d+', date_str):
                    weeks = int(re.search(r'\d+', date_str).group())
                return now - datetime.timedelta(weeks=weeks)
            elif 'month' in date_str:
                # Approximate: 30 days per month
                months = 1
                if re.search(r'\d+', date_str):
                    months = int(re.search(r'\d+', date_str).group())
                return now - datetime.timedelta(days=months * 30)
            else:
                # Try parsing actual date formats
                for fmt in ['%d-%m-%Y', '%d/%m/%Y', '%Y-%m-%d']:
                    try:
                        return datetime.strptime(date_str, fmt)
                    except:
                        continue
                return now
        except Exception as e:
            logger.debug(f"Error parsing date '{date_str}': {str(e)}")
            return datetime.utcnow()
    
    def _rating_to_sentiment(self, rating: str) -> str:
        """Convert JustDial rating to sentiment indicator."""
        try:
            # JustDial uses 1-5 scale
            rating_num = float(re.search(r'\d+\.?\d*', rating).group())
            if rating_num >= 4.0:
                return 'positive'
            elif rating_num >= 3.0:
                return 'neutral'
            else:
                return 'negative'
        except:
            return 'unknown'
