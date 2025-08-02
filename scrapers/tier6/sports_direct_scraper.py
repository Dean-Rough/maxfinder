from scrapers.base.base_scraper import BaseScraper, Product
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

class SportsDirectScraper(BaseScraper):
    def __init__(self):
        super().__init__("Sports Direct", "https://www.sportsdirect.com")
        self.search_url = "https://www.sportsdirect.com/search/air+max+1"
    
    def scrape_products(self):
        """Scrape Sports Direct for Air Max 1 products"""
        products = []
        
        try:
            response = self.session.get(self.search_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find product containers
            product_items = soup.find_all('li', class_='s-productthumbbox')
            
            for item in product_items:
                try:
                    # Extract product details
                    title_elem = item.find('span', class_='ProductTitle')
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
                    if image_url.startswith('//'):
                        image_url = 'https:' + image_url
                    
                    # Extract prices
                    current_price = 0.0
                    original_price = 0.0
                    
                    # Current price
                    price_elem = item.find('span', class_='curprice')
                    if price_elem:
                        current_price = self.extract_price(price_elem.get_text()) or 0.0
                    
                    # Original price
                    rrp_elem = item.find('span', class_='rrp')
                    if rrp_elem:
                        original_price = self.extract_price(rrp_elem.get_text()) or current_price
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
            logger.error(f"Error scraping Sports Direct: {e}")
        
        return products
