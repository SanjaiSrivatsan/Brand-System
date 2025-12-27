"""
Zomato Review Scraper for Indian Restaurant Monitoring.
Uses Selenium + BeautifulSoup for dynamic content - FREE, no API required.
Falls back to basic scraping if Selenium unavailable.
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from datetime import datetime
import logging
import time
from scrapers.base_scraper import BaseScraper

# Try importing Selenium - graceful fallback if not installed
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

logger = logging.getLogger(__name__)


class ZomatoScraper(BaseScraper):
    """Scrapes Zomato restaurant reviews using Selenium + web scraping."""
    
    def __init__(self, source_config: Dict[str, Any], brand_config: Dict[str, Any]):
        super().__init__(source_config, brand_config)
        self.restaurant_url = source_config.get('restaurant_url', '')
        self.rate_limit = source_config.get('rate_limit', 5)
        self.use_selenium = source_config.get('use_selenium', True) and SELENIUM_AVAILABLE
        self.headless = source_config.get('headless', True)
        self.user_agent = source_config.get('user_agent', 
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        self.headers = {
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
    
    def _get_selenium_driver(self):
        """Initialize Selenium WebDriver with Chrome."""
        try:
            chrome_options = Options()
            
            if self.headless:
                chrome_options.add_argument('--headless')
            
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_argument(f'user-agent={self.user_agent}')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            # Try to use webdriver-manager for automatic driver management
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
                driver = webdriver.Chrome(service=service, options=chrome_options)
            except:
                # Fallback: assume chromedriver is in PATH
                driver = webdriver.Chrome(options=chrome_options)
            
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            return driver
        except Exception as e:
            logger.error(f"Failed to initialize Selenium driver: {str(e)}")
            return None
    
    def scrape(self) -> List[Dict[str, Any]]:
        """Scrape Zomato restaurant reviews using Selenium or fallback to requests."""
        if not self.restaurant_url:
            logger.error("Zomato restaurant URL not configured")
            return []
        
        # Try Selenium first, fallback to requests
        if self.use_selenium and SELENIUM_AVAILABLE:
            return self._scrape_with_selenium()
        else:
            if not SELENIUM_AVAILABLE:
                logger.warning("Selenium not available, using basic scraping (may return 0 results)")
            return self._scrape_with_requests()
    
    def _scrape_with_selenium(self) -> List[Dict[str, Any]]:
        """Scrape using Selenium for dynamic content."""
        driver = None
        all_items = []
        
        try:
            logger.info(f"Fetching Zomato reviews with Selenium from: {self.restaurant_url}")
            
            driver = self._get_selenium_driver()
            if not driver:
                logger.warning("Selenium driver failed, falling back to requests")
                return self._scrape_with_requests()
            
            # Navigate to restaurant page
            reviews_url = self.restaurant_url.rstrip('/') + '/reviews'
            driver.get(reviews_url)
            
            # Wait for reviews to load
            time.sleep(5)  # Wait for dynamic content
            
            # Scroll to load more reviews
            for _ in range(3):  # Scroll 3 times
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
            
            # Get page source and parse
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # Parse reviews with updated selectors
            all_items = self._parse_reviews(soup, reviews_url)
            
            logger.info(f"Successfully scraped {len(all_items)} reviews with Selenium")
            
        except Exception as e:
            logger.error(f"Error in Selenium scraping: {str(e)}")
            # Fallback to requests
            all_items = self._scrape_with_requests()
        finally:
            if driver:
                driver.quit()
        
        return all_items
    
    def _scrape_with_requests(self) -> List[Dict[str, Any]]:
        """Fallback scraping using requests (may not work for dynamic content)."""
        all_items = []
        
        try:
            logger.info(f"Fetching Zomato reviews from: {self.restaurant_url}")
            
            reviews_url = self.restaurant_url.rstrip('/') + '/reviews'
            
            time.sleep(self.rate_limit)
            response = requests.get(reviews_url, headers=self.headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            all_items = self._parse_reviews(soup, reviews_url)
            
            logger.info(f"Successfully scraped {len(all_items)} reviews with requests")
            
        except requests.RequestException as e:
            logger.error(f"Error fetching Zomato page: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in Zomato scraper: {str(e)}", exc_info=True)
        
        return all_items
    
    def _parse_reviews(self, soup: BeautifulSoup, url: str) -> List[Dict[str, Any]]:
        """Parse reviews from BeautifulSoup object."""
        all_items = []
        
        # Try multiple selector strategies (Zomato's structure changes)
        review_containers = (
            soup.find_all('div', {'data-review-id': True}) or
            soup.find_all('div', class_=['reviews-container']) or
            soup.find_all('article') or
            soup.find_all('div', class_=['sc-1s0saks-17'])  # Updated class name
        )
        
        logger.info(f"Found {len(review_containers)} reviews on page")
        
        for review in review_containers[:20]:  # Limit to 20 reviews per run
            try:
                # Extract review text - try multiple selectors
                text_elem = (
                    review.find('div', class_=['rev-text', 'review-text']) or
                    review.find('p') or
                    review.find('div', string=True)
                )
                review_text = text_elem.get_text(strip=True) if text_elem else ''
                
                if not review_text or len(review_text) < 10:
                    continue
                
                # Extract rating
                rating_elem = review.find('div', attrs={'aria-label': True, 'role': 'img'})
                if not rating_elem:
                    rating_elem = review.find('div', class_=['rating-popup', 'talign-left'])
                
                rating = 'N/A'
                if rating_elem:
                    # Check aria-label for rating
                    aria_label = rating_elem.get('aria-label', '')
                    if 'rating' in aria_label.lower():
                        rating = aria_label
                    else:
                        rating = rating_elem.get_text(strip=True)
                
                # Extract reviewer name
                author_elem = (
                    review.find('a', class_=['ui', 'header']) or
                    review.find('div', class_=['reviewer-name']) or
                    review.find('h4')
                )
                author = author_elem.get_text(strip=True) if author_elem else 'Anonymous'
                
                # Extract date
                date_elem = review.find('time') or review.find('div', class_=['time'])
                review_date = ''
                if date_elem:
                    review_date = date_elem.get('datetime', '') or date_elem.get_text(strip=True)
                
                # Build item
                item = {
                    'title': f"Zomato Review by {author}",
                    'content': review_text,
                    'url': url,
                    'author': author,
                    'published_at': self._parse_zomato_date(review_date),
                    'matched_keywords': ['Geetham Veg Restaurant'],  # All reviews from page are relevant
                    'metadata': {
                        'source': 'zomato',
                        'rating': rating,
                        'review_date': review_date,
                        'platform': 'Zomato',
                        'sentiment_indicator': self._rating_to_sentiment(rating)
                    }
                }
                
                normalized = self.normalize_item(item)
                all_items.append(normalized)
            
            except Exception as e:
                logger.warning(f"Error parsing individual Zomato review: {str(e)}")
                continue
        
        return all_items
    
    def _parse_zomato_date(self, date_str: str) -> datetime:
        """Parse Zomato date string to datetime."""
        # Zomato uses relative dates: "2 days ago", "1 week ago", etc.
        try:
            from dateutil.relativedelta import relativedelta
            
            date_str = date_str.lower().strip()
            now = datetime.utcnow()
            
            if 'today' in date_str or 'hours ago' in date_str:
                return now
            elif 'yesterday' in date_str or '1 day ago' in date_str:
                return now - relativedelta(days=1)
            elif 'days ago' in date_str:
                days = int(date_str.split()[0])
                return now - relativedelta(days=days)
            elif 'week ago' in date_str or '1 week ago' in date_str:
                return now - relativedelta(weeks=1)
            elif 'weeks ago' in date_str:
                weeks = int(date_str.split()[0])
                return now - relativedelta(weeks=weeks)
            elif 'month ago' in date_str or '1 month ago' in date_str:
                return now - relativedelta(months=1)
            elif 'months ago' in date_str:
                months = int(date_str.split()[0])
                return now - relativedelta(months=months)
            else:
                return now
        except:
            return datetime.utcnow()
    
    def _rating_to_sentiment(self, rating: str) -> str:
        """Convert Zomato rating to sentiment indicator."""
        try:
            # Zomato uses 1-5 scale
            rating_num = float(rating.split()[0])
            if rating_num >= 4.0:
                return 'positive'
            elif rating_num >= 3.0:
                return 'neutral'
            else:
                return 'negative'
        except:
            return 'unknown'
