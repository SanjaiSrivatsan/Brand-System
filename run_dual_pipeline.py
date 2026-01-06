#!/usr/bin/env python3
"""
Dual-Stage Brand Intelligence Pipeline
Stage 1: FREE sources (web scraping) → FREEBIS database
Stage 2: PAID sources (APIs) → PAIDBIS database

Usage:
    python run_dual_pipeline.py               # Run both stages
    python run_dual_pipeline.py --free-only   # Run only free sources
    python run_dual_pipeline.py --paid-only   # Run only paid sources
    python run_dual_pipeline.py --init-db     # Initialize both databases
"""

import argparse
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
from utils.date_extractor import extract_date_from_url
from scrapers.base_scraper import BaseScraper
from scrapers.google_maps_scraper import GoogleMapsScraper
from scrapers.justdial_scraper import JustDialScraper
from scrapers.google_search_scraper import GoogleSearchScraper
from scrapers.newsapi_scraper import NewsAPIScraper
from scrapers.youtube_scraper import YouTubeScraper
from scrapers.rss_scraper import RSSFeedScraper
from scrapers.free_local_restaurant_scraper import FreeLocalRestaurantScraper
from scrapers.serper_api_scraper import SerperAPIScraper
from scrapers.searchapi_scraper import SearchAPIScraper
from scrapers.serpapi_scraper import SerpApiScraper
from scrapers.zomato_scraper import ZomatoScraper
from scrapers.tripadvisor_scraper import TripAdvisorScraper
from scrapers.twitter_nitter_scraper import TwitterNitterScraper
from scrapers.instagram_public_scraper import InstagramPublicScraper
from scrapers.facebook_public_scraper import FacebookPublicScraper
from scrapers.reddit_scraper import RedditScraper
from scrapers.google_cse_scraper import GoogleCSEScraper

logger = logging.getLogger(__name__)


