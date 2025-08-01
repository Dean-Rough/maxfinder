#!/usr/bin/env python3
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from backend.models.deals import Retailer
from backend.database.connection import DATABASE_URL
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Complete UK retailers list
UK_RETAILERS = [
    # Tier 1 - Major Chains
    {"name": "Size?", "domain": "size.co.uk", "scraper_class": "SizeUKScraper"},
    {"name": "JD Sports", "domain": "jdsports.co.uk", "scraper_class": "JDSportsScraper"},
    {"name": "Footlocker", "domain": "footlocker.co.uk", "scraper_class": "FootlockerScraper"},
    {"name": "Office", "domain": "office.co.uk", "scraper_class": "OfficeScraper"},
    {"name": "Schuh", "domain": "schuh.co.uk", "scraper_class": "SchuhScraper"},
    {"name": "ASOS", "domain": "asos.com", "scraper_class": "ASOSScraper"},
    
    # Tier 2 - Premium/Department
    {"name": "End Clothing", "domain": "endclothing.com", "scraper_class": "EndClothingScraper"},
    {"name": "Selfridges", "domain": "selfridges.com", "scraper_class": "SelfridgesScraper"},
    {"name": "Harvey Nichols", "domain": "harveynichols.com", "scraper_class": "HarveyNicholsScraper"},
    {"name": "John Lewis", "domain": "johnlewis.com", "scraper_class": "JohnLewisScraper"},
    {"name": "House of Fraser", "domain": "houseoffraser.co.uk", "scraper_class": "HouseOfFraserScraper"},
    {"name": "Very", "domain": "very.co.uk", "scraper_class": "VeryScraper"},
    {"name": "Zalando UK", "domain": "zalando.co.uk", "scraper_class": "ZalandoUKScraper"},
    {"name": "Urban Outfitters", "domain": "urbanoutfitters.com", "scraper_class": "UrbanOutfittersScraper"},
    
    # Tier 3 - Sneaker Specialists
    {"name": "Offspring", "domain": "offspring.co.uk", "scraper_class": "OffspringScraper"},
    {"name": "Hanon Shop", "domain": "hanon-shop.com", "scraper_class": "HanonShopScraper"},
    {"name": "Wellgosh", "domain": "wellgosh.com", "scraper_class": "WellgoshScraper"},
    {"name": "Crooked Tongues", "domain": "crookedtongues.com", "scraper_class": "CrookedTonguesScraper"},
    {"name": "Size? Previews", "domain": "size.co.uk/previews", "scraper_class": "SizePreviewsScraper"},
    {"name": "Good as Gold", "domain": "goodasgold.co.nz", "scraper_class": "GoodAsGoldScraper"},
    {"name": "Aphrodite1994", "domain": "aphrodite1994.com", "scraper_class": "Aphrodite1994Scraper"},
    {"name": "Supereight Studio", "domain": "supereightstudio.com", "scraper_class": "SupereightStudioScraper"},
    {"name": "Pro:Direct", "domain": "prodirectselect.com", "scraper_class": "ProDirectScraper"},
    {"name": "Footasylum", "domain": "footasylum.com", "scraper_class": "FootasylumScraper"},
    {"name": "Naked CPH UK", "domain": "nakedcph.com", "scraper_class": "NakedCPHScraper"},
    {"name": "Courir UK", "domain": "courir.co.uk", "scraper_class": "CourirUKScraper"},
    
    # Tier 4 - Streetwear/Independent
    {"name": "Article", "domain": "articlestore.co.uk", "scraper_class": "ArticleScraper"},
    {"name": "Hipstore", "domain": "hipstore.co.uk", "scraper_class": "HipstoreScraper"},
    {"name": "Present London", "domain": "presentlondon.com", "scraper_class": "PresentLondonScraper"},
    {"name": "Machine-A", "domain": "machine-a.com", "scraper_class": "MachineAScraper"},
    {"name": "Goodhood", "domain": "goodhoodstore.com", "scraper_class": "GoodhoodScraper"},
    {"name": "Choice Store", "domain": "choicestore.co.uk", "scraper_class": "ChoiceStoreScraper"},
    {"name": "Palace", "domain": "palaceskateboards.com", "scraper_class": "PalaceScraper"},
    {"name": "Stuarts London", "domain": "stuartslondon.com", "scraper_class": "StuartsLondonScraper"},
    {"name": "Tower London", "domain": "towerlondon.com", "scraper_class": "TowerLondonScraper"},
    {"name": "Livestock UK", "domain": "deadstock.ca", "scraper_class": "LivestockUKScraper"},
    
    # Tier 5 - Regional/Boutiques
    {"name": "Cricket Liverpool", "domain": "cricket.co.uk", "scraper_class": "CricketScraper"},
    {"name": "Tessuti", "domain": "tessuti.co.uk", "scraper_class": "TessutiScraper"},
    {"name": "USC", "domain": "usc.co.uk", "scraper_class": "USCScraper"},
    {"name": "Bank Fashion", "domain": "bankfashion.co.uk", "scraper_class": "BankFashionScraper"},
    {"name": "Scotts Menswear", "domain": "scottsmenswear.com", "scraper_class": "ScottsMenswearScraper"},
    {"name": "Flannels", "domain": "flannels.com", "scraper_class": "FlannelsScraper"},
    {"name": "Panache", "domain": "panacheonline.co.uk", "scraper_class": "PanacheScraper"},
    {"name": "Natterjacks", "domain": "natterjacks.com", "scraper_class": "NatterjacksScraper"},
    
    # Tier 6 - Discount/Outlet
    {"name": "TK Maxx", "domain": "tkmaxx.com", "scraper_class": "TKMaxxScraper"},
    {"name": "Sports Direct", "domain": "sportsdirect.com", "scraper_class": "SportsDirectScraper"},
    {"name": "Allsole", "domain": "allsole.com", "scraper_class": "AllsoleScraper"},
    {"name": "Get The Label", "domain": "getthelabel.com", "scraper_class": "GetTheLabelScraper"},
    {"name": "MandM Direct", "domain": "mandmdirect.com", "scraper_class": "MandMDirectScraper"},
    {"name": "Express Trainers", "domain": "expresstrainers.com", "scraper_class": "ExpressTrainersScraper"},
]

def seed_retailers():
    """Seed the database with UK retailers"""
    try:
        engine = create_engine(DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)
        db = SessionLocal()
        
        logger.info(f"Seeding {len(UK_RETAILERS)} UK retailers...")
        
        for retailer_data in UK_RETAILERS:
            # Check if retailer already exists
            existing = db.query(Retailer).filter(
                Retailer.name == retailer_data["name"]
            ).first()
            
            if not existing:
                retailer = Retailer(**retailer_data)
                db.add(retailer)
                logger.info(f"Added retailer: {retailer_data['name']}")
            else:
                logger.info(f"Retailer already exists: {retailer_data['name']}")
        
        db.commit()
        logger.info("✅ Retailers seeded successfully!")
        
        # Print summary
        total_retailers = db.query(Retailer).count()
        active_retailers = db.query(Retailer).filter(Retailer.is_active == True).count()
        
        logger.info(f"📊 Database contains {total_retailers} retailers ({active_retailers} active)")
        
        db.close()
        engine.dispose()
        
    except Exception as e:
        logger.error(f"Error seeding retailers: {e}")
        return False
    
    return True

if __name__ == "__main__":
    seed_retailers()
