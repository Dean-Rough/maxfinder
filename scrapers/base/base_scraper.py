import requests
from bs4 import BeautifulSoup
import time
import random
from typing import List, Dict, Optional
from dataclasses import dataclass
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import logging
from urllib.parse import urljoin, urlparse
import re

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class Product:
    title: str
    brand: str = "Nike"
    model: str = "Air Max 1"
    sku: str = ""
    gender: str = "unisex"
    image_url: str = ""
    product_url: str = ""
    original_price: float = 0.0
    current_price: float = 0.0
    sizes_available: List[str] = None
    in_stock: bool = False
    retailer: str = ""

class BaseScraper:
    def __init__(self, retailer_name: str, base_url: str):
        self.retailer_name = retailer_name
        self.base_url = base_url
        self.session = requests.Session()
        self.setup_headers()
        self.products = []
        
    def setup_headers(self):
        """Setup realistic headers for requests"""
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-GB,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def get_selenium_driver(self, headless=True):
        """Get configured Selenium driver"""
        options = Options()
        if headless:
            options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
        
        return webdriver.Chrome(options=options)
    
    def random_delay(self, min_delay=1, max_delay=3):
        """Add random delay between requests"""
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)
    
    def extract_price(self, price_text: str) -> Optional[float]:
        """Extract numeric price from text"""
        if not price_text:
            return None
        
        # Remove currency symbols and extract number
        price_match = re.search(r'[\d,]+\.?\d*', price_text.replace(',', ''))
        if price_match:
            try:
                return float(price_match.group())
            except ValueError:
                pass
        return None
    
    def calculate_discount(self, original_price: float, current_price: float) -> float:
        """Calculate discount percentage"""
        if original_price <= 0 or current_price <= 0:
            return 0.0
        
        discount = ((original_price - current_price) / original_price) * 100
        return round(discount, 1)
    
    def is_air_max_1(self, title: str) -> bool:
        """Check if product is Air Max 1"""
        title_lower = title.lower()
        air_max_patterns = [
            r'air\s*max\s*1(?:\s|$)',
            r'airmax\s*1(?:\s|$)',
            r'air\s*max\s*one(?:\s|$)',
        ]
        
        for pattern in air_max_patterns:
            if re.search(pattern, title_lower):
                return True
        return False
    
    def extract_sizes(self, size_text: str) -> List[str]:
        """Extract UK sizes 8-9 from size text"""
        target_sizes = ['8', '8.5', '9']
        found_sizes = []
        
        for size in target_sizes:
            if size in size_text:
                found_sizes.append(size)
        
        return found_sizes
    
    def scrape_products(self) -> List[Product]:
        """Main scraping method - to be implemented by subclasses"""
        raise NotImplementedError("Subclasses must implement scrape_products method")
    
    def filter_deals(self, min_discount: float = 30.0) -> List[Product]:
        """Filter products with minimum discount"""
        deals = []
        for product in self.products:
            discount = self.calculate_discount(product.original_price, product.current_price)
            if discount >= min_discount:
                deals.append(product)
        
        return deals
    
    def run_scrape(self, min_discount: float = 30.0) -> Dict:
        """Run complete scraping process"""
        logger.info(f"Starting scrape for {self.retailer_name}")
        
        try:
            start_time = time.time()
            
            # Scrape products
            self.products = self.scrape_products()
            
            # Filter for deals
            deals = self.filter_deals(min_discount)
            
            end_time = time.time()
            duration = round(end_time - start_time, 2)
            
            result = {
                'retailer': self.retailer_name,
                'total_products': len(self.products),
                'deals_found': len(deals),
                'min_discount': min_discount,
                'scrape_duration': duration,
                'deals': deals,
                'status': 'success'
            }
            
            logger.info(f"Scrape completed: {len(deals)} deals found in {duration}s")
            return result
            
        except Exception as e:
            logger.error(f"Scrape failed for {self.retailer_name}: {e}")
            return {
                'retailer': self.retailer_name,
                'status': 'failed',
                'error': str(e),
                'deals': []
            }