class DualPipeline:
    """
    Manages a two-stage data collection pipeline:
    1. Free sources (web scraping) → FREEBIS
    2. Paid sources (APIs) → PAIDBIS
    """
    
    # Map source types to scraper classes
    SCRAPER_CLASSES = {
        # Free sources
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
        
        # Paid sources
        'serper_api': SerperAPIScraper,
        'searchapi': SearchAPIScraper,
        'serpapi': SerpApiScraper,
        'youtube_mentions': YouTubeScraper,
        'news_api': NewsAPIScraper,
        'google_search': GoogleSearchScraper,
    }
    
    def __init__(self, config: dict, brands_config: dict):
        """
        Initialize the dual pipeline.
        
        Args:
            config: System configuration (sources, etc.)
            brands_config: Brand configuration
        """
        self.config = config
        self.brands_config = brands_config
        self.db_manager = DualDatabaseManager()
        
        # Categorize sources
        self.free_sources = {}
        self.paid_sources = {}
        
        self._categorize_sources()
        
        logger.info("Dual pipeline initialized")
        logger.info(f"Free sources: {len(self.free_sources)}")
        logger.info(f"Paid sources: {len(self.paid_sources)}")
    
    def _categorize_sources(self):
        """Categorize sources into free and paid based on configuration."""
        all_sources = self.config.get('data_sources', {})
        
        # Check for nested structure (free_sources, paid_sources)
        if 'free_sources' in all_sources:
            self.free_sources = all_sources['free_sources']
        
        if 'paid_sources' in all_sources:
            self.paid_sources = all_sources['paid_sources']
        
        # Fallback: categorize by is_free flag
        if not self.free_sources and not self.paid_sources:
            for source_name, source_config in all_sources.items():
                if source_config.get('enabled', False):
                    if source_config.get('is_free', True):
                        self.free_sources[source_name] = source_config
                    else:
                        self.paid_sources[source_name] = source_config
    
    def _extract_dates_from_mentions(self, mentions):
        """
        Extract dates from mention URLs using the date extractor.
        
        Args:
            mentions: List of mention dictionaries
            
        Returns:
            List of mentions with date extraction fields added
        """
        from utils.date_extractor import URLDateExtractor
        
        # Create extractor with short timeout to prevent blocking
        extractor = URLDateExtractor(timeout=3)
        enhanced_mentions = []
        
        for mention in mentions:
            url = mention.get('url')
            
            # Only extract if URL exists
            if url:
                try:
                    date_result = extractor.extract_date(url)
                    
                    # Add date extraction fields
                    mention['extracted_date'] = date_result.mention_date
                    mention['date_source'] = date_result.date_source
                    mention['date_confidence'] = date_result.confidence_level
                    mention['date_type'] = date_result.date_type
                    mention['date_extraction_method'] = date_result.extraction_method
                    mention['date_raw_value'] = date_result.raw_value
                    
                except Exception as e:
                    logger.debug(f"Date extraction failed for {url}: {str(e)}")
                    # Add None values if extraction fails
                    mention['extracted_date'] = None
                    mention['date_source'] = 'not_found'
                    mention['date_confidence'] = 'none'
                    mention['date_type'] = 'unknown'
                    mention['date_extraction_method'] = 'extraction_failed'
                    mention['date_raw_value'] = None
            else:
                # No URL, add None values
                mention['extracted_date'] = None
                mention['date_source'] = 'not_found'
                mention['date_confidence'] = 'none'
                mention['date_type'] = 'unknown'
                mention['date_extraction_method'] = 'no_url'
                mention['date_raw_value'] = None
            
            enhanced_mentions.append(mention)
        
        return enhanced_mentions
    
    def init_databases(self):
        """Initialize both FREEBIS and PAIDBIS databases."""
        logger.info("=" * 60)
        logger.info("Initializing databases...")
        logger.info("=" * 60)
        
        # Initialize FREEBIS
        logger.info("Initializing FREEBIS schema...")
        self.db_manager.init_schema(is_free=True)
        
        # Initialize PAIDBIS
        logger.info("Initializing PAIDBIS schema...")
        self.db_manager.init_schema(is_free=False)
        
        # Register brand in both databases
        brand_data = {
            'name': self.brands_config['monitored_brand']['name'],
            'aliases': self.brands_config['monitored_brand'].get('aliases', []),
            'keywords': self.brands_config['monitored_brand'].get('keywords', []),
            'location': self.brands_config['monitored_brand'].get('location', 'Chennai')
        }
        
        logger.info(f"Registering brand: {brand_data['name']}")
        freebis_brand_id = self.db_manager.register_brand(brand_data, is_free=True)
        paidbis_brand_id = self.db_manager.register_brand(brand_data, is_free=False)
        
        logger.info(f"[OK] Brand registered - FREEBIS ID: {freebis_brand_id}, PAIDBIS ID: {paidbis_brand_id}")
        
        # Register data sources
        logger.info("Registering free data sources in FREEBIS...")
        for source_name in self.free_sources:
            self.db_manager.register_source(
                source_name, 
                source_name, 
                self.free_sources[source_name],
                is_free=True
            )
        
        logger.info("Registering paid data sources in PAIDBIS...")
        for source_name in self.paid_sources:
            self.db_manager.register_source(
                source_name,
                source_name,
                self.paid_sources[source_name],
                is_free=False
            )
        
        logger.info("[OK] Database initialization completed!")
    
    def run_free_sources(self):
        """Run Stage 1: Free web scraping sources → FREEBIS"""
        logger.info("=" * 60)
        logger.info("STAGE 1: Running FREE sources (Web Scraping)")
        logger.info("Target Database: FREEBIS")
        logger.info("=" * 60)
        
        total_mentions = 0
        
        for source_name, source_config in self.free_sources.items():
            if not source_config.get('enabled', False):
                logger.info(f"Skipping disabled source: {source_name}")
                continue
            
            logger.info(f"\n--- Running {source_name} ---")
            
            scraper_class = self.SCRAPER_CLASSES.get(source_name)
            if not scraper_class:
                logger.warning(f"No scraper found for {source_name}")
                continue
            
            try:
                scraper = scraper_class(source_config, self.brands_config)
                result = scraper.run()
                
                if result['status'] == 'success':
                    items = result.get('items', [])
                    logger.info(f"Collected {len(items)} mentions from {source_name}")
                    
                    # Extract dates from URLs
                    items_with_dates = self._extract_dates_from_mentions(items)
                    
                    # Store in FREEBIS
                    if items_with_dates:
                        inserted = self.db_manager.insert_mentions(
                            items_with_dates,
                            source_name,
                            is_free=True
                        )
                        total_mentions += inserted
                        logger.info(f"[OK] Stored {inserted} mentions in FREEBIS")
                else:
                    logger.error(f"Scraper {source_name} failed: {result.get('error')}")
                    
            except Exception as e:
                logger.error(f"Error running {source_name}: {str(e)}", exc_info=True)
        
        logger.info("=" * 60)
        logger.info(f"STAGE 1 COMPLETE: {total_mentions} mentions stored in FREEBIS")
        logger.info("=" * 60)
        
        return total_mentions
    
    def run_paid_sources(self):
        """Run Stage 2: Paid API sources → PAIDBIS"""
        logger.info("=" * 60)
        logger.info("STAGE 2: Running PAID sources (APIs)")
        logger.info("Target Database: PAIDBIS")
        logger.info("=" * 60)
        
        total_mentions = 0
        
        for source_name, source_config in self.paid_sources.items():
            if not source_config.get('enabled', False):
                logger.info(f"Skipping disabled source: {source_name}")
                continue
            
            logger.info(f"\n--- Running {source_name} ---")
            
            scraper_class = self.SCRAPER_CLASSES.get(source_name)
            if not scraper_class:
                logger.warning(f"No scraper found for {source_name}")
                continue
            
            try:
                scraper = scraper_class(source_config, self.brands_config)
                result = scraper.run()
                
                if result['status'] == 'success':
                    items = result.get('items', [])
                    logger.info(f"Collected {len(items)} mentions from {source_name}")
                    
                    # Extract dates from URLs
                    items_with_dates = self._extract_dates_from_mentions(items)
                    
                    # Store in PAIDBIS
                    if items_with_dates:
                        inserted = self.db_manager.insert_mentions(
                            items_with_dates,
                            source_name,
                            is_free=False
                        )
                        total_mentions += inserted
                        logger.info(f"[OK] Stored {inserted} mentions in PAIDBIS")
                else:
                    logger.error(f"Scraper {source_name} failed: {result.get('error')}")
                    
            except Exception as e:
                logger.error(f"Error running {source_name}: {str(e)}", exc_info=True)
        
        logger.info("=" * 60)
        logger.info(f"STAGE 2 COMPLETE: {total_mentions} mentions stored in PAIDBIS")
        logger.info("=" * 60)
        
        return total_mentions
    
    def run_full_pipeline(self):
        """Run both stages: free sources then paid sources."""
        logger.info("=" * 60)
        logger.info("DUAL PIPELINE - FULL RUN")
        logger.info(f"Brand: {self.brands_config['monitored_brand']['name']}")
        logger.info("=" * 60)
        
        start_time = datetime.now()
        
        # Stage 1: Free sources
        free_mentions = self.run_free_sources()
        
        # Stage 2: Paid sources
        paid_mentions = self.run_paid_sources()
        
        # Summary
        execution_time = (datetime.now() - start_time).total_seconds()
        
        logger.info("\n" + "=" * 60)
        logger.info("PIPELINE EXECUTION SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Free Sources (FREEBIS):  {free_mentions} mentions")
        logger.info(f"Paid Sources (PAIDBIS):  {paid_mentions} mentions")
        logger.info(f"Total Mentions:          {free_mentions + paid_mentions}")
        logger.info(f"Execution Time:          {execution_time:.2f} seconds")
        logger.info("=" * 60)


