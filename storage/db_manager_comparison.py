"""
Enhanced Database Manager for API Comparison
Extends the base database manager to support multiple API-specific tables
"""

import psycopg2
from psycopg2.extras import RealDictCursor, Json
from typing import List, Dict, Any
import logging
from pathlib import Path
from storage.db_manager import DatabaseManager

logger = logging.getLogger(__name__)


class APIComparisonDBManager(DatabaseManager):
    """Extended database manager for API comparison with separate tables."""
    
    # Mapping of API names to their specific tables
    API_TABLE_MAP = {
        'google_search': 'mentions_google_search',
        'serper_api': 'mentions_serper_api',
        'searchapi': 'mentions_searchapi',
        'serpapi': 'mentions_serpapi'
    }
    
    def init_comparison_schema(self):
        """Initialize the API comparison schema."""
        schema_path = Path(__file__).parent / 'schema_api_comparison.sql'
        
        if not schema_path.exists():
            logger.error(f"API comparison schema file not found: {schema_path}")
            return
        
        with open(schema_path, 'r') as f:
            schema_sql = f.read()
        
        conn = self.pool.getconn()
        try:
            with conn.cursor() as cur:
                cur.execute(schema_sql)
            conn.commit()
            logger.info("API comparison schema initialized successfully")
        except Exception as e:
            error_msg = str(e).lower()
            is_schema_conflict = any(keyword in error_msg for keyword in [
                'already exists', 'duplicate', 'relation', 'constraint'
            ])
            
            if is_schema_conflict:
                self._reset_connection(conn)
                logger.info("API comparison schema already exists")
            else:
                self._reset_connection(conn)
                logger.error(f"Failed to initialize comparison schema: {str(e)}")
                raise
        finally:
            self.pool.putconn(conn)
    
    def insert_mention_by_api(self, mention: Dict[str, Any], api_name: str) -> int:
        """
        Insert a mention into the appropriate API-specific table.
        
        Args:
            mention: Mention data dictionary
            api_name: API identifier ('google_search', 'serper_api', 'searchapi')
        
        Returns:
            Mention ID
        """
        table_name = self.API_TABLE_MAP.get(api_name)
        if not table_name:
            raise ValueError(f"Unknown API: {api_name}")
        
        conn = self.pool.getconn()
        try:
            with conn.cursor() as cur:
                # Get source_id if not provided
                source_id = mention.get('source_id')
                if not source_id and 'source_name' in mention:
                    source_id = self.get_source_id(mention['source_name'])
                
                query = f"""
                    INSERT INTO {table_name} (
                        source_id, title, content, url, author,
                        published_at, sentiment_score, sentiment_category,
                        original_language, translated_content,
                        matched_products, matched_locations, rating,
                        source_metadata, matched_keywords
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                    )
                    ON CONFLICT (url, source_id) DO UPDATE
                    SET 
                        title = EXCLUDED.title,
                        content = EXCLUDED.content,
                        scraped_at = CURRENT_TIMESTAMP
                    RETURNING id
                """
                
                cur.execute(query, (
                    source_id,
                    mention.get('title'),
                    mention.get('content'),
                    mention.get('url'),
                    mention.get('author'),
                    mention.get('published_at'),
                    mention.get('sentiment_score'),
                    mention.get('sentiment_category'),
                    mention.get('original_language'),
                    mention.get('translated_content'),
                    Json(mention.get('matched_products', [])),
                    Json(mention.get('matched_locations', [])),
                    mention.get('rating'),
                    Json(mention.get('metadata', {})),
                    Json(mention.get('matched_keywords', []))
                ))
                
                mention_id = cur.fetchone()[0]
            conn.commit()
            return mention_id
        except Exception as e:
            self._reset_connection(conn)
            logger.error(f"Failed to insert mention to {table_name}: {str(e)}")
            raise
        finally:
            self.pool.putconn(conn)
    
    def insert_mentions_bulk_by_api(self, mentions: List[Dict[str, Any]], 
                                    api_name: str) -> int:
        """
        Bulk insert mentions into API-specific table.
        
        Returns:
            Number of mentions inserted
        """
        if not mentions:
            return 0
        
        count = 0
        for mention in mentions:
            try:
                self.insert_mention_by_api(mention, api_name)
                count += 1
            except Exception as e:
                logger.error(f"Failed to insert mention (skipping): {str(e)}")
                continue
        
        logger.info(f"Inserted {count}/{len(mentions)} mentions to {api_name} table")
        return count
    
    def log_api_metrics(self, test_run_id: str, api_name: str, metrics: Dict[str, Any]):
        """Log API comparison metrics."""
        conn = self.pool.getconn()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO api_comparison_metrics (
                        test_run_id, api_name, queries_executed, total_results,
                        unique_urls, avg_response_time_ms, success_rate,
                        cost_estimate, error_count, notes
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (
                    test_run_id,
                    api_name,
                    metrics.get('queries_executed'),
                    metrics.get('total_results'),
                    metrics.get('unique_urls'),
                    metrics.get('avg_response_time_ms'),
                    metrics.get('success_rate'),
                    metrics.get('cost_estimate'),
                    metrics.get('error_count'),
                    metrics.get('notes')
                ))
            conn.commit()
            logger.info(f"Logged metrics for {api_name} in test run {test_run_id}")
        except Exception as e:
            self._reset_connection(conn)
            logger.error(f"Failed to log API metrics: {str(e)}")
        finally:
            self.pool.putconn(conn)
    
    def get_api_comparison_summary(self) -> List[Dict[str, Any]]:
        """Get summary comparison across all APIs."""
        conn = self.pool.getconn()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM api_comparison_summary ORDER BY api_name")
                results = cur.fetchall()
                return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Failed to get API comparison summary: {str(e)}")
            return []
        finally:
            self.pool.putconn(conn)
    
    def get_api_url_overlap(self) -> List[Dict[str, Any]]:
        """Get URLs found by multiple APIs."""
        conn = self.pool.getconn()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT * FROM api_url_overlap 
                    ORDER BY api_count DESC, url
                    LIMIT 100
                """)
                results = cur.fetchall()
                return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Failed to get API URL overlap: {str(e)}")
            return []
        finally:
            self.pool.putconn(conn)
    
    def get_api_unique_mentions(self) -> List[Dict[str, Any]]:
        """Get count of unique mentions per API."""
        conn = self.pool.getconn()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM api_unique_mentions ORDER BY api_name")
                results = cur.fetchall()
                return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Failed to get unique mentions: {str(e)}")
            return []
        finally:
            self.pool.putconn(conn)
