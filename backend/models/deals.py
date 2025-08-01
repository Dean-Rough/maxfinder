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
