from scrapers.base.base_scraper import BaseScraper, Product
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

class FlannelsScraper(BaseScraper):
    def __init__(self):
        super().__init__("Flannels", "https://www.flannels.com")
        self.search_url = "https://www.flannels.com/search?q=air+max+1"
    
    def scrape_products(self):
        """Scrape Flannels for Air Max 1 products"""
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
                    title_elem = item.find('a', class_='itemTitle')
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
                    current_price = 0.0
                    original_price = 0.0
                    
                    price_container = item.find('div', class_='price')
                    if price_container:
                        current_price_elem = price_container.find('span', class_='nowPrice')
                        if current_price_elem:
                            current_price = self.extract_price(current_price_elem.get_text()) or 0.0
                        
                        was_price_elem = price_container.find('span', class_='wasPrice')
                        if was_price_elem:
                            original_price = self.extract_price(was_price_elem.get_text()) or current_price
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
            logger.error(f"Error scraping Flannels: {e}")
        
        return products
