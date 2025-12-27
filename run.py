#!/usr/bin/env python3
"""
Brand Intelligence System - Main Entry Point
Week-1 Foundation: Automated data scraping and storage

Usage:
    python run.py               # Run all scrapers once (testing)
    python run.py --schedule    # Start scheduled scraping
    python run.py --health      # Check system health
"""

import argparse
import logging
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from utils.config_loader import ConfigLoader
from orchestrator.scheduler import ScraperOrchestrator


def setup_logging(level=logging.INFO):
    """Configure logging for the application."""
    log_dir = Path('logs')
    log_dir.mkdir(exist_ok=True)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    
    # File handler
    from datetime import datetime
    log_file = log_dir / f"brand_intelligence_{datetime.now().strftime('%Y%m%d')}.log"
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
    
    return root_logger


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Brand Intelligence System - Week-1 Foundation'
    )
    parser.add_argument(
        '--schedule',
        action='store_true',
        help='Start scheduled scraping (blocking)'
    )
    parser.add_argument(
        '--health',
        action='store_true',
        help='Check system health and exit'
    )
    parser.add_argument(
        '--init-db',
        action='store_true',
        help='Initialize database schema and exit'
    )
    parser.add_argument(
        '--force-init-db',
        action='store_true',
        help='Drop existing tables and reinitialize database schema'
    )
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug logging'
    )
    parser.add_argument(
        '--config-dir',
        default='config',
        help='Configuration directory path (default: config)'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    log_level = logging.DEBUG if args.debug else logging.INFO
    logger = setup_logging(log_level)
    
    logger.info("=" * 60)
    logger.info("Brand Intelligence System - Week-1 Foundation")
    logger.info("=" * 60)
    
    try:
        # Load configuration
        logger.info("Loading configuration...")
        config_loader = ConfigLoader(config_dir=args.config_dir)
        config = config_loader.load()
        config_loader.validate(config)
        
        # Log enabled sources
        enabled_sources = [
            name for name, cfg in config['sources']['data_sources'].items()
            if cfg.get('enabled', True) and not cfg.get('deprecated', False)
        ]
        logger.info(f"Enabled sources: {', '.join(enabled_sources)}")
        
        # Log deprecated sources
        deprecated_sources = [
            name for name, cfg in config['sources']['data_sources'].items()
            if cfg.get('deprecated', False)
        ]
        if deprecated_sources:
            logger.warning(f"Deprecated sources (disabled): {', '.join(deprecated_sources)}")
            for source in deprecated_sources:
                reason = config['sources']['data_sources'][source].get('reason', 'No reason provided')
                logger.warning(f"  - {source}: {reason}")
        
        # Execute based on mode - Check for database init FIRST before creating orchestrator
        if args.force_init_db or args.init_db:
            logger.info("Initializing database schema...")
            from storage.db_manager import DatabaseManager
            try:
                db = DatabaseManager()
                
                # Force drop old tables if --force-init-db
                if args.force_init_db:
                    logger.warning("⚠️  Dropping existing tables (--force-init-db)...")
                    conn = db.pool.getconn()
                    try:
                        with conn.cursor() as cur:
                            # Drop old tables (both old and new names)
                            cur.execute("""
                                DROP TABLE IF EXISTS scraping_logs CASCADE;
                                DROP TABLE IF EXISTS mentions CASCADE;
                                DROP TABLE IF EXISTS raw_mentions CASCADE;
                                DROP TABLE IF EXISTS brand CASCADE;
                                DROP TABLE IF EXISTS brands CASCADE;
                                DROP TABLE IF EXISTS data_sources CASCADE;
                                DROP TABLE IF EXISTS kpi_snapshots CASCADE;
                                DROP VIEW IF EXISTS mention_stats CASCADE;
                                DROP VIEW IF EXISTS scraper_health CASCADE;
                                DROP VIEW IF EXISTS daily_mention_summary CASCADE;
                                DROP VIEW IF EXISTS source_summary CASCADE;
                                DROP VIEW IF EXISTS negative_reviews_pending_response CASCADE;
                            """)
                        conn.commit()
                        logger.info("✅ Old tables dropped")
                    finally:
                        db.pool.putconn(conn)
                
                db.init_schema()
                logger.info("✅ Database schema initialized successfully!")
                logger.info(f"Database: {db.config['dbname']} on {db.config['host']}")
                print("\n✅ Database initialized successfully!")
                print("Next step: python run.py (to test scrapers)")
                return  # Exit after init
            except Exception as e:
                logger.error(f"❌ Database initialization failed: {str(e)}")
                logger.info("💡 TIP: System will fall back to JSON file storage if database unavailable")
                print(f"\n❌ Database initialization failed: {str(e)}")
                print("System will use JSON file storage as fallback.")
                sys.exit(1)
        
        # Initialize orchestrator (only if not doing db init)
        orchestrator = ScraperOrchestrator(config)
        
        # Execute other modes
        if args.health:
            logger.info("Checking system health...")
            health = orchestrator.get_health_status()
            import json
            print(json.dumps(health, indent=2, default=str))
            
        elif args.schedule:
            logger.info("Starting scheduled scraping...")
            orchestrator.schedule_jobs()
            orchestrator.start()
            
        else:
            logger.info("Running all scrapers once (test mode)...")
            orchestrator.run_all_once()
            logger.info("Test run completed. Use --schedule for continuous operation.")
        
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()