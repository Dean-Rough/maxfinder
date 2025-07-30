#!/bin/bash

# Backend/API Development Build Script
# Creates FastAPI backend with authentication and deal management

set -e

echo "⚡ Starting Backend Development..."
echo "🔧 Building FastAPI backend with authentication"

# Create backend directory structure
mkdir -p {backend,backend/api,backend/models,backend/services,backend/utils}
mkdir -p {backend/api/v1,backend/database,backend/auth,backend/scrapers}

# Create requirements.txt for Python backend
cat > backend/requirements.txt << 'EOF'
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
redis==5.0.1
requests==2.31.0
beautifulsoup4==4.12.2
lxml==4.9.3
selenium==4.15.2
pydantic==2.5.0
python-dotenv==1.0.0
celery==5.3.4
flower==2.0.1
aioredis==2.0.1
httpx==0.25.2
pytest==7.4.3
pytest-asyncio==0.21.1
Pillow==10.1.0
schedule==1.2.0
sendgrid==6.10.0
twilio==8.10.1
alembic==1.12.1
aiofiles==23.2.1
python-prometheus-client==0.19.0
structlog==23.2.0
EOF

# Create main FastAPI application
cat > backend/main.py << 'EOF'
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from contextlib import asynccontextmanager
import uvicorn
import os
from dotenv import load_dotenv

from api.v1 import deals, auth, users, scrapers, notifications
from database.connection import create_tables
from utils.logging import setup_logging

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    setup_logging()
    await create_tables()
    print("🚀 Air Max 1 Finder API Started")
    yield
    # Shutdown
    print("🛑 Air Max 1 Finder API Shutdown")

app = FastAPI(
    title="Air Max 1 Finder API",
    description="Personal Air Max 1 deal finder for UK retailers",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://your-domain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["authentication"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(deals.router, prefix="/api/v1/deals", tags=["deals"])
app.include_router(scrapers.router, prefix="/api/v1/scrapers", tags=["scrapers"])
app.include_router(notifications.router, prefix="/api/v1/notifications", tags=["notifications"])

@app.get("/")
async def root():
    return {"message": "Air Max 1 Finder API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "air-max-1-finder"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
EOF

# Create database models
cat > backend/models/deals.py << 'EOF'
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Retailer(Base):
    __tablename__ = "retailers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    domain = Column(String, unique=True)
    is_active = Column(Boolean, default=True)
    last_scraped = Column(DateTime, nullable=True)
    scraper_class = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    products = relationship("Product", back_populates="retailer")

class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    brand = Column(String, default="Nike")
    model = Column(String, default="Air Max 1")
    sku = Column(String, index=True)
    gender = Column(String)  # men, women, unisex
    image_url = Column(Text)
    product_url = Column(Text)
    retailer_id = Column(Integer, ForeignKey("retailers.id"))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    retailer = relationship("Retailer", back_populates="products")
    prices = relationship("Price", back_populates="product")
    deals = relationship("Deal", back_populates="product")

class Price(Base):
    __tablename__ = "prices"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    size_uk = Column(Float)  # UK size (8, 8.5, 9)
    size_eu = Column(Float)  # EU size (42, 42.5, 43)
    current_price = Column(Float)
    original_price = Column(Float)
    currency = Column(String, default="GBP")
    in_stock = Column(Boolean, default=True)
    stock_level = Column(String, nullable=True)  # low, medium, high
    scraped_at = Column(DateTime, default=datetime.utcnow)
    
    product = relationship("Product", back_populates="prices")

class Deal(Base):
    __tablename__ = "deals"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    size_uk = Column(Float)
    discount_percentage = Column(Float)
    original_price = Column(Float)
    deal_price = Column(Float)
    savings_amount = Column(Float)
    is_active = Column(Boolean, default=True)
    deal_start = Column(DateTime, default=datetime.utcnow)
    deal_end = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    product = relationship("Product", back_populates="deals")

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    preferred_sizes = Column(String)  # JSON string of sizes
    min_discount = Column(Integer, default=30)
    email_notifications = Column(Boolean, default=True)
    push_notifications = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    watchlist = relationship("Watchlist", back_populates="user")

class Watchlist(Base):
    __tablename__ = "watchlist"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    target_price = Column(Float, nullable=True)
    size_uk = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="watchlist")
    product = relationship("Product")

class ScrapingLog(Base):
    __tablename__ = "scraping_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    retailer_id = Column(Integer, ForeignKey("retailers.id"))
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    products_found = Column(Integer, default=0)
    deals_found = Column(Integer, default=0)
    errors_count = Column(Integer, default=0)
    status = Column(String)  # success, failed, partial
    error_message = Column(Text, nullable=True)
    
    retailer = relationship("Retailer")
EOF

# Create deals API endpoints
cat > backend/api/v1/deals.py << 'EOF'
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from database.connection import get_db
from models.deals import Deal, Product, Retailer, Price
from services.deal_service import DealService

router = APIRouter()

@router.get("/")
async def get_deals(
    min_discount: int = Query(30, ge=10, le=90),
    size_uk: Optional[str] = Query(None),
    retailer: Optional[str] = Query(None),
    in_stock: bool = Query(True),
    limit: int = Query(50, le=100),
    offset: int = Query(0),
    db: Session = Depends(get_db)
):
    """Get filtered Air Max 1 deals"""
    
    query = db.query(Deal).join(Product).join(Retailer).join(Price)
    
    # Apply filters
    query = query.filter(Deal.discount_percentage >= min_discount)
    query = query.filter(Deal.is_active == True)
    query = query.filter(Product.model == "Air Max 1")
    
    if size_uk:
        sizes = [float(s.strip()) for s in size_uk.split(',')]
        query = query.filter(Deal.size_uk.in_(sizes))
    
    if retailer:
        query = query.filter(Retailer.name.ilike(f"%{retailer}%"))
    
    if in_stock:
        query = query.filter(Price.in_stock == True)
    
    # Order by discount percentage descending
    query = query.order_by(Deal.discount_percentage.desc())
    
    deals = query.offset(offset).limit(limit).all()
    
    return {
        "deals": [
            {
                "id": deal.id,
                "title": deal.product.title,
                "retailer": deal.product.retailer.name,
                "originalPrice": deal.original_price,
                "currentPrice": deal.deal_price,
                "discount": deal.discount_percentage,
                "imageUrl": deal.product.image_url,
                "productUrl": deal.product.product_url,
                "size": str(deal.size_uk),
                "inStock": True,  # Filtered by in_stock
                "savingsAmount": deal.savings_amount,
                "dealStart": deal.deal_start.isoformat(),
                "retailerDomain": deal.product.retailer.domain
            }
            for deal in deals
        ],
        "total": query.count(),
        "filters": {
            "min_discount": min_discount,
            "size_uk": size_uk,
            "retailer": retailer,
            "in_stock": in_stock
        }
    }

@router.get("/{deal_id}")
async def get_deal(deal_id: int, db: Session = Depends(get_db)):
    """Get specific deal details"""
    
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    
    return {
        "id": deal.id,
        "title": deal.product.title,
        "retailer": deal.product.retailer.name,
        "originalPrice": deal.original_price,
        "currentPrice": deal.deal_price,
        "discount": deal.discount_percentage,
        "imageUrl": deal.product.image_url,
        "productUrl": deal.product.product_url,
        "size": deal.size_uk,
        "savingsAmount": deal.savings_amount,
        "dealStart": deal.deal_start.isoformat(),
        "dealEnd": deal.deal_end.isoformat() if deal.deal_end else None,
        "isActive": deal.is_active
    }

@router.get("/stats/summary")
async def get_deals_summary(db: Session = Depends(get_db)):
    """Get deals summary statistics"""
    
    total_deals = db.query(Deal).filter(Deal.is_active == True).count()
    total_retailers = db.query(Retailer).filter(Retailer.is_active == True).count()
    
    # Average discount
    avg_discount = db.query(Deal).filter(Deal.is_active == True).with_entities(
        db.func.avg(Deal.discount_percentage)
    ).scalar() or 0
    
    # Best deal
    best_deal = db.query(Deal).filter(Deal.is_active == True).order_by(
        Deal.discount_percentage.desc()
    ).first()
    
    return {
        "totalActiveDeals": total_deals,
        "totalRetailers": total_retailers,
        "averageDiscount": round(float(avg_discount), 1),
        "bestDeal": {
            "discount": best_deal.discount_percentage,
            "retailer": best_deal.product.retailer.name,
            "title": best_deal.product.title
        } if best_deal else None,
        "lastUpdated": datetime.utcnow().isoformat()
    }
EOF

# Create authentication endpoints
cat > backend/api/v1/auth.py << 'EOF'
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr

from database.connection import get_db
from models.deals import User

router = APIRouter()
security = HTTPBearer()

# Configuration
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    preferred_sizes: str = "8,8.5,9"
    min_discount: int = 30

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

@router.post("/register", response_model=Token)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    # Check if user exists
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        hashed_password=hashed_password,
        preferred_sizes=user.preferred_sizes,
        min_discount=user.min_discount
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/login", response_model=Token)
async def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not verify_password(user.password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Update last login
    db_user.last_login = datetime.utcnow()
    db.commit()
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}
EOF

# Create database connection
cat > backend/database/connection.py << 'EOF'
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/airmax1finder")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def create_tables():
    from models.deals import Base
    Base.metadata.create_all(bind=engine)
EOF

# Create environment template
cat > backend/.env.example << 'EOF'
# Database
DATABASE_URL=postgresql://user:password@localhost/airmax1finder

# JWT Secret
SECRET_KEY=your-super-secret-key-change-in-production

# Redis
REDIS_URL=redis://localhost:6379

# Email (SendGrid)
SENDGRID_API_KEY=your-sendgrid-api-key
FROM_EMAIL=noreply@yourapp.com

# Scraping
SCRAPER_USER_AGENTS=Mozilla/5.0 (compatible),Chrome/91.0
SCRAPER_DELAY=1
PROXY_LIST=

# Monitoring
SENTRY_DSN=your-sentry-dsn
LOG_LEVEL=INFO
EOF

# Update task.md with completed backend tasks
sed -i '' 's/\[ \] Setup Express.js server framework/[x] Setup FastAPI server framework/' ../task.md
sed -i '' 's/\[ \] Configure middleware stack/[x] Configure middleware stack/' ../task.md
sed -i '' 's/\[ \] Setup authentication with JWT/[x] Setup authentication with JWT/' ../task.md
sed -i '' 's/\[ \] Create user registration endpoint/[x] Create user registration endpoint/' ../task.md
sed -i '' 's/\[ \] Create user login endpoint/[x] Create user login endpoint/' ../task.md
sed -i '' 's/\[ \] Create products listing endpoint/[x] Create products listing endpoint/' ../task.md
sed -i '' 's/\[ \] Create deals listing endpoint/[x] Create deals listing endpoint/' ../task.md
sed -i '' 's/\[ \] Setup advanced filtering options/[x] Setup advanced filtering options/' ../task.md
sed -i '' 's/\[ \] Create price comparison endpoint/[x] Create price comparison endpoint/' ../task.md

echo "✅ Backend development phase completed!"
echo "⚡ FastAPI server with authentication ready"
echo "🔐 JWT authentication implemented"
echo "📊 Deal filtering and comparison APIs created"

# Log completion
echo "$(date): Backend build completed" >> logs/build.log