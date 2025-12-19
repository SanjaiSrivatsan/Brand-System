"""
JSON-based backup storage for when PostgreSQL is unavailable.
Stores raw mentions as JSON files organized by date and source.
"""

import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class JSONBackupStorage:
    """File-based JSON storage as PostgreSQL fallback."""
    
    def __init__(self, base_path: str = 'data'):
        """
        Initialize JSON storage.
        
        Args:
            base_path: Root directory for data storage
        """
        self.base_path = Path(base_path)
        self.mentions_path = self.base_path / 'mentions'
        self.logs_path = self.base_path / 'logs'
        
        # Create directories
        self.mentions_path.mkdir(parents=True, exist_ok=True)
        self.logs_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"JSON backup storage initialized at {self.base_path}")
    
    def _convert_to_serializable(self, obj: Any) -> Any:
        """Recursively convert objects to JSON-serializable format."""
        if isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, dict):
            return {k: self._convert_to_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_to_serializable(item) for item in obj]
        else:
            return obj
    
    def save_mentions(self, mentions: List[Dict[str, Any]], 
                     source_name: str, brand_name: str) -> str:
        """
        Save mentions to JSON file.
        
        Args:
            mentions: List of mention dicts
            source_name: Name of the data source
            brand_name: Name of the brand
            
        Returns:
            Path to saved file
        """
        if not mentions:
            return None
        
        try:
            # Create date-based subdirectory
            today = datetime.utcnow().strftime('%Y-%m-%d')
            date_dir = self.mentions_path / today
            date_dir.mkdir(exist_ok=True)
            
            # Generate filename
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            filename = f"{source_name}_{brand_name}_{timestamp}.json"
            filepath = date_dir / filename
            
            # Convert all objects to serializable format
            serializable_mentions = [self._convert_to_serializable(m) for m in mentions]
            
            # Save to file
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump({
                    'source': source_name,
                    'brand': brand_name,
                    'count': len(serializable_mentions),
                    'scraped_at': datetime.utcnow().isoformat(),
                    'mentions': serializable_mentions
                }, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved {len(mentions)} mentions to {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"Failed to save mentions to JSON: {str(e)}", exc_info=True)
            return None
    
    def log_scraping_run(self, source_name: str, result: Dict[str, Any]) -> str:
        """
        Log scraping run to JSON.
        
        Args:
            source_name: Name of the data source
            result: Scraping result dict
            
        Returns:
            Path to log file
        """
        try:
            today = datetime.utcnow().strftime('%Y-%m-%d')
            log_file = self.logs_path / f"scraping_log_{today}.jsonl"
            
            # Convert all objects to serializable format
            log_entry = self._convert_to_serializable(result)
            log_entry['source'] = source_name
            log_entry['logged_at'] = datetime.utcnow().isoformat()
            
            # Append to JSONL file
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry) + '\n')
            
            return str(log_file)
        except Exception as e:
            logger.error(f"Failed to log scraping run to JSON: {str(e)}", exc_info=True)
            return None
    
    def get_mentions_by_date(self, date: str) -> List[Dict[str, Any]]:
        """
        Load all mentions for a specific date.
        
        Args:
            date: Date string in YYYY-MM-DD format
            
        Returns:
            List of all mentions for that date
        """
        date_dir = self.mentions_path / date
        
        if not date_dir.exists():
            return []
        
        all_mentions = []
        
        for json_file in date_dir.glob('*.json'):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    all_mentions.extend(data.get('mentions', []))
            except Exception as e:
                logger.error(f"Failed to load {json_file}: {str(e)}")
        
        return all_mentions
    
    def get_stats(self, days: int = 7) -> Dict[str, Any]:
        """
        Calculate basic statistics from JSON files.
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Stats dictionary
        """
        stats = {
            'total_mentions': 0,
            'by_source': {},
            'by_date': {}
        }
        
        from datetime import timedelta
        start_date = datetime.utcnow() - timedelta(days=days)
        
        for date_dir in self.mentions_path.iterdir():
            if not date_dir.is_dir():
                continue
            
            date_str = date_dir.name
            try:
                dir_date = datetime.strptime(date_str, '%Y-%m-%d')
                if dir_date < start_date:
                    continue
            except:
                continue
            
            date_count = 0
            
            for json_file in date_dir.glob('*.json'):
                try:
                    with open(json_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        count = data.get('count', 0)
                        source = data.get('source', 'unknown')
                        
                        stats['total_mentions'] += count
                        date_count += count
                        stats['by_source'][source] = stats['by_source'].get(source, 0) + count
                
                except Exception as e:
                    logger.error(f"Failed to read {json_file}: {str(e)}")
            
            stats['by_date'][date_str] = date_count
        
        return stats