#!/usr/bin/env python3
import redis
import json
import os
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_redis():
    """Setup Redis connection and initial configuration"""
    try:
        redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379')
        r = redis.from_url(redis_url)
        
        # Test connection
        r.ping()
        logger.info("✅ Redis connection successful")
        
        # Setup initial cache structure
        cache_config = {
            "deals_cache_ttl": 300,  # 5 minutes
            "price_cache_ttl": 600,  # 10 minutes
            "scraper_cache_ttl": 3600,  # 1 hour
            "api_rate_limit": 100,  # requests per minute
            "notification_queue": "airmax1_notifications",
            "scraper_queue": "airmax1_scrapers"
        }
        
        r.hset("cache_config", mapping=cache_config)
        logger.info("🔧 Redis cache configuration set")
        
        # Initialize rate limiting
        r.set("api_requests_count", 0, ex=60)
        
        # Setup notification queues
        r.delete("airmax1_notifications")  # Clear existing
        r.delete("airmax1_scrapers")  # Clear existing
        
        logger.info("🔔 Notification queues initialized")
        
        return True
        
    except Exception as e:
        logger.error(f"Redis setup failed: {e}")
        return False

if __name__ == "__main__":
    setup_redis()
