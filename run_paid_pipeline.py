#!/usr/bin/env python3
"""
PAID Brand Intelligence Pipeline
Runs only paid API sources → PAIDBIS database

Usage:
    python run_paid_pipeline.py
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
from scrapers.newsapi_scraper import NewsAPIScraper
from scrapers.youtube_scraper import YouTubeScraper
from scrapers.serper_api_scraper import SerperAPIScraper
from scrapers.searchapi_scraper import SearchAPIScraper
from scrapers.serpapi_scraper import SerpApiScraper

logger = logging.getLogger(__name__)


class PaidPipeline:
    """Manages PAID data collection pipeline (API sources only)."""
    
    SCRAPER_CLASSES = {
        'serper_api': SerperAPIScraper,
        'searchapi': SearchAPIScraper,
        'serpapi': SerpApiScraper,
        'youtube_mentions': YouTubeScraper,
        'news_api': NewsAPIScraper,
    }
    
    def __init__(self, config: dict, brands_config: dict):
        self.config = config
        self.brands_config = brands_config
        self.db_manager = DualDatabaseManager()
        self.paid_sources = {}
        self._categorize_sources()
        
        print(f"\n{'='*60}")
        print("PAID Brand Intelligence Pipeline")
        print(f"{'='*60}")
        print(f"Brand: {brands_config['monitored_brand']['name']}")
        print(f"Paid sources enabled: {len(self.paid_sources)}")
        print(f"{'='*60}\n")
    
    def _categorize_sources(self):
        """Get paid sources from configuration."""
        all_sources = self.config.get('data_sources', {})
        
        if 'paid_sources' in all_sources:
            self.paid_sources = all_sources['paid_sources']
        else:
            for source_name, source_config in all_sources.items():
                if source_config.get('enabled', False) and not source_config.get('is_free', True):
                    self.paid_sources[source_name] = source_config
    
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
        """Initialize PAIDBIS database."""
        print("Initializing PAIDBIS database...")
        self.db_manager.init_schema(is_free=False)
        
        brand_data = {
            'name': self.brands_config['monitored_brand']['name'],
            'aliases': self.brands_config['monitored_brand'].get('aliases', []),
            'keywords': self.brands_config['monitored_brand'].get('keywords', []),
            'location': self.brands_config['monitored_brand'].get('location', 'Chennai')
        }
        
        brand_id = self.db_manager.register_brand(brand_data, is_free=False)
        print(f"✓ Brand registered in PAIDBIS (ID: {brand_id})")
        
        for source_name in self.paid_sources:
            self.db_manager.register_source(source_name, source_name, self.paid_sources[source_name], is_free=False)
        print(f"✓ {len(self.paid_sources)} sources registered\n")
    
    def run(self):
        """Run all enabled paid sources."""
        # Register sources first
        for source_name in self.paid_sources:
            if self.paid_sources[source_name].get('enabled', False):
                try:
                    self.db_manager.register_source(source_name, source_name, self.paid_sources[source_name], is_free=False)
                except:
                    pass  # Already registered
        
        start_time = datetime.now()
        total_mentions = 0
        
        for source_name, source_config in self.paid_sources.items():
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
                        inserted = self.db_manager.insert_mentions(items_with_dates, source_name, is_free=False)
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
        print(f"Database: PAIDBIS")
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
    pipeline = PaidPipeline(sources_config, brands_config)
    pipeline.run()
    pipeline.db_manager.close_all()


if __name__ == "__main__":
    main()
