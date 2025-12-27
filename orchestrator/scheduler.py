"""
Orchestrator for scheduling and coordinating scraping jobs.
Uses APScheduler for cron-based job scheduling.
Adapted for single-brand Indian retail monitoring.
"""

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from typing import Dict, Any, List
import logging
from datetime import datetime

# Import available scrapers
from scrapers.rss_scraper import RSSFeedScraper

# NEW: Indian data source scrapers
try:
    from scrapers.zomato_scraper import ZomatoScraper
except ImportError:
    ZomatoScraper = None
    logging.getLogger(__name__).warning("ZomatoScraper not available")

try:
    from scrapers.google_maps_scraper import GoogleMapsScraper
except ImportError:
    GoogleMapsScraper = None
    logging.getLogger(__name__).warning("GoogleMapsScraper not available")

try:
    from scrapers.justdial_scraper import JustDialScraper
except ImportError:
    JustDialScraper = None
    logging.getLogger(__name__).warning("JustDialScraper not available")

try:
    from scrapers.google_search_scraper import GoogleSearchScraper
except ImportError:
    GoogleSearchScraper = None
    logging.getLogger(__name__).warning("GoogleSearchScraper not available")

try:
    from scrapers.newsapi_scraper import NewsAPIScraper
except ImportError:
    NewsAPIScraper = None
    logging.getLogger(__name__).warning("NewsAPIScraper not available")

try:
    from scrapers.youtube_scraper import YouTubeScraper
except ImportError:
    YouTubeScraper = None
    logging.getLogger(__name__).warning("YouTubeScraper not available")

from storage.db_manager import DatabaseManager
from storage.json_backup import JSONBackupStorage

logger = logging.getLogger(__name__)


class ScraperOrchestrator:
    """Orchestrates scraping jobs with scheduling and error handling."""
    
    SCRAPER_CLASSES = {
        # RSS scrapers
        'rss': RSSFeedScraper,
        'food_blogs_rss': RSSFeedScraper,
        'local_news_rss': RSSFeedScraper,
        'restaurant_reviews_rss': RSSFeedScraper,
        
        # Indian retail scrapers
        'zomato_reviews': ZomatoScraper,
        'google_maps_reviews': GoogleMapsScraper,
        'justdial_reviews': JustDialScraper,
        'google_search': GoogleSearchScraper,
        'news_api': NewsAPIScraper,
        'youtube_mentions': YouTubeScraper,
    }
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize orchestrator.
        
        Args:
            config: Full system configuration (brands + sources)
        """
        self.config = config
        self.brands_config = config['brands']
        self.sources_config = config['sources']['data_sources']
        
        # Initialize storage
        try:
            self.db = DatabaseManager()
            self.db.init_schema()
            self.use_db = True
            logger.info("PostgreSQL storage initialized")
        except Exception as e:
            logger.warning(f"PostgreSQL unavailable, using JSON fallback: {str(e)}")
            self.db = None
            self.use_db = False
        
        self.json_storage = JSONBackupStorage()
        
        # Initialize scheduler
        self.scheduler = BlockingScheduler()
        
        # Setup brands and sources in DB
        if self.use_db:
            self._init_brands()
            self._init_sources()
    
    def _init_brands(self):
        """Initialize single monitored brand in database (no competitors)."""
        brand = self.brands_config['monitored_brand']
        self.db.insert_brand(
            name=brand['name'],
            brand_type='monitored',  # Single brand type
            aliases=brand.get('aliases', []),
            keywords=brand.get('keywords', [])
        )
    
    def _init_sources(self):
        """Initialize data sources in database."""
        for source_type, source_config in self.sources_config.items():
            if source_config.get('deprecated', False):
                continue
            
            self.db.insert_source(
                source_name=source_type,
                source_type=source_type,
                enabled=source_config.get('enabled', True),
                config=source_config
            )
    
    def schedule_jobs(self):
        """Schedule all enabled scraping jobs."""
        for source_type, source_config in self.sources_config.items():
            if not source_config.get('enabled', True):
                logger.info(f"Skipping disabled source: {source_type}")
                continue
            
            if source_config.get('deprecated', False):
                logger.info(f"Skipping deprecated source: {source_type}")
                continue
            
            # Check if scraper class exists
            if source_type not in self.SCRAPER_CLASSES:
                logger.warning(f"Skipping unknown scraper type '{source_type}' - no implementation found")
                continue
            
            schedule = source_config.get('schedule')
            if not schedule:
                logger.warning(f"No schedule defined for {source_type}")
                continue
            
            # Add scheduled job
            try:
                self.scheduler.add_job(
                    func=self.run_scraper,
                    trigger=CronTrigger.from_crontab(schedule),
                    args=[source_type, source_config],
                    id=f"scraper_{source_type}",
                    name=f"{source_type.upper()} Scraper",
                    replace_existing=True
                )
                logger.info(f"Scheduled {source_type} scraper: {schedule}")
            except Exception as e:
                logger.error(f"Failed to schedule {source_type}: {str(e)}")
                continue
    
    def run_scraper(self, source_type: str, source_config: Dict[str, Any]):
        """
        Execute a single scraper.
        
        Args:
            source_type: Type of scraper to run
            source_config: Scraper configuration
        """
        logger.info(f"=== Running {source_type} scraper ===")
        
        # Get scraper class
        scraper_class = self.SCRAPER_CLASSES.get(source_type)
        if not scraper_class:
            logger.warning(f"Unknown scraper type '{source_type}' - skipping gracefully")
            # Log as skipped instead of crashing
            self._log_execution(source_type, {
                'status': 'skipped',
                'source': source_type,
                'items_scraped': 0,
                'error': f'Unknown scraper type: {source_type}',
                'execution_time': 0,
                'started_at': datetime.utcnow(),
                'completed_at': datetime.utcnow()
            })
            return
        
        # Instantiate and run
        try:
            scraper = scraper_class(source_config, self.brands_config)
            result = scraper.run()
            
            # Store results
            if result['status'] == 'success':
                self._store_results(source_type, result)
            
            # Log execution
            self._log_execution(source_type, result)
            
            logger.info(f"=== Completed {source_type}: {result['status']} ===")
            
        except Exception as e:
            logger.error(f"Fatal error in {source_type} scraper: {str(e)}", exc_info=True)
    
    def _store_results(self, source_type: str, result: Dict[str, Any]):
        """Store scraping results to database or JSON."""
        items = result.get('items', [])
        if not items:
            logger.info("No items to store")
            return
        
        # Get brand name (single monitored brand)
        brand_name = self.brands_config['monitored_brand']['name']
        
        if self.use_db:
            # Store in PostgreSQL
            try:
                brand_id = 1  # Simplified - would lookup by matched keywords
                source_id = self.db.get_source_id(source_type)
                
                if source_id is None:
                    logger.warning(f"Source '{source_type}' not found in database, inserting...")
                    source_id = self.db.insert_source(
                        source_name=source_type,
                        source_type=source_type,
                        enabled=True
                    )
                
                inserted = self.db.insert_mentions(items, brand_id, source_id)
                logger.info(f"Stored {inserted} items in PostgreSQL")
            except Exception as e:
                logger.error(f"Failed to store in DB: {str(e)}", exc_info=True)
                # Fallback to JSON
                logger.info("Falling back to JSON storage...")
                self.json_storage.save_mentions(items, source_type, brand_name)
        else:
            # Store in JSON
            self.json_storage.save_mentions(items, source_type, brand_name)
    
    def _log_execution(self, source_type: str, result: Dict[str, Any]):
        """Log scraping execution."""
        if self.use_db:
            try:
                source_id = self.db.get_source_id(source_type)
                
                if source_id is None:
                    logger.warning(f"Source '{source_type}' not found for logging, inserting...")
                    source_id = self.db.insert_source(
                        source_name=source_type,
                        source_type=source_type,
                        enabled=True
                    )
                
                self.db.log_scraping_run(source_id, result)
            except Exception as e:
                logger.error(f"Failed to log to DB: {str(e)}", exc_info=True)
                logger.info("Falling back to JSON logging...")
                self.json_storage.log_scraping_run(source_type, result)
        else:
            self.json_storage.log_scraping_run(source_type, result)
    
    def run_all_once(self):
        """Run all enabled scrapers once (for testing)."""
        for source_type, source_config in self.sources_config.items():
            if source_config.get('enabled', True) and not source_config.get('deprecated', False):
                self.run_scraper(source_type, source_config)
    
    def start(self):
        """Start the scheduler (blocking)."""
        logger.info("Starting Brand Intelligence Orchestrator")
        logger.info(f"Scheduled jobs: {len(self.scheduler.get_jobs())}")
        
        try:
            self.scheduler.start()
        except (KeyboardInterrupt, SystemExit):
            logger.info("Shutting down gracefully...")
            if self.db:
                self.db.close()
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get system health status."""
        if self.use_db:
            return {
                'storage': 'postgresql',
                'scraper_health': self.db.get_scraper_health(),
                'recent_stats': self.db.get_mention_stats(days=7)
            }
        else:
            return {
                'storage': 'json_backup',
                'stats': self.json_storage.get_stats(days=7)
            }