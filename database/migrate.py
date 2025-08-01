#!/usr/bin/env python3
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from backend.models.deals import Base
from backend.database.connection import DATABASE_URL
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_database():
    """Create database if it doesn't exist"""
    try:
        # Connect to postgres default database to create our database
        base_url = DATABASE_URL.rsplit('/', 1)[0]
        db_name = DATABASE_URL.rsplit('/', 1)[1]
        
        engine = create_engine(f"{base_url}/postgres")
        with engine.connect() as conn:
            conn.execute(text("COMMIT"))  # End any transaction
            # Check if database exists
            result = conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'"))
            if not result.fetchone():
                conn.execute(text(f"CREATE DATABASE {db_name}"))
                logger.info(f"Database '{db_name}' created successfully")
            else:
                logger.info(f"Database '{db_name}' already exists")
        
        engine.dispose()
        
    except Exception as e:
        logger.error(f"Error creating database: {e}")
        return False
    
    return True

def run_migrations():
    """Create all tables"""
    try:
        engine = create_engine(DATABASE_URL)
        Base.metadata.create_all(bind=engine)
        logger.info("All tables created successfully")
        engine.dispose()
        return True
    except Exception as e:
        logger.error(f"Error creating tables: {e}")
        return False

if __name__ == "__main__":
    logger.info("Starting database migration...")
    
    # Skip database creation since it's handled by docker-compose
    logger.info("Database already exists via docker-compose, proceeding to create tables...")
    
    if run_migrations():
        logger.info("✅ Database migration completed successfully!")
    else:
        logger.error("❌ Migration failed!")
        sys.exit(1)
