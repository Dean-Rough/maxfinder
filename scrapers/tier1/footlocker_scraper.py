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
