#!/usr/bin/env python3
"""
FREE Brand Intelligence Pipeline
Runs only free web scraping sources → FREEBIS database

Usage:
    python run_free_pipeline.py
"""

import logging
import sys
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from utils.config_loader import ConfigLoader
from storage.dual_db_manager import DualDatabaseManager
from scrapers.base_scraper import BaseScraper
from scrapers.google_maps_scraper import GoogleMapsScraper
from scrapers.justdial_scraper import JustDialScraper
from scrapers.free_local_restaurant_scraper import FreeLocalRestaurantScraper
from scrapers.zomato_scraper import ZomatoScraper
from scrapers.tripadvisor_scraper import TripAdvisorScraper
from scrapers.twitter_nitter_scraper import TwitterNitterScraper
from scrapers.instagram_public_scraper import InstagramPublicScraper
from scrapers.facebook_public_scraper import FacebookPublicScraper
from scrapers.reddit_scraper import RedditScraper
from scrapers.google_cse_scraper import GoogleCSEScraper

logger = logging.getLogger(__name__)


class FreePipeline:
    """Manages FREE data collection pipeline (web scraping only)."""
    
    SCRAPER_CLASSES = {
        'google_maps_reviews': GoogleMapsScraper,
        'justdial_reviews': JustDialScraper,
        'zomato_reviews': ZomatoScraper,
        'food_blogs_rss': FreeLocalRestaurantScraper,
        'twitter_nitter': TwitterNitterScraper,
        'instagram_public': InstagramPublicScraper,
        'facebook_public': FacebookPublicScraper,
        'tripadvisor_reviews': TripAdvisorScraper,
        'reddit': RedditScraper,
        'google_cse': GoogleCSEScraper,
    }
    
    def __init__(self, config: dict, brands_config: dict):
        self.config = config
        self.brands_config = brands_config
        self.db_manager = DualDatabaseManager()
        self.free_sources = {}
        self._categorize_sources()
        
        print(f"\n{'='*60}")
        print("FREE Brand Intelligence Pipeline")
        print(f"{'='*60}")
        print(f"Brand: {brands_config['monitored_brand']['name']}")
        print(f"Free sources enabled: {len(self.free_sources)}")
        print(f"{'='*60}\n")
    
    def _categorize_sources(self):
        """Get free sources from configuration."""
        all_sources = self.config.get('data_sources', {})
        
        if 'free_sources' in all_sources:
            self.free_sources = all_sources['free_sources']
        else:
            for source_name, source_config in all_sources.items():
                if source_config.get('enabled', False) and source_config.get('is_free', True):
                    self.free_sources[source_name] = source_config
    
    def _extract_dates_from_mentions(self, mentions):
        """Extract dates from mention URLs."""
        from utils.date_extractor import URLDateExtractor
        
        extractor = URLDateExtractor(timeout=3)
        enhanced_mentions = []
        
        for mention in mentions:
            url = mention.get('url')
            
            if url:
                try:
                    date_result = extractor.extract_date(url)
                    mention['extracted_date'] = date_result.mention_date
                    mention['date_source'] = date_result.date_source
                    mention['date_confidence'] = date_result.confidence_level
                    mention['date_type'] = date_result.date_type
                    mention['date_extraction_method'] = date_result.extraction_method
                    mention['date_raw_value'] = date_result.raw_value
                except:
                    mention['extracted_date'] = None
                    mention['date_source'] = 'not_found'
                    mention['date_confidence'] = 'none'
                    mention['date_type'] = 'unknown'
                    mention['date_extraction_method'] = 'extraction_failed'
                    mention['date_raw_value'] = None
            else:
                mention['extracted_date'] = None
                mention['date_source'] = 'not_found'
                mention['date_confidence'] = 'none'
                mention['date_type'] = 'unknown'
                mention['date_extraction_method'] = 'no_url'
                mention['date_raw_value'] = None
            
            enhanced_mentions.append(mention)
        
        return enhanced_mentions
    
    def init_database(self):
        """Initialize FREEBIS database."""
        print("Initializing FREEBIS database...")
        self.db_manager.init_schema(is_free=True)
        
        brand_data = {
            'name': self.brands_config['monitored_brand']['name'],
            'aliases': self.brands_config['monitored_brand'].get('aliases', []),
            'keywords': self.brands_config['monitored_brand'].get('keywords', []),
            'location': self.brands_config['monitored_brand'].get('location', 'Chennai')
        }
        
        brand_id = self.db_manager.register_brand(brand_data, is_free=True)
        print(f"✓ Brand registered in FREEBIS (ID: {brand_id})")
        
        for source_name in self.free_sources:
            self.db_manager.register_source(source_name, source_name, self.free_sources[source_name], is_free=True)
        print(f"✓ {len(self.free_sources)} sources registered\n")
    
    def run(self):
        """Run all enabled free sources."""
        # Register sources first
        for source_name in self.free_sources:
            if self.free_sources[source_name].get('enabled', False):
                try:
                    self.db_manager.register_source(source_name, source_name, self.free_sources[source_name], is_free=True)
                except:
                    pass  # Already registered
        
        start_time = datetime.now()
        total_mentions = 0
        
        for source_name, source_config in self.free_sources.items():
            if not source_config.get('enabled', False):
                continue
            
            print(f"▶ Running: {source_name}")
            
            scraper_class = self.SCRAPER_CLASSES.get(source_name)
            if not scraper_class:
                print(f"  ⚠ No scraper found\n")
                continue
            
            try:
                scraper = scraper_class(source_config, self.brands_config)
                result = scraper.run()
                
                if result['status'] == 'success':
                    items = result.get('items', [])
                    
                    if items:
                        items_with_dates = self._extract_dates_from_mentions(items)
                        inserted = self.db_manager.insert_mentions(items_with_dates, source_name, is_free=True)
                        total_mentions += inserted
                        print(f"  ✓ Collected {len(items)} mentions, stored {inserted} new\n")
                    else:
                        print(f"  - No mentions found\n")
                else:
                    print(f"  ✗ Failed: {result.get('error', 'Unknown error')}\n")
                    
            except Exception as e:
                print(f"  ✗ Error: {str(e)}\n")
        
        execution_time = (datetime.now() - start_time).total_seconds()
        
        print(f"{'='*60}")
        print(f"Pipeline Complete")
        print(f"{'='*60}")
        print(f"Total mentions: {total_mentions}")
        print(f"Execution time: {execution_time:.1f}s")
        print(f"Database: FREEBIS")
        print(f"{'='*60}\n")


def setup_logging():
    """Configure clean logging."""
    # Disable all logging except critical errors
    logging.basicConfig(level=logging.ERROR, format='%(message)s')
    logging.getLogger('urllib3').setLevel(logging.ERROR)
    logging.getLogger('scrapers').setLevel(logging.ERROR)
    logging.getLogger('utils').setLevel(logging.ERROR)
    logging.getLogger('storage').setLevel(logging.ERROR)


def main():
    """Main entry point."""
    setup_logging()
    
    # Load configurations
    config_loader = ConfigLoader()
    full_config = config_loader.load()
    
    brands_config = full_config['brands']
    sources_config = full_config['sources']
    
    # Create and run pipeline
    pipeline = FreePipeline(sources_config, brands_config)
    pipeline.run()
    pipeline.db_manager.close_all()


if __name__ == "__main__":
    main()
