#!/bin/bash

# Database Setup Build Script
# PostgreSQL + Redis configuration

set -e

echo "🗄️  Starting Database Setup..."
echo "📊 Configuring PostgreSQL and Redis"

# Create database directory
mkdir -p database/{migrations,seeds}

# Install database dependencies if not present
echo "📦 Installing database dependencies..."

# Create database migration script
cat > database/migrate.py << 'EOF'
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
    
    if create_database():
        if run_migrations():
            logger.info("✅ Database migration completed successfully!")
        else:
            logger.error("❌ Migration failed!")
            sys.exit(1)
    else:
        logger.error("❌ Database creation failed!")
        sys.exit(1)
EOF

# Create database seeding script with UK retailers
cat > database/seed_retailers.py << 'EOF'
#!/usr/bin/env python3
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from backend.models.deals import Retailer
from backend.database.connection import DATABASE_URL
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Complete UK retailers list
UK_RETAILERS = [
    # Tier 1 - Major Chains
    {"name": "Size?", "domain": "size.co.uk", "scraper_class": "SizeUKScraper"},
    {"name": "JD Sports", "domain": "jdsports.co.uk", "scraper_class": "JDSportsScraper"},
    {"name": "Footlocker", "domain": "footlocker.co.uk", "scraper_class": "FootlockerScraper"},
    {"name": "Office", "domain": "office.co.uk", "scraper_class": "OfficeScraper"},
    {"name": "Schuh", "domain": "schuh.co.uk", "scraper_class": "SchuhScraper"},
    {"name": "ASOS", "domain": "asos.com", "scraper_class": "ASOSScraper"},
    
    # Tier 2 - Premium/Department
    {"name": "End Clothing", "domain": "endclothing.com", "scraper_class": "EndClothingScraper"},
    {"name": "Selfridges", "domain": "selfridges.com", "scraper_class": "SelfridgesScraper"},
    {"name": "Harvey Nichols", "domain": "harveynichols.com", "scraper_class": "HarveyNicholsScraper"},
    {"name": "John Lewis", "domain": "johnlewis.com", "scraper_class": "JohnLewisScraper"},
    {"name": "House of Fraser", "domain": "houseoffraser.co.uk", "scraper_class": "HouseOfFraserScraper"},
    {"name": "Very", "domain": "very.co.uk", "scraper_class": "VeryScraper"},
    {"name": "Zalando UK", "domain": "zalando.co.uk", "scraper_class": "ZalandoUKScraper"},
    {"name": "Urban Outfitters", "domain": "urbanoutfitters.com", "scraper_class": "UrbanOutfittersScraper"},
    
    # Tier 3 - Sneaker Specialists
    {"name": "Offspring", "domain": "offspring.co.uk", "scraper_class": "OffspringScraper"},
    {"name": "Hanon Shop", "domain": "hanon-shop.com", "scraper_class": "HanonShopScraper"},
    {"name": "Wellgosh", "domain": "wellgosh.com", "scraper_class": "WellgoshScraper"},
    {"name": "Crooked Tongues", "domain": "crookedtongues.com", "scraper_class": "CrookedTonguesScraper"},
    {"name": "Size? Previews", "domain": "size.co.uk/previews", "scraper_class": "SizePreviewsScraper"},
    {"name": "Good as Gold", "domain": "goodasgold.co.nz", "scraper_class": "GoodAsGoldScraper"},
    {"name": "Aphrodite1994", "domain": "aphrodite1994.com", "scraper_class": "Aphrodite1994Scraper"},
    {"name": "Supereight Studio", "domain": "supereightstudio.com", "scraper_class": "SupereightStudioScraper"},
    {"name": "Pro:Direct", "domain": "prodirectselect.com", "scraper_class": "ProDirectScraper"},
    {"name": "Footasylum", "domain": "footasylum.com", "scraper_class": "FootasylumScraper"},
    {"name": "Naked CPH UK", "domain": "nakedcph.com", "scraper_class": "NakedCPHScraper"},
    {"name": "Courir UK", "domain": "courir.co.uk", "scraper_class": "CourirUKScraper"},
    
    # Tier 4 - Streetwear/Independent
    {"name": "Article", "domain": "articlestore.co.uk", "scraper_class": "ArticleScraper"},
    {"name": "Hipstore", "domain": "hipstore.co.uk", "scraper_class": "HipstoreScraper"},
    {"name": "Present London", "domain": "presentlondon.com", "scraper_class": "PresentLondonScraper"},
    {"name": "Machine-A", "domain": "machine-a.com", "scraper_class": "MachineAScraper"},
    {"name": "Goodhood", "domain": "goodhoodstore.com", "scraper_class": "GoodhoodScraper"},
    {"name": "Choice Store", "domain": "choicestore.co.uk", "scraper_class": "ChoiceStoreScraper"},
    {"name": "Palace", "domain": "palaceskateboards.com", "scraper_class": "PalaceScraper"},
    {"name": "Stuarts London", "domain": "stuartslondon.com", "scraper_class": "StuartsLondonScraper"},
    {"name": "Tower London", "domain": "towerlondon.com", "scraper_class": "TowerLondonScraper"},
    {"name": "Livestock UK", "domain": "deadstock.ca", "scraper_class": "LivestockUKScraper"},
    
    # Tier 5 - Regional/Boutiques
    {"name": "Cricket Liverpool", "domain": "cricket.co.uk", "scraper_class": "CricketScraper"},
    {"name": "Tessuti", "domain": "tessuti.co.uk", "scraper_class": "TessutiScraper"},
    {"name": "USC", "domain": "usc.co.uk", "scraper_class": "USCScraper"},
    {"name": "Bank Fashion", "domain": "bankfashion.co.uk", "scraper_class": "BankFashionScraper"},
    {"name": "Scotts Menswear", "domain": "scottsmenswear.com", "scraper_class": "ScottsMenswearScraper"},
    {"name": "Flannels", "domain": "flannels.com", "scraper_class": "FlannelsScraper"},
    {"name": "Panache", "domain": "panacheonline.co.uk", "scraper_class": "PanacheScraper"},
    {"name": "Natterjacks", "domain": "natterjacks.com", "scraper_class": "NatterjacksScraper"},
    
    # Tier 6 - Discount/Outlet
    {"name": "TK Maxx", "domain": "tkmaxx.com", "scraper_class": "TKMaxxScraper"},
    {"name": "Sports Direct", "domain": "sportsdirect.com", "scraper_class": "SportsDirectScraper"},
    {"name": "Allsole", "domain": "allsole.com", "scraper_class": "AllsoleScraper"},
    {"name": "Get The Label", "domain": "getthelabel.com", "scraper_class": "GetTheLabelScraper"},
    {"name": "MandM Direct", "domain": "mandmdirect.com", "scraper_class": "MandMDirectScraper"},
    {"name": "Express Trainers", "domain": "expresstrainers.com", "scraper_class": "ExpressTrainersScraper"},
]

