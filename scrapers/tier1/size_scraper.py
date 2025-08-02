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
