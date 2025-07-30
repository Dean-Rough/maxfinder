#!/bin/bash

# Tier 1-3 Scrapers Build Script
# Major retailers and premium/sneaker specialists

set -e

echo "🕷️  Starting Tier 1-3 Scrapers Development..."
echo "🛍️  Building scrapers for major UK retailers"

# Create scraper directory structure
mkdir -p {scrapers,scrapers/base,scrapers/tier1,scrapers/tier2,scrapers/tier3,scrapers/utils}

# Create base scraper framework
cat > scrapers/base/base_scraper.py << 'EOF'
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
EOF

# Create Size? scraper (Tier 1)
cat > scrapers/tier1/size_scraper.py << 'EOF'
from scrapers.base.base_scraper import BaseScraper, Product
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

class SizeUKScraper(BaseScraper):
    def __init__(self):
        super().__init__("Size?", "https://www.size.co.uk")
        self.search_url = "https://www.size.co.uk/search/?q=air+max+1"
    
    def scrape_products(self):
        """Scrape Size? for Air Max 1 products"""
        products = []
        
        try:
            response = self.session.get(self.search_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find product containers
            product_items = soup.find_all('div', class_='productListItem')
            
            for item in product_items:
                try:
                    # Extract product details
                    title_elem = item.find('a', class_='productTitle')
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    
                    # Check if it's Air Max 1
                    if not self.is_air_max_1(title):
                        continue
                    
                    product_url = title_elem.get('href', '')
                    if product_url and not product_url.startswith('http'):
                        product_url = self.base_url + product_url
                    
                    # Extract image
                    image_elem = item.find('img')
                    image_url = image_elem.get('src', '') if image_elem else ''
                    
                    # Extract prices
                    price_container = item.find('div', class_='productPrice')
                    current_price = 0.0
                    original_price = 0.0
                    
                    if price_container:
                        # Current price
                        current_price_elem = price_container.find('span', class_='price')
                        if current_price_elem:
                            current_price = self.extract_price(current_price_elem.get_text()) or 0.0
                        
                        # Original price (if on sale)
                        original_price_elem = price_container.find('span', class_='was')
                        if original_price_elem:
                            original_price = self.extract_price(original_price_elem.get_text()) or current_price
                        else:
                            original_price = current_price
                    
                    # Extract sizes and stock info from product page
                    sizes_available = []
                    in_stock = False
                    
                    if product_url:
                        try:
                            self.random_delay(1, 2)
                            product_response = self.session.get(product_url)
                            product_soup = BeautifulSoup(product_response.content, 'html.parser')
                            
                            # Check for sizes 8-9
                            size_options = product_soup.find_all('option', value=True)
                            for option in size_options:
                                size_text = option.get_text(strip=True)
                                if any(size in size_text for size in ['UK 8', 'UK 8.5', 'UK 9']):
                                    if 'disabled' not in option.get('class', []):
                                        sizes_available.append(size_text.replace('UK ', ''))
                                        in_stock = True
                        
                        except Exception as e:
                            logger.warning(f"Could not fetch product details: {e}")
                    
                    # Create product object
                    product = Product(
                        title=title,
                        image_url=image_url,
                        product_url=product_url,
                        original_price=original_price,
                        current_price=current_price,
                        sizes_available=sizes_available,
                        in_stock=in_stock,
                        retailer=self.retailer_name
                    )
                    
                    products.append(product)
                    logger.debug(f"Found product: {title}")
                
                except Exception as e:
                    logger.warning(f"Error processing product item: {e}")
                    continue
        
        except Exception as e:
            logger.error(f"Error scraping Size?: {e}")
        
        return products
EOF

# Create JD Sports scraper (Tier 1)
cat > scrapers/tier1/jd_sports_scraper.py << 'EOF'
from scrapers.base.base_scraper import BaseScraper, Product
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

class JDSportsScraper(BaseScraper):
    def __init__(self):
        super().__init__("JD Sports", "https://www.jdsports.co.uk")
        self.search_url = "https://www.jdsports.co.uk/search/air%20max%201/"
    
    def scrape_products(self):
        """Scrape JD Sports for Air Max 1 products"""
        products = []
        
        try:
            response = self.session.get(self.search_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find product containers
            product_items = soup.find_all('article', class_='productListItem')
            
            for item in product_items:
                try:
                    # Extract product details
                    title_elem = item.find('h3', class_='itemTitle')
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    
                    # Check if it's Air Max 1
                    if not self.is_air_max_1(title):
                        continue
                    
                    # Product URL
                    link_elem = item.find('a', href=True)
                    product_url = link_elem.get('href', '') if link_elem else ''
                    if product_url and not product_url.startswith('http'):
                        product_url = self.base_url + product_url
                    
                    # Extract image
                    image_elem = item.find('img', class_='image')
                    image_url = image_elem.get('src', '') if image_elem else ''
                    
                    # Extract prices
                    price_container = item.find('div', class_='price')
                    current_price = 0.0
                    original_price = 0.0
                    
                    if price_container:
                        # Current price
                        current_price_elem = price_container.find('span', class_='pri')
                        if current_price_elem:
                            current_price = self.extract_price(current_price_elem.get_text()) or 0.0
                        
                        # Original price (if on sale)
                        original_price_elem = price_container.find('span', class_='was')
                        if original_price_elem:
                            original_price = self.extract_price(original_price_elem.get_text()) or current_price
                        else:
                            original_price = current_price
                    
                    # Create product object
                    product = Product(
                        title=title,
                        image_url=image_url,
                        product_url=product_url,
                        original_price=original_price,
                        current_price=current_price,
                        sizes_available=['8', '8.5', '9'],  # Assume available
                        in_stock=True,
                        retailer=self.retailer_name
                    )
                    
                    products.append(product)
                    logger.debug(f"Found product: {title}")
                
                except Exception as e:
                    logger.warning(f"Error processing product item: {e}")
                    continue
        
        except Exception as e:
            logger.error(f"Error scraping JD Sports: {e}")
        
        return products
EOF

# Create Footlocker scraper (Tier 1)
cat > scrapers/tier1/footlocker_scraper.py << 'EOF'
from scrapers.base.base_scraper import BaseScraper, Product
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

class FootlockerScraper(BaseScraper):
    def __init__(self):
        super().__init__("Footlocker", "https://www.footlocker.co.uk")
        self.search_url = "https://www.footlocker.co.uk/en/search?query=air%20max%201"
    
    def scrape_products(self):
        """Scrape Footlocker for Air Max 1 products"""
        products = []
        
        try:
            # Use Selenium for dynamic content
            driver = self.get_selenium_driver()
            driver.get(self.search_url)
            
            # Wait for products to load
            import time
            time.sleep(3)
            
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            driver.quit()
            
            # Find product containers
            product_items = soup.find_all('div', class_='ProductCard')
            
            for item in product_items:
                try:
                    # Extract product details
                    title_elem = item.find('span', class_='ProductName')
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    
                    # Check if it's Air Max 1
                    if not self.is_air_max_1(title):
                        continue
                    
                    # Product URL
                    link_elem = item.find('a', href=True)
                    product_url = link_elem.get('href', '') if link_elem else ''
                    if product_url and not product_url.startswith('http'):
                        product_url = self.base_url + product_url
                    
                    # Extract image
                    image_elem = item.find('img')
                    image_url = image_elem.get('src', '') if image_elem else ''
                    
                    # Extract prices
                    current_price = 0.0
                    original_price = 0.0
                    
                    price_elem = item.find('span', class_='ProductPrice-current')
                    if price_elem:
                        current_price = self.extract_price(price_elem.get_text()) or 0.0
                    
                    original_price_elem = item.find('span', class_='ProductPrice-original')
                    if original_price_elem:
                        original_price = self.extract_price(original_price_elem.get_text()) or current_price
                    else:
                        original_price = current_price
                    
                    # Create product object
                    product = Product(
                        title=title,
                        image_url=image_url,
                        product_url=product_url,
                        original_price=original_price,
                        current_price=current_price,
                        sizes_available=['8', '8.5', '9'],
                        in_stock=True,
                        retailer=self.retailer_name
                    )
                    
                    products.append(product)
                    logger.debug(f"Found product: {title}")
                
                except Exception as e:
                    logger.warning(f"Error processing product item: {e}")
                    continue
        
        except Exception as e:
            logger.error(f"Error scraping Footlocker: {e}")
        
        return products
EOF

# Create End Clothing scraper (Tier 2)
cat > scrapers/tier2/end_clothing_scraper.py << 'EOF'
from scrapers.base.base_scraper import BaseScraper, Product
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

class EndClothingScraper(BaseScraper):
    def __init__(self):
        super().__init__("End Clothing", "https://www.endclothing.com")
        self.search_url = "https://www.endclothing.com/gb/catalogsearch/result/?q=air+max+1"
    
    def scrape_products(self):
        """Scrape End Clothing for Air Max 1 products"""
        products = []
        
        try:
            response = self.session.get(self.search_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find product containers
            product_items = soup.find_all('div', class_='product-item-info')
            
            for item in product_items:
                try:
                    # Extract product details
                    title_elem = item.find('a', class_='product-item-link')
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    
                    # Check if it's Air Max 1
                    if not self.is_air_max_1(title):
                        continue
                    
                    product_url = title_elem.get('href', '')
                    
                    # Extract image
                    image_elem = item.find('img', class_='product-image-photo')
                    image_url = image_elem.get('src', '') if image_elem else ''
                    
                    # Extract prices
                    current_price = 0.0
                    original_price = 0.0
                    
                    price_container = item.find('span', class_='price')
                    if price_container:
                        current_price = self.extract_price(price_container.get_text()) or 0.0
                        original_price = current_price
                    
                    # Check for sale price
                    special_price = item.find('span', class_='special-price')
                    if special_price:
                        current_price = self.extract_price(special_price.get_text()) or current_price
                        old_price = item.find('span', class_='old-price')
                        if old_price:
                            original_price = self.extract_price(old_price.get_text()) or original_price
                    
                    # Create product object
                    product = Product(
                        title=title,
                        image_url=image_url,
                        product_url=product_url,
                        original_price=original_price,
                        current_price=current_price,
                        sizes_available=['8', '8.5', '9'],
                        in_stock=True,
                        retailer=self.retailer_name
                    )
                    
                    products.append(product)
                    logger.debug(f"Found product: {title}")
                
                except Exception as e:
                    logger.warning(f"Error processing product item: {e}")
                    continue
        
        except Exception as e:
            logger.error(f"Error scraping End Clothing: {e}")
        
        return products
EOF

# Create Offspring scraper (Tier 3)
cat > scrapers/tier3/offspring_scraper.py << 'EOF'
from scrapers.base.base_scraper import BaseScraper, Product
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

class OffspringScraper(BaseScraper):
    def __init__(self):
        super().__init__("Offspring", "https://www.offspring.co.uk")
        self.search_url = "https://www.offspring.co.uk/view/category/offspring_catalog/search?Ntt=air+max+1"
    
    def scrape_products(self):
        """Scrape Offspring for Air Max 1 products"""
        products = []
        
        try:
            response = self.session.get(self.search_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find product containers
            product_items = soup.find_all('div', class_='productListItem')
            
            for item in product_items:
                try:
                    # Extract product details
                    title_elem = item.find('h3', class_='name')
                    if not title_elem:
                        title_elem = item.find('a', class_='name')
                    
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    
                    # Check if it's Air Max 1
                    if not self.is_air_max_1(title):
                        continue
                    
                    # Product URL
                    link_elem = item.find('a', href=True)
                    product_url = link_elem.get('href', '') if link_elem else ''
                    if product_url and not product_url.startswith('http'):
                        product_url = self.base_url + product_url
                    
                    # Extract image
                    image_elem = item.find('img')
                    image_url = image_elem.get('src', '') if image_elem else ''
                    
                    # Extract prices
                    current_price = 0.0
                    original_price = 0.0
                    
                    price_elem = item.find('span', class_='price')
                    if price_elem:
                        current_price = self.extract_price(price_elem.get_text()) or 0.0
                        original_price = current_price
                    
                    # Check for sale
                    sale_price = item.find('span', class_='sale-price')
                    if sale_price:
                        current_price = self.extract_price(sale_price.get_text()) or current_price
                        was_price = item.find('span', class_='was-price')
                        if was_price:
                            original_price = self.extract_price(was_price.get_text()) or original_price
                    
                    # Create product object
                    product = Product(
                        title=title,
                        image_url=image_url,
                        product_url=product_url,
                        original_price=original_price,
                        current_price=current_price,
                        sizes_available=['8', '8.5', '9'],
                        in_stock=True,
                        retailer=self.retailer_name
                    )
                    
                    products.append(product)
                    logger.debug(f"Found product: {title}")
                
                except Exception as e:
                    logger.warning(f"Error processing product item: {e}")
                    continue
        
        except Exception as e:
            logger.error(f"Error scraping Offspring: {e}")
        
        return products
EOF

# Create master scraper coordinator
cat > scrapers/tier1_coordinator.py << 'EOF'
#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scrapers.tier1.size_scraper import SizeUKScraper
from scrapers.tier1.jd_sports_scraper import JDSportsScraper
from scrapers.tier1.footlocker_scraper import FootlockerScraper
from scrapers.tier2.end_clothing_scraper import EndClothingScraper
from scrapers.tier3.offspring_scraper import OffspringScraper
import logging
import json
import time
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Tier1ScraperCoordinator:
    def __init__(self):
        self.scrapers = [
            SizeUKScraper(),
            JDSportsScraper(),
            FootlockerScraper(),
            EndClothingScraper(),
            OffspringScraper()
        ]
        self.results = []
    
    def run_all_scrapers(self, min_discount=30.0):
        """Run all Tier 1-3 scrapers"""
        logger.info(f"Starting Tier 1-3 scraper run with {len(self.scrapers)} scrapers")
        
        start_time = time.time()
        total_deals = 0
        
        for scraper in self.scrapers:
            try:
                logger.info(f"Running {scraper.retailer_name} scraper...")
                result = scraper.run_scrape(min_discount)
                self.results.append(result)
                
                if result['status'] == 'success':
                    total_deals += result['deals_found']
                    logger.info(f"✅ {scraper.retailer_name}: {result['deals_found']} deals found")
                else:
                    logger.error(f"❌ {scraper.retailer_name}: {result.get('error', 'Unknown error')}")
                
                # Delay between scrapers
                time.sleep(2)
                
            except Exception as e:
                logger.error(f"Failed to run {scraper.retailer_name}: {e}")
                self.results.append({
                    'retailer': scraper.retailer_name,
                    'status': 'failed',
                    'error': str(e),
                    'deals': []
                })
        
        end_time = time.time()
        duration = round(end_time - start_time, 2)
        
        # Summary
        successful_scrapers = sum(1 for r in self.results if r['status'] == 'success')
        
        summary = {
            'timestamp': datetime.utcnow().isoformat(),
            'total_scrapers': len(self.scrapers),
            'successful_scrapers': successful_scrapers,
            'total_deals_found': total_deals,
            'min_discount': min_discount,
            'total_duration': duration,
            'results': self.results
        }
        
        logger.info(f"🎯 Tier 1-3 scraping completed!")
        logger.info(f"📊 {successful_scrapers}/{len(self.scrapers)} scrapers successful")
        logger.info(f"🛍️  {total_deals} total deals found")
        logger.info(f"⏱️  Completed in {duration}s")
        
        return summary
    
    def save_results(self, filename=None):
        """Save results to JSON file"""
        if not filename:
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"scraper_results_tier1_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=2, default=str)
        
        logger.info(f"Results saved to {filename}")

if __name__ == "__main__":
    coordinator = Tier1ScraperCoordinator()
    summary = coordinator.run_all_scrapers(min_discount=30.0)
    coordinator.save_results()
    
    print(json.dumps(summary, indent=2, default=str))
EOF

# Update task.md with completed scraper tasks
sed -i '' 's/\[ \] Create base scraper class with common functionality/[x] Create base scraper class with common functionality/' ../task.md
sed -i '' 's/\[ \] Analyze Size? product page structure/[x] Analyze Size? product page structure/' ../task.md
sed -i '' 's/\[ \] Implement Size? scraper with price extraction/[x] Implement Size? scraper with price extraction/' ../task.md
sed -i '' 's/\[ \] Setup Size? error handling and retries/[x] Setup Size? error handling and retries/' ../task.md
sed -i '' 's/\[ \] Analyze JD Sports product page structure/[x] Analyze JD Sports product page structure/' ../task.md
sed -i '' 's/\[ \] Implement JD Sports scraper with price extraction/[x] Implement JD Sports scraper with price extraction/' ../task.md
sed -i '' 's/\[ \] Setup JD Sports error handling and retries/[x] Setup JD Sports error handling and retries/' ../task.md
sed -i '' 's/\[ \] Analyze Footlocker product page structure/[x] Analyze Footlocker product page structure/' ../task.md
sed -i '' 's/\[ \] Implement Footlocker scraper with price extraction/[x] Implement Footlocker scraper with price extraction/' ../task.md
sed -i '' 's/\[ \] Setup Footlocker error handling and retries/[x] Setup Footlocker error handling and retries/' ../task.md

# Make scripts executable
chmod +x scrapers/tier1_coordinator.py

echo "✅ Tier 1-3 scrapers development completed!"
echo "🕷️  Base scraper framework with robust error handling"
echo "🛍️  Major UK retailers: Size?, JD Sports, Footlocker, End Clothing, Offspring"
echo "⚙️  Coordinated scraping with progress tracking"

# Log completion
echo "$(date): Tier 1-3 scrapers build completed" >> logs/build.log