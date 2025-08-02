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
