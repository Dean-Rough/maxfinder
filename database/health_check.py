#!/usr/bin/env python3
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from backend.database.connection import DATABASE_URL
import redis
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_postgresql():
    """Check PostgreSQL connection and tables"""
    try:
        engine = create_engine(DATABASE_URL)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            logger.info(f"✅ PostgreSQL connected: {version[:50]}...")
            
            # Check if tables exist
            result = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """))
            tables = [row[0] for row in result.fetchall()]
            logger.info(f"📋 Tables found: {', '.join(tables)}")
            
        engine.dispose()
        return True
        
    except Exception as e:
        logger.error(f"❌ PostgreSQL check failed: {e}")
        return False

def check_redis():
    """Check Redis connection"""
    try:
        redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379')
        r = redis.from_url(redis_url)
        
        # Test connection
        r.ping()
        info = r.info()
        logger.info(f"✅ Redis connected: v{info['redis_version']}")
        
        # Check memory usage
        used_memory = info['used_memory_human']
        logger.info(f"💾 Redis memory usage: {used_memory}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Redis check failed: {e}")
        return False

if __name__ == "__main__":
    logger.info("🔍 Running database health checks...")
    
    pg_ok = check_postgresql()
    redis_ok = check_redis()
    
    if pg_ok and redis_ok:
        logger.info("✅ All database systems healthy!")
    else:
        logger.error("❌ Database health check failed!")
        sys.exit(1)
