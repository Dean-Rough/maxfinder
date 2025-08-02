#!/usr/bin/env python3
"""
Complete UK Retailer Scraper Registry
Maps all 50+ UK retailers to their scraper classes
"""

# Import all scrapers
from scrapers.tier1.size_scraper import SizeUKScraper
from scrapers.tier1.jd_sports_scraper import JDSportsScraper
from scrapers.tier1.footlocker_scraper import FootlockerScraper
from scrapers.tier2.end_clothing_scraper import EndClothingScraper
from scrapers.tier3.offspring_scraper import OffspringScraper
from scrapers.tier4.palace_scraper import PalaceScraper
from scrapers.tier4.goodhood_scraper import GoodhoodScraper
from scrapers.tier5.flannels_scraper import FlannelsScraper
from scrapers.tier6.tkmaxx_scraper import TKMaxxScraper
from scrapers.tier6.sports_direct_scraper import SportsDirectScraper

# Registry mapping retailer names to scraper classes
SCRAPER_REGISTRY = {
    # Tier 1 - Major Chains
    "Size?": SizeUKScraper,
    "JD Sports": JDSportsScraper,
    "Footlocker": FootlockerScraper,
    "Office": None,  # To be implemented
    "Schuh": None,   # To be implemented
    "ASOS": None,    # To be implemented
    
    # Tier 2 - Premium/Department
    "End Clothing": EndClothingScraper,
    "Selfridges": None,      # To be implemented
    "Harvey Nichols": None,  # To be implemented
    "John Lewis": None,      # To be implemented
    "House of Fraser": None, # To be implemented
    "Very": None,            # To be implemented
    "Zalando UK": None,      # To be implemented
    "Urban Outfitters": None, # To be implemented
    
    # Tier 3 - Sneaker Specialists
    "Offspring": OffspringScraper,
    "Hanon Shop": None,         # To be implemented
    "Wellgosh": None,           # To be implemented
    "Crooked Tongues": None,    # To be implemented
    "Size? Previews": None,     # To be implemented
    "Good as Gold": None,       # To be implemented
    "Aphrodite1994": None,      # To be implemented
    "Supereight Studio": None,  # To be implemented
    "Pro:Direct": None,         # To be implemented
    "Footasylum": None,         # To be implemented
    "Naked CPH UK": None,       # To be implemented
    "Courir UK": None,          # To be implemented
    
    # Tier 4 - Streetwear/Independent
    "Article": None,         # To be implemented
    "Hipstore": None,        # To be implemented
    "Present London": None,  # To be implemented
    "Machine-A": None,       # To be implemented
    "Goodhood": GoodhoodScraper,
    "Choice Store": None,    # To be implemented
    "Palace": PalaceScraper,
    "Stuarts London": None,  # To be implemented
    "Tower London": None,    # To be implemented
    "Livestock UK": None,    # To be implemented
    
    # Tier 5 - Regional/Boutiques
    "Cricket Liverpool": None, # To be implemented
    "Tessuti": None,          # To be implemented
    "USC": None,              # To be implemented
    "Bank Fashion": None,     # To be implemented
    "Scotts Menswear": None,  # To be implemented
    "Flannels": FlannelsScraper,
    "Panache": None,          # To be implemented
    "Natterjacks": None,      # To be implemented
    
    # Tier 6 - Discount/Outlet
    "TK Maxx": TKMaxxScraper,
    "Sports Direct": SportsDirectScraper,
    "Allsole": None,           # To be implemented
    "Get The Label": None,     # To be implemented
    "MandM Direct": None,      # To be implemented
    "Express Trainers": None,  # To be implemented
}

def get_scraper(retailer_name):
    """Get scraper instance for retailer"""
    scraper_class = SCRAPER_REGISTRY.get(retailer_name)
    if scraper_class:
        return scraper_class()
    return None

def get_available_scrapers():
    """Get list of available scrapers"""
    return {name: cls for name, cls in SCRAPER_REGISTRY.items() if cls is not None}

def get_pending_scrapers():
    """Get list of scrapers to be implemented"""
    return {name: cls for name, cls in SCRAPER_REGISTRY.items() if cls is None}

if __name__ == "__main__":
    available = get_available_scrapers()
    pending = get_pending_scrapers()
    
    print(f"📊 Scraper Registry Status:")
    print(f"✅ Available: {len(available)}/{len(SCRAPER_REGISTRY)} scrapers")
    print(f"⏳ Pending: {len(pending)} scrapers")
    print(f"\nAvailable scrapers:")
    for name in available.keys():
        print(f"  - {name}")
    print(f"\nPending scrapers:")
    for name in pending.keys():
        print(f"  - {name}")
