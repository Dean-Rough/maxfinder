#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scrapers.tier4.palace_scraper import PalaceScraper
from scrapers.tier4.goodhood_scraper import GoodhoodScraper
from scrapers.tier5.flannels_scraper import FlannelsScraper
from scrapers.tier6.tkmaxx_scraper import TKMaxxScraper
from scrapers.tier6.sports_direct_scraper import SportsDirectScraper
import logging
import json
import time
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Tier2ScraperCoordinator:
    def __init__(self):
        self.scrapers = [
            PalaceScraper(),
            GoodhoodScraper(),
            FlannelsScraper(),
            TKMaxxScraper(),
            SportsDirectScraper()
        ]
        self.results = []
    
    def run_all_scrapers(self, min_discount=30.0):
        """Run all Tier 4-6 scrapers"""
        logger.info(f"Starting Tier 4-6 scraper run with {len(self.scrapers)} scrapers")
        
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
                
                # Longer delay for boutique scrapers to be respectful
                time.sleep(3)
                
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
        
        logger.info(f"🎯 Tier 4-6 scraping completed!")
        logger.info(f"📊 {successful_scrapers}/{len(self.scrapers)} scrapers successful")
        logger.info(f"🛍️  {total_deals} total deals found")
        logger.info(f"⏱️  Completed in {duration}s")
        
        return summary
    
    def save_results(self, filename=None):
        """Save results to JSON file"""
        if not filename:
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"scraper_results_tier2_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(self.results, f, indent=2, default=str)
        
        logger.info(f"Results saved to {filename}")

if __name__ == "__main__":
    coordinator = Tier2ScraperCoordinator()
    summary = coordinator.run_all_scrapers(min_discount=30.0)
    coordinator.save_results()
    
    print(json.dumps(summary, indent=2, default=str))
