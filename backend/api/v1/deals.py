from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime, timedelta
import logging

from services.deal_service import DealService

router = APIRouter()
deal_service = DealService()
logger = logging.getLogger(__name__)

@router.get("/")
async def get_deals(
    min_discount: int = Query(30, ge=10, le=90),
    size_uk: Optional[str] = Query(None),
    retailer: Optional[str] = Query(None),
    in_stock: bool = Query(True),
    limit: int = Query(50, le=100),
    offset: int = Query(0)
):
    """Get filtered Air Max 1 deals"""
    logger.info(f"Getting deals with filters: min_discount={min_discount}, retailer={retailer}")
    
    try:
        if retailer:
            deals = await deal_service.get_deals_by_retailer(retailer)
        else:
            deals = await deal_service.get_all_deals(skip=offset, limit=limit)
        
        # Apply additional filtering for minimum discount
        filtered_deals = [deal for deal in deals if deal["discount_percentage"] >= min_discount]
        
        return {
            "deals": [
                {
                    "id": deal["id"],
                    "title": deal["title"],
                    "retailer": deal["retailer"],
                    "originalPrice": deal["original_price"],
                    "currentPrice": deal["price"],
                    "discount": deal["discount_percentage"],
                    "imageUrl": deal["image_url"],
                    "productUrl": deal["url"],
                    "size": deal["size_availability"][0] if deal["size_availability"] else "N/A",
                    "inStock": True,
                    "savingsAmount": deal["original_price"] - deal["price"],
                    "dealStart": deal["created_at"],
                    "retailerDomain": deal["retailer"].lower().replace(" ", "").replace("?", "") + ".co.uk"
                }
                for deal in filtered_deals
            ],
            "total": len(filtered_deals),
            "filters": {
                "min_discount": min_discount,
                "size_uk": size_uk,
                "retailer": retailer,
                "in_stock": in_stock
            }
        }
    except Exception as e:
        logger.error(f"Error fetching deals: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch deals")

@router.get("/{deal_id}")
async def get_deal(deal_id: int):
    """Get specific deal details"""
    logger.info(f"Getting deal with ID: {deal_id}")
    
    try:
        deal = await deal_service.get_deal_by_id(deal_id)
        if not deal:
            raise HTTPException(status_code=404, detail="Deal not found")
        
        return {
            "id": deal["id"],
            "title": deal["title"],
            "retailer": deal["retailer"],
            "originalPrice": deal["original_price"],
            "currentPrice": deal["price"],
            "discount": deal["discount_percentage"],
            "imageUrl": deal["image_url"],
            "productUrl": deal["url"],
            "size": deal["size_availability"][0] if deal["size_availability"] else "N/A",
            "savingsAmount": deal["original_price"] - deal["price"],
            "dealStart": deal["created_at"],
            "dealEnd": None,
            "isActive": True
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching deal {deal_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch deal")

@router.get("/stats/summary")
async def get_deals_summary():
    """Get deals summary statistics"""
    logger.info("Getting deals summary statistics")
    
    try:
        all_deals = await deal_service.get_all_deals()
        
        if not all_deals:
            return {
                "totalActiveDeals": 0,
                "totalRetailers": 0,
                "averageDiscount": 0,
                "bestDeal": None,
                "lastUpdated": datetime.utcnow().isoformat()
            }
        
        # Calculate statistics
        total_deals = len(all_deals)
        retailers = set(deal["retailer"] for deal in all_deals)
        total_retailers = len(retailers)
        
        avg_discount = sum(deal["discount_percentage"] for deal in all_deals) / total_deals
        best_deal = max(all_deals, key=lambda x: x["discount_percentage"])
        
        return {
            "totalActiveDeals": total_deals,
            "totalRetailers": total_retailers,
            "averageDiscount": round(avg_discount, 1),
            "bestDeal": {
                "discount": best_deal["discount_percentage"],
                "retailer": best_deal["retailer"],
                "title": best_deal["title"]
            },
            "lastUpdated": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting deals summary: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get deals summary")
