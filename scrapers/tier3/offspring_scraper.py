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