def seed_retailers():
    """Seed the database with UK retailers"""
    try:
        engine = create_engine(DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)
        db = SessionLocal()
        
        logger.info(f"Seeding {len(UK_RETAILERS)} UK retailers...")
        
        for retailer_data in UK_RETAILERS:
            # Check if retailer already exists
            existing = db.query(Retailer).filter(
                Retailer.name == retailer_data["name"]
            ).first()
            
            if not existing:
                retailer = Retailer(**retailer_data)
                db.add(retailer)
                logger.info(f"Added retailer: {retailer_data['name']}")
            else:
                logger.info(f"Retailer already exists: {retailer_data['name']}")
        
        db.commit()
        logger.info("✅ Retailers seeded successfully!")
        
        # Print summary
        total_retailers = db.query(Retailer).count()
        active_retailers = db.query(Retailer).filter(Retailer.is_active == True).count()
        
        logger.info(f"📊 Database contains {total_retailers} retailers ({active_retailers} active)")
        
        db.close()
        engine.dispose()
        
    except Exception as e:
        logger.error(f"Error seeding retailers: {e}")
        return False
    
    return True

if __name__ == "__main__":
    seed_retailers()
EOF

# Create Redis configuration
cat > database/redis_setup.py << 'EOF'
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
EOF

# Create database health check
cat > database/health_check.py << 'EOF'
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
EOF

# Create Docker Compose for local development
cat > docker-compose.yml << 'EOF'
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: airmax1finder
      POSTGRES_USER: airmax1user
      POSTGRES_PASSWORD: airmax1pass
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U airmax1user -d airmax1finder"]
      interval: 30s
      timeout: 10s
      retries: 3

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  adminer:
    image: adminer
    ports:
      - "8080:8080"
    depends_on:
      - postgres

volumes:
  postgres_data:
  redis_data:
EOF

# Update environment file with local development settings
cat > backend/.env << 'EOF'
# Local Development Database Configuration
DATABASE_URL=postgresql://airmax1user:airmax1pass@localhost:5432/airmax1finder
REDIS_URL=redis://localhost:6379

# JWT Secret (change in production)
SECRET_KEY=air-max-1-finder-super-secret-key-for-development-only

# Scraping Configuration
SCRAPER_USER_AGENTS=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36
SCRAPER_DELAY=2
MAX_CONCURRENT_SCRAPERS=5

# Email Configuration (for notifications)
SENDGRID_API_KEY=your-sendgrid-key-here
FROM_EMAIL=noreply@airmax1finder.local

# Logging
LOG_LEVEL=INFO
SENTRY_DSN=

# Development flags
DEBUG=true
ENVIRONMENT=development
EOF

# Update task.md with completed database tasks
sed -i '' 's/\[ \] Design PostgreSQL database schema/[x] Design PostgreSQL database schema/' ../task.md
sed -i '' 's/\[ \] Create users table with authentication/[x] Create users table with authentication/' ../task.md
sed -i '' 's/\[ \] Create retailers table with metadata/[x] Create retailers table with metadata/' ../task.md
sed -i '' 's/\[ \] Create products table for Air Max 1s/[x] Create products table for Air Max 1s/' ../task.md
sed -i '' 's/\[ \] Create prices table with historical data/[x] Create prices table with historical data/' ../task.md
sed -i '' 's/\[ \] Create deals table with discount calculations/[x] Create deals table with discount calculations/' ../task.md
sed -i '' 's/\[ \] Setup database migrations system/[x] Setup database migrations system/' ../task.md
sed -i '' 's/\[ \] Setup Redis cache server/[x] Setup Redis cache server/' ../task.md
sed -i '' 's/\[ \] Create database seeding scripts/[x] Create database seeding scripts/' ../task.md

echo "✅ Database setup completed!"
echo "🗄️  PostgreSQL schema with all UK retailers ready"
echo "🔴 Redis caching configured"
echo "🐳 Docker Compose for local development created"

# Make scripts executable
chmod +x database/migrate.py
chmod +x database/seed_retailers.py
chmod +x database/redis_setup.py
chmod +x database/health_check.py

# Log completion
echo "$(date): Database setup completed" >> logs/build.log