"""
Dual Database Manager for FREEBIS and PAIDBIS databases.
Manages separate connections and operations for free and paid data sources.
"""

import psycopg2
from psycopg2.extras import RealDictCursor, Json
from psycopg2.pool import SimpleConnectionPool
from typing import List, Dict, Any, Optional
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)


class DualDatabaseManager:
    """Manages PostgreSQL connections for both FREEBIS and PAIDBIS databases."""
    
    def __init__(self):
        """Initialize connections to both databases."""
        # FREEBIS connection (free scraping sources)
        self.freebis_config = {
            'host': os.getenv('POSTGRES_HOST', 'localhost'),
            'port': os.getenv('POSTGRES_PORT', '5432'),
            'dbname': 'FREEBIS',
            'user': os.getenv('POSTGRES_USER', 'postgres'),
            'password': os.getenv('POSTGRES_PASSWORD', 'sanjai14')
        }
        
        # PAIDBIS connection (paid API sources)
        self.paidbis_config = {
            'host': os.getenv('POSTGRES_HOST', 'localhost'),
            'port': os.getenv('POSTGRES_PORT', '5432'),
            'dbname': 'PAIDBIS',
            'user': os.getenv('POSTGRES_USER', 'postgres'),
            'password': os.getenv('POSTGRES_PASSWORD', 'sanjai14')
        }
        
        self.freebis_pool = None
        self.paidbis_pool = None
        self.source_id_cache = {}  # Cache for source name -> ID mapping
        
        self._connect_freebis()
        self._connect_paidbis()
    
    def _connect_freebis(self):
        """Connect to FREEBIS database."""
        try:
            self.freebis_pool = SimpleConnectionPool(
                minconn=1,
                maxconn=10,
                **self.freebis_config
            )
            logger.info(f"Connected to FREEBIS database")
        except Exception as e:
            logger.error(f"Failed to connect to FREEBIS: {str(e)}")
            raise
    
    def _connect_paidbis(self):
        """Connect to PAIDBIS database."""
        try:
            self.paidbis_pool = SimpleConnectionPool(
                minconn=1,
                maxconn=10,
                **self.paidbis_config
            )
            logger.info(f"Connected to PAIDBIS database")
        except Exception as e:
            logger.error(f"Failed to connect to PAIDBIS: {str(e)}")
            raise
    
    def get_connection(self, is_free: bool = True):
        """
        Get a connection from the appropriate pool.
        
        Args:
            is_free: True for FREEBIS, False for PAIDBIS
        
        Returns:
            Database connection
        """
        if is_free:
            return self.freebis_pool.getconn()
        else:
            return self.paidbis_pool.getconn()
    
    def return_connection(self, conn, is_free: bool = True):
        """
        Return connection to the appropriate pool.
        
        Args:
            conn: Database connection
            is_free: True for FREEBIS, False for PAIDBIS
        """
        if is_free:
            self.freebis_pool.putconn(conn)
        else:
            self.paidbis_pool.putconn(conn)
    
    def init_schema(self, is_free: bool = True):
        """
        Initialize database schema.
        
        Args:
            is_free: True for FREEBIS, False for PAIDBIS
        """
        schema_file = 'storage/schema_freebis.sql' if is_free else 'storage/schema_paidbis.sql'
        db_name = 'FREEBIS' if is_free else 'PAIDBIS'
        
        conn = self.get_connection(is_free)
        try:
            with open(schema_file, 'r') as f:
                schema_sql = f.read()
            
            cur = conn.cursor()
            cur.execute(schema_sql)
            conn.commit()
            cur.close()
            
            logger.info(f"{db_name} schema initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize {db_name} schema: {str(e)}")
            conn.rollback()
            raise
        finally:
            self.return_connection(conn, is_free)
    
    def register_brand(self, brand_data: Dict[str, Any], is_free: bool = True) -> int:
        """
        Register a brand in the appropriate database.
        
        Args:
            brand_data: Brand information
            is_free: True for FREEBIS, False for PAIDBIS
        
        Returns:
            Brand ID
        """
        conn = self.get_connection(is_free)
        db_name = 'FREEBIS' if is_free else 'PAIDBIS'
        
        try:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO brand (name, aliases, keywords, location)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (name) DO UPDATE 
                SET aliases = EXCLUDED.aliases,
                    keywords = EXCLUDED.keywords,
                    location = EXCLUDED.location,
                    updated_at = CURRENT_TIMESTAMP
                RETURNING id
            """, (
                brand_data['name'],
                Json(brand_data.get('aliases', [])),
                Json(brand_data.get('keywords', [])),
                brand_data.get('location')
            ))
            
            brand_id = cur.fetchone()[0]
            conn.commit()
            cur.close()
            
            logger.info(f"Brand '{brand_data['name']}' registered in {db_name} with ID {brand_id}")
            return brand_id
            
        except Exception as e:
            logger.error(f"Failed to register brand in {db_name}: {str(e)}")
            conn.rollback()
            raise
        finally:
            self.return_connection(conn, is_free)
    
    def register_source(self, source_name: str, source_type: str, config: Dict, is_free: bool = True) -> int:
        """
        Register a data source.
        
        Args:
            source_name: Name of the source
            source_type: Type of source
            config: Source configuration
            is_free: True for FREEBIS, False for PAIDBIS
        
        Returns:
            Source ID
        """
        conn = self.get_connection(is_free)
        db_name = 'FREEBIS' if is_free else 'PAIDBIS'
        
        try:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO data_sources (source_name, source_type, config)
                VALUES (%s, %s, %s)
                ON CONFLICT (source_name) DO UPDATE
                SET source_type = EXCLUDED.source_type,
                    config = EXCLUDED.config
                RETURNING id
            """, (source_name, source_type, Json(config)))
            
            source_id = cur.fetchone()[0]
            conn.commit()
            cur.close()
            
            # Cache the source ID
            cache_key = f"{db_name}_{source_name}"
            self.source_id_cache[cache_key] = source_id
            
            logger.info(f"Source '{source_name}' registered in {db_name} with ID {source_id}")
            return source_id
            
        except Exception as e:
            logger.error(f"Failed to register source in {db_name}: {str(e)}")
            conn.rollback()
            raise
        finally:
            self.return_connection(conn, is_free)
    
    def get_source_id(self, source_name: str, is_free: bool = True) -> Optional[int]:
        """Get source ID from cache or database."""
        db_name = 'FREEBIS' if is_free else 'PAIDBIS'
        cache_key = f"{db_name}_{source_name}"
        
        # Check cache first
        if cache_key in self.source_id_cache:
            return self.source_id_cache[cache_key]
        
        # Query database
        conn = self.get_connection(is_free)
        try:
            cur = conn.cursor()
            cur.execute("SELECT id FROM data_sources WHERE source_name = %s", (source_name,))
            result = cur.fetchone()
            cur.close()
            
            if result:
                source_id = result[0]
                self.source_id_cache[cache_key] = source_id
                return source_id
            
            return None
            
        except Exception as e:
            logger.error(f"Failed to get source ID: {str(e)}")
            return None
        finally:
            self.return_connection(conn, is_free)
    
    def insert_mentions(self, mentions: List[Dict[str, Any]], source_name: str, is_free: bool = True) -> int:
        """
        Insert mentions into the appropriate database.
        
        Args:
            mentions: List of mention dictionaries
            source_name: Name of the data source
            is_free: True for FREEBIS, False for PAIDBIS
        
        Returns:
            Number of mentions inserted
        """
        if not mentions:
            return 0
        
        db_name = 'FREEBIS' if is_free else 'PAIDBIS'
        source_id = self.get_source_id(source_name, is_free)
        
        if not source_id:
            logger.error(f"Source '{source_name}' not found in {db_name}")
            return 0
        
        conn = self.get_connection(is_free)
        inserted = 0
        
        try:
            cur = conn.cursor()
            
            for mention in mentions:
                try:
                    cur.execute("""
                        INSERT INTO mentions (
                            brand_id, source_id, title, content, url, author,
                            mention_date, published_at, sentiment_score, sentiment_category,
                            original_language, translated_content, matched_products,
                            matched_locations, rating, source_metadata,
                            extracted_date, date_source, date_confidence, date_type,
                            date_extraction_method, date_raw_value
                        ) VALUES (
                            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                            %s, %s, %s, %s, %s, %s
                        )
                        ON CONFLICT (url, source_id) DO NOTHING
                    """, (
                        mention.get('brand_id', 1),
                        source_id,
                        mention.get('title'),
                        mention.get('content'),
                        mention.get('url'),
                        mention.get('author'),
                        mention.get('mention_date'),
                        mention.get('published_at'),
                        mention.get('sentiment_score'),
                        mention.get('sentiment_category'),
                        mention.get('original_language'),
                        mention.get('translated_content'),
                        Json(mention.get('matched_products', {})),
                        Json(mention.get('matched_locations', {})),
                        mention.get('rating'),
                        Json(mention.get('source_metadata', {})),
                        mention.get('extracted_date'),
                        mention.get('date_source'),
                        mention.get('date_confidence'),
                        mention.get('date_type'),
                        mention.get('date_extraction_method'),
                        mention.get('date_raw_value')
                    ))
                    
                    if cur.rowcount > 0:
                        inserted += 1
                        
                except Exception as e:
                    logger.error(f"Failed to insert mention in {db_name}: {str(e)}")
                    continue
            
            conn.commit()
            cur.close()
            logger.info(f"Inserted {inserted}/{len(mentions)} new mentions in {db_name}")
            
        except Exception as e:
            logger.error(f"Failed to insert mentions in {db_name}: {str(e)}")
            conn.rollback()
        finally:
            self.return_connection(conn, is_free)
        
        return inserted
    
    def close_all(self):
        """Close all database connections."""
        if self.freebis_pool:
            self.freebis_pool.closeall()
            logger.info("FREEBIS connections closed")
        
        if self.paidbis_pool:
            self.paidbis_pool.closeall()
            logger.info("PAIDBIS connections closed")