def setup_logging():
    """Configure logging for the pipeline."""
    log_dir = Path('logs')
    log_dir.mkdir(exist_ok=True)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    
    # File handler
    log_file = log_dir / f"dual_pipeline_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    file_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s'
    )
    file_handler.setFormatter(file_formatter)
    
    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)


def main():
    """Main entry point for the dual pipeline."""
    parser = argparse.ArgumentParser(description='Dual-Stage Brand Intelligence Pipeline')
    parser.add_argument('--free-only', action='store_true', help='Run only free sources')
    parser.add_argument('--paid-only', action='store_true', help='Run only paid sources')
    parser.add_argument('--init-db', action='store_true', help='Initialize databases')
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging()
    
    # Load configurations
    logger.info("Loading configurations...")
    config_loader = ConfigLoader()
    full_config = config_loader.load()
    
    brands_config = full_config['brands']
    sources_config = full_config['sources']
    
    # Create pipeline
    pipeline = DualPipeline(sources_config, brands_config)
    
    # Execute based on arguments
    if args.init_db:
        pipeline.init_databases()
    elif args.free_only:
        pipeline.run_free_sources()
    elif args.paid_only:
        pipeline.run_paid_sources()
    else:
        pipeline.run_full_pipeline()
    
    # Cleanup
    pipeline.db_manager.close_all()


if __name__ == "__main__":
    main()
