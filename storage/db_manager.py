"""
Database Manager for PostgreSQL storage.
Handles connection pooling, schema initialization, and data persistence.
"""

import psycopg2
from psycopg2.extras import RealDictCursor, Json
from psycopg2.pool import SimpleConnectionPool
from typing import List, Dict, Any, Optional
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages PostgreSQL database connections and operations."""
    
    def __init__(self, config: Optional[Dict[str, str]] = None):
        """
        Initialize database connection.
        
        Args:
            config: Database config dict with host, port, dbname, user, password
        """
        if config is None:
            config = {
                'host': os.getenv('POSTGRES_HOST', 'localhost'),
                'port': os.getenv('POSTGRES_PORT', '5432'),
                'dbname': os.getenv('POSTGRES_DB', 'brand_intelligence'),
                'user': os.getenv('POSTGRES_USER', 'postgres'),
                'password': os.getenv('POSTGRES_PASSWORD', 'sanjai14')
            }
        
        self.config = config
        self.pool = None
        self.source_id_cache = {}  # Cache for source name -> ID mapping
        
        try:
            self.pool = SimpleConnectionPool(
                minconn=1,
                maxconn=10,
                **config
            )
            logger.info(f"Connected to PostgreSQL: {config['dbname']}@{config['host']}")
        except Exception as e:
            logger.error(f"Failed to connect to PostgreSQL: {str(e)}")
            raise
    
    def _reset_connection(self, conn):
        """Reset a connection after an error to clear aborted transaction."""
        try:
            conn.rollback()
            logger.debug("Connection rolled back successfully")
        except Exception as e:
            logger.warning(f"Error during rollback: {str(e)}")
            # Return bad connection and get a new one
            try:
                self.pool.putconn(conn, close=True)
            except:
                pass
    
    def init_schema(self):
        """Initialize database schema from SQL file."""
        schema_path = Path(__file__).parent / 'schema.sql'
        
        if not schema_path.exists():
            logger.error(f"Schema file not found: {schema_path}")
            return
        
        with open(schema_path, 'r') as f:
            schema_sql = f.read()
        
        conn = self.pool.getconn()
        try:
            with conn.cursor() as cur:
                cur.execute(schema_sql)
            conn.commit()
            logger.info("Database schema initialized successfully")
        except Exception as e:
            # Check if it's a schema conflict (non-fatal) or real error
            error_msg = str(e).lower()
            is_schema_conflict = any(keyword in error_msg for keyword in [
                'already exists',
                'duplicate',
                'relation',
                'constraint'
            ])
            
            if is_schema_conflict:
                # Schema already exists - this is OK
                self._reset_connection(conn)
                logger.info("Database schema already exists (idempotent check passed)")
            else:
                # Real error - connection, permission, syntax, etc.
                self._reset_connection(conn)
                logger.error(f"Failed to initialize schema: {str(e)}")
                raise
        finally:
            self.pool.putconn(conn)
    
    def insert_brand(self, name: str, brand_type: str = 'monitored',
                     aliases: List[str] = None, keywords: List[str] = None) -> int:
        """
        Insert or update a brand.
        For single-brand system, brand_type is always 'monitored'.
        """
        conn = self.pool.getconn()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO brand (name, brand_type, aliases, keywords)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (name) DO UPDATE 
                    SET aliases = EXCLUDED.aliases, 
                        keywords = EXCLUDED.keywords,
                        updated_at = CURRENT_TIMESTAMP
                    RETURNING id
                """, (name, brand_type, Json(aliases or []), Json(keywords or [])))
                
                brand_id = cur.fetchone()[0]
            conn.commit()
            logger.info(f"Inserted/updated brand: {name} (ID: {brand_id})")
            return brand_id
        except Exception as e:
            self._reset_connection(conn)
            logger.error(f"Failed to insert brand {name}: {str(e)}")
            raise
        finally:
            self.pool.putconn(conn)
    
    def insert_source(self, source_name: str, source_type: str, 
                      enabled: bool = True, config: Dict = None) -> int:
        """Insert or update a data source."""
        conn = self.pool.getconn()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO data_sources (source_name, source_type, enabled, config)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (source_name) DO UPDATE
                    SET enabled = EXCLUDED.enabled, config = EXCLUDED.config
                    RETURNING id
                """, (source_name, source_type, enabled, Json(config or {})))
                
                source_id = cur.fetchone()[0]
            conn.commit()
            # Cache the source_id
            self.source_id_cache[source_name] = source_id
            return source_id
        except Exception as e:
            self._reset_connection(conn)
            logger.error(f"Failed to insert source {source_name}: {str(e)}")
            raise
        finally:
            self.pool.putconn(conn)
    
    def get_source_id(self, source_name: str) -> Optional[int]:
        """Get source ID by name, with caching."""
        # Check cache first
        if source_name in self.source_id_cache:
            return self.source_id_cache[source_name]
        
        # Query database
        conn = self.pool.getconn()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT id FROM data_sources WHERE source_name = %s
                """, (source_name,))
                result = cur.fetchone()
                if result:
                    source_id = result[0]
                    self.source_id_cache[source_name] = source_id
                    return source_id
                return None
        except Exception as e:
            self._reset_connection(conn)
            logger.error(f"Failed to get source_id for {source_name}: {str(e)}")
            return None
        finally:
            self.pool.putconn(conn)
    
    def insert_mentions(self, mentions: List[Dict[str, Any]], 
                        source_id: int, brand_id: int = None) -> int:
        """
        Bulk insert mentions.
        For single-brand system, brand_id is optional (not used in new schema).
        """
        if not mentions:
            return 0
        
        conn = self.pool.getconn()
        inserted = 0
        
        try:
            with conn.cursor() as cur:
                for mention in mentions:
                    try:
                        # Extract sentiment if present
                        sentiment_score = mention.get('sentiment_score')
                        sentiment_category = mention.get('sentiment_category')
                        rating = mention.get('rating')
                        original_language = mention.get('original_language', 'en')
                        translated_content = mention.get('translated_content')
                        
                        cur.execute("""
                            INSERT INTO mentions 
                            (source_id, title, content, url, author, 
                             published_at, scraped_at, source_metadata, matched_keywords,
                             sentiment_score, sentiment_category, rating,
                             original_language, translated_content)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                            ON CONFLICT (url, source_id) DO NOTHING
                        """, (
                            source_id,
                            mention['title'], mention['content'],
                            mention['url'], mention['author'],
                            mention['published_at'], mention['scraped_at'],
                            Json(mention['source_metadata']),
                            Json(mention['matched_keywords']),
                            sentiment_score, sentiment_category, rating,
                            original_language, translated_content
                        ))
                        if cur.rowcount > 0:
                            inserted += 1
                    except Exception as e:
                        logger.error(f"Failed to insert mention: {str(e)}")
                        # Rollback this transaction and continue with a fresh one
                        conn.rollback()
                        continue
            
            conn.commit()
            logger.info(f"Inserted {inserted}/{len(mentions)} new mentions")
            return inserted
        except Exception as e:
            self._reset_connection(conn)
            logger.error(f"Failed to insert mentions: {str(e)}")
            raise
        finally:
            self.pool.putconn(conn)
    
    def log_scraping_run(self, source_id: int, result: Dict[str, Any]) -> int:
        """Log a scraping job execution."""
        if source_id is None:
            logger.warning("Cannot log scraping run: source_id is None")
            return None
        
        conn = self.pool.getconn()
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO scraping_logs 
                    (source_id, started_at, completed_at, status, 
                     items_scraped, error_message, execution_time_seconds)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (
                    source_id,
                    result['started_at'], result['completed_at'],
                    result['status'], result['items_scraped'],
                    result.get('error'), int(result['execution_time'])
                ))
                
                log_id = cur.fetchone()[0]
            conn.commit()
            return log_id
        except Exception as e:
            self._reset_connection(conn)
            logger.error(f"Failed to log scraping run: {str(e)}")
            raise
        finally:
            self.pool.putconn(conn)
    
    def get_mention_stats(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get mention statistics for the last N days."""
        conn = self.pool.getconn()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT * FROM mention_stats
                    WHERE mention_date >= CURRENT_DATE - INTERVAL '%s days'
                    ORDER BY mention_date DESC, brand_name
                """, (days,))
                return cur.fetchall()
        except Exception as e:
            self._reset_connection(conn)
            logger.error(f"Failed to get mention stats: {str(e)}")
            return []
        finally:
            self.pool.putconn(conn)
    
    def get_scraper_health(self) -> List[Dict[str, Any]]:
        """Get scraper health metrics."""
        conn = self.pool.getconn()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM scraper_health ORDER BY source_name")
                return cur.fetchall()
        except Exception as e:
            self._reset_connection(conn)
            logger.error(f"Failed to get scraper health: {str(e)}")
            return []
        finally:
            self.pool.putconn(conn)
    
    def close(self):
        """Close all database connections."""
        if self.pool:
            self.pool.closeall()
            logger.info("Database connections closed")