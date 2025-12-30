"""
API Comparison Runner
Runs all three search APIs and compares their results
"""

import os
import sys
import time
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from utils.config_loader import ConfigLoader
from storage.db_manager_comparison import APIComparisonDBManager
from scrapers.google_search_scraper import GoogleSearchScraper
from scrapers.serper_api_scraper import SerperAPIScraper
from scrapers.searchapi_scraper import SearchAPIScraper
from scrapers.serpapi_scraper import SerpApiScraper

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class APIComparison:
    """Compare different Google Search APIs."""
    
    def __init__(self):
        self.config_loader = ConfigLoader()
        config = self.config_loader.load()
        self.brand_config = config.get('brands', {})
        self.db = APIComparisonDBManager()
        self.test_run_id = f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Initialize database
        self.db.init_schema()
        self.db.init_comparison_schema()
        
        # Register data sources
        self._register_sources()
    
    def _register_sources(self):
        """Register data sources in database."""
        sources = [
            ('google_search', 'search_api', True, {}),
            ('serper_api', 'search_api', True, {}),
            ('searchapi', 'search_api', True, {}),
            ('serpapi', 'search_api', True, {})
        ]
        
        for source_name, source_type, enabled, config in sources:
            try:
                self.db.insert_source(source_name, source_type, enabled, config)
            except Exception as e:
                logger.error(f"Failed to register source {source_name}: {e}")
    
    def run_api_scraper(self, api_name: str, scraper_class) -> Dict[str, Any]:
        """
        Run a single API scraper and collect metrics.
        
        Returns:
            Dictionary with results and metrics
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"Running {api_name}")
        logger.info(f"{'='*60}")
        
        start_time = time.time()
        error_count = 0
        mentions = []
        
        try:
            # Create scraper instance
            source_config = {'enabled': True}
            scraper = scraper_class(source_config, self.brand_config)
            
            # Run scraper
            mentions = scraper.scrape()
            
            # Calculate response time
            response_time = (time.time() - start_time) * 1000  # milliseconds
            
            # Insert mentions into API-specific table
            api_table_key = {
                'Google Custom Search': 'google_search',
                'Serper API': 'serper_api',
                'SearchAPI': 'searchapi',
                'SerpApi': 'serpapi'
            }.get(api_name)
            
            inserted_count = 0
            if mentions and api_table_key:
                # Add source_name to each mention
                for mention in mentions:
                    mention['source_name'] = api_table_key
                
                inserted_count = self.db.insert_mentions_bulk_by_api(mentions, api_table_key)
            
            # Calculate metrics
            unique_urls = len(set(m.get('url') for m in mentions if m.get('url')))
            success_rate = 1.0 if mentions else 0.0
            
            metrics = {
                'queries_executed': 5,  # Based on scraper queries
                'total_results': len(mentions),
                'unique_urls': unique_urls,
                'avg_response_time_ms': int(response_time),
                'success_rate': success_rate,
                'cost_estimate': 0.0,  # Free tier
                'error_count': error_count,
                'notes': f'Found {len(mentions)} mentions, {inserted_count} inserted'
            }
            
            # Log metrics
            self.db.log_api_metrics(self.test_run_id, api_name, metrics)
            
            logger.info(f"\n{api_name} Results:")
            logger.info(f"  Total mentions: {len(mentions)}")
            logger.info(f"  Unique URLs: {unique_urls}")
            logger.info(f"  Response time: {response_time:.0f}ms")
            logger.info(f"  Inserted: {inserted_count}")
            
            return {
                'api_name': api_name,
                'success': True,
                'mentions': mentions,
                'metrics': metrics
            }
            
        except Exception as e:
            logger.error(f"Error running {api_name}: {str(e)}")
            error_count = 1
            
            metrics = {
                'queries_executed': 0,
                'total_results': 0,
                'unique_urls': 0,
                'avg_response_time_ms': 0,
                'success_rate': 0.0,
                'cost_estimate': 0.0,
                'error_count': error_count,
                'notes': f'Failed: {str(e)}'
            }
            
            self.db.log_api_metrics(self.test_run_id, api_name, metrics)
            
            return {
                'api_name': api_name,
                'success': False,
                'mentions': [],
                'metrics': metrics,
                'error': str(e)
            }
    
    def run_comparison(self) -> Dict[str, Any]:
        """Run all APIs and compare results."""
        logger.info(f"\n{'#'*60}")
        logger.info(f"Starting API Comparison - Test Run ID: {self.test_run_id}")
        logger.info(f"Brand: {self.brand_config['monitored_brand']['name']}")
        logger.info(f"{'#'*60}\n")
        
        results = {}
        
        # Run Google Custom Search API (if configured) - TEMPORARILY DISABLED DUE TO NETWORK TIMEOUT
        # if os.getenv('GOOGLE_API_KEY') and os.getenv('GOOGLE_CSE_ID'):
        #     results['Google Custom Search'] = self.run_api_scraper(
        #         'Google Custom Search',
        #         GoogleSearchScraper
        #     )
        # else:
        #     logger.warning("Google Custom Search API not configured (skipping)")
        logger.warning("Google Custom Search API temporarily disabled due to network connectivity issues")
        
        # Run Serper API
        if os.getenv('SERPER_API_KEY'):
            results['Serper API'] = self.run_api_scraper(
                'Serper API',
                SerperAPIScraper
            )
        else:
            logger.warning("Serper API not configured (skipping)")
        
        # Run SearchAPI
        if os.getenv('SEARCHAPI_API_KEY'):
            results['SearchAPI'] = self.run_api_scraper(
                'SearchAPI',
                SearchAPIScraper
            )
        else:
            logger.warning("SearchAPI not configured (skipping)")
        
        # Run SerpApi
        if os.getenv('SERPAPI_API_KEY'):
            results['SerpApi'] = self.run_api_scraper(
                'SerpApi',
                SerpApiScraper
            )
        else:
            logger.warning("SerpApi not configured (skipping)")
        
        return results
    
    def generate_report(self, results: Dict[str, Any]) -> str:
        """Generate comparison report."""
        logger.info(f"\n{'='*60}")
        logger.info("Generating Comparison Report")
        logger.info(f"{'='*60}")
        
        # Get database summaries
        summary = self.db.get_api_comparison_summary()
        url_overlap = self.db.get_api_url_overlap()
        unique_mentions = self.db.get_api_unique_mentions()
        
        report_lines = []
        report_lines.append("="*80)
        report_lines.append("API COMPARISON REPORT")
        report_lines.append(f"Test Run ID: {self.test_run_id}")
        report_lines.append(f"Brand: {self.brand_config['monitored_brand']['name']}")
        report_lines.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report_lines.append("="*80)
        report_lines.append("")
        
        # Summary Table
        report_lines.append("SUMMARY BY API")
        report_lines.append("-"*80)
        report_lines.append(f"{'API Name':<25} {'Mentions':<10} {'Unique URLs':<12} {'Avg Sentiment':<15}")
        report_lines.append("-"*80)
        
        for row in summary:
            api_name = row.get('api_name', 'Unknown')
            mentions = row.get('total_mentions', 0)
            urls = row.get('unique_urls', 0)
            sentiment = row.get('avg_sentiment', 0) or 0
            report_lines.append(
                f"{api_name:<25} {mentions:<10} {urls:<12} {sentiment:>14.2f}"
            )
        
        report_lines.append("")
        
        # Unique Mentions
        report_lines.append("UNIQUE MENTIONS (found by only one API)")
        report_lines.append("-"*80)
        for row in unique_mentions:
            api_name = row.get('api_name', 'Unknown')
            count = row.get('unique_mentions', 0)
            report_lines.append(f"  {api_name}: {count} unique mentions")
        
        report_lines.append("")
        
        # URL Overlap
        report_lines.append("URL OVERLAP (URLs found by multiple APIs)")
        report_lines.append("-"*80)
        overlap_count = len([r for r in url_overlap if r.get('api_count', 0) > 1])
        report_lines.append(f"  Total URLs found by 2+ APIs: {overlap_count}")
        
        if overlap_count > 0:
            report_lines.append("\n  Top 10 overlapping URLs:")
            for i, row in enumerate(url_overlap[:10], 1):
                apis = ', '.join(row.get('found_in_apis', []))
                url = row.get('url', '')[:60]
                report_lines.append(f"    {i}. Found in {len(row.get('found_in_apis', []))} APIs ({apis})")
                report_lines.append(f"       {url}...")
        
        report_lines.append("")
        report_lines.append("="*80)
        
        # Advantages & Disadvantages
        report_lines.append("API COMPARISON ANALYSIS")
        report_lines.append("="*80)
        report_lines.append("")
        
        report_lines.append("1. GOOGLE CUSTOM SEARCH API")
        report_lines.append("   Advantages:")
        report_lines.append("   + Official Google product (most reliable)")
        report_lines.append("   + Good documentation and support")
        report_lines.append("   + Stable API with long-term support")
        report_lines.append("   + Can customize search engine settings")
        report_lines.append("")
        report_lines.append("   Disadvantages:")
        report_lines.append("   - Most restrictive free tier (100 queries/day)")
        report_lines.append("   - Requires Custom Search Engine setup")
        report_lines.append("   - Higher cost for paid plans ($5/1000 queries)")
        report_lines.append("   - Limited features compared to alternatives")
        report_lines.append("")
        
        report_lines.append("2. SERPER.DEV API")
        report_lines.append("   Advantages:")
        report_lines.append("   + BEST free tier (2,500 queries/month = 25x Google)")
        report_lines.append("   + Fast response times")
        report_lines.append("   + Real-time Google results (no cache)")
        report_lines.append("   + Includes Knowledge Graph and People Also Ask")
        report_lines.append("   + Simple setup (just API key)")
        report_lines.append("   + Lower cost for paid plans ($2/1000 queries)")
        report_lines.append("   + Good for production use")
        report_lines.append("")
        report_lines.append("   Disadvantages:")
        report_lines.append("   - Paid plans required for high volume")
        report_lines.append("   - Rate limiting on free tier")
        report_lines.append("   - Requires API key management")
        report_lines.append("")
        
        report_lines.append("3. SEARCHAPI.IO")
        report_lines.append("   Advantages:")
        report_lines.append("   + Very detailed response structure")
        report_lines.append("   + Good local results support")
        report_lines.append("   + Comprehensive metadata")
        report_lines.append("   + Supports multiple search engines")
        report_lines.append("   + Good for detailed analysis")
        report_lines.append("")
        report_lines.append("   Disadvantages:")
        report_lines.append("   - Smallest free tier (100 queries/month)")
        report_lines.append("   - Slower response times")
        report_lines.append("   - More complex response structure")
        report_lines.append("   - Medium cost ($3/1000 queries)")
        report_lines.append("")
        
        report_lines.append("="*80)
        report_lines.append("RECOMMENDATION")
        report_lines.append("="*80)
        report_lines.append("")
        report_lines.append("For Geetham Veg Restaurant brand monitoring:")
        report_lines.append("")
        report_lines.append("BEST CHOICE: SERPER.DEV API")
        report_lines.append("")
        report_lines.append("Reasons:")
        report_lines.append("1. Generous free tier (2,500/month) suitable for daily monitoring")
        report_lines.append("2. Fast and reliable for real-time brand mentions")
        report_lines.append("3. Includes rich features (Knowledge Graph, PAA) for better insights")
        report_lines.append("4. Cost-effective for scaling ($2/1000 vs $5/1000 for Google)")
        report_lines.append("5. Simple integration with minimal setup")
        report_lines.append("")
        report_lines.append("Use case fit:")
        report_lines.append("- Daily monitoring: ~5-10 queries/day = 150-300/month (well within free tier)")
        report_lines.append("- Can track mentions across multiple keywords and locations")
        report_lines.append("- Fast enough for near real-time alerts")
        report_lines.append("- Good balance of features and cost")
        report_lines.append("")
        report_lines.append("Alternative: Google Custom Search API if you prefer official Google product")
        report_lines.append("Alternative: SearchAPI if you need very detailed local business data")
        report_lines.append("")
        report_lines.append("="*80)
        
        report = "\n".join(report_lines)
        
        # Save report to file
        report_dir = Path('reports')
        report_dir.mkdir(exist_ok=True)
        report_file = report_dir / f'api_comparison_{self.test_run_id}.txt'
        
        with open(report_file, 'w') as f:
            f.write(report)
        
        logger.info(f"Report saved to: {report_file}")
        
        # Print report
        print("\n" + report)
        
        return report


def main():
    """Main entry point."""
    try:
        # Check if API keys are configured
        api_keys_found = []
        if os.getenv('GOOGLE_API_KEY'):
            api_keys_found.append('Google Custom Search')
        if os.getenv('SERPER_API_KEY'):
            api_keys_found.append('Serper API')
        if os.getenv('SEARCHAPI_API_KEY'):
            api_keys_found.append('SearchAPI')
        if os.getenv('SERPAPI_API_KEY'):
            api_keys_found.append('SerpApi')
        
        if not api_keys_found:
            logger.error("No API keys configured!")
            logger.info("Please add API keys to your .env file:")
            logger.info("  SERPER_API_KEY=your_key")
            logger.info("  SEARCHAPI_API_KEY=your_key")
            logger.info("  SERPAPI_API_KEY=your_key")
            logger.info("  GOOGLE_API_KEY=your_key (optional)")
            logger.info("  GOOGLE_CSE_ID=your_cse_id (optional)")
            return
        
        logger.info(f"Found API keys for: {', '.join(api_keys_found)}")
        
        # Run comparison
        comparison = APIComparison()
        results = comparison.run_comparison()
        
        # Generate report
        comparison.generate_report(results)
        
        logger.info("\n" + "="*60)
        logger.info("API Comparison Completed Successfully!")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"Comparison failed: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
