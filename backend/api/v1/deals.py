from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel, validator, Field
from sqlalchemy.orm import Session
import logging
import re

from backend.services.deal_service import DealService
from backend.database.connection import get_db

router = APIRouter()
logger = logging.getLogger(__name__)

def get_deal_service(db: Session = Depends(get_db)) -> DealService:
    """Dependency injection for DealService"""
    return DealService(db)

class DealFilters(BaseModel):
    min_discount: int = Field(default=30, ge=0, le=90, description="Minimum discount percentage")
    max_discount: int = Field(default=90, ge=0, le=90, description="Maximum discount percentage")
    size_uk: Optional[str] = Field(default=None, pattern=r'^(\d+(\.\d)?|UK\s?\d+(\.\d)?)$', description="UK shoe size")
    retailer: Optional[str] = Field(default=None, max_length=100, description="Retailer name")
    in_stock: bool = Field(default=True, description="Only show in-stock items")
    limit: int = Field(default=50, ge=1, le=100, description="Number of results to return")
    offset: int = Field(default=0, ge=0, description="Number of results to skip")
    
    @validator('max_discount')
    def validate_max_discount(cls, v, values):
        if 'min_discount' in values and v < values['min_discount']:
            raise ValueError('max_discount must be greater than or equal to min_discount')
        return v
    
    @validator('retailer')
    def validate_retailer(cls, v):
        if v and not re.match(r'^[a-zA-Z0-9\s\-\?\&\.]+$', v):
            raise ValueError('Retailer name contains invalid characters')
        return v

def validate_deal_id(deal_id: int = Field(..., ge=1, description="Deal ID")):
    """Validate deal ID parameter"""
    return deal_id

@router.get("/")
async def get_deals(
    min_discount: int = Query(30, ge=0, le=90, description="Minimum discount percentage"),
    max_discount: int = Query(90, ge=0, le=90, description="Maximum discount percentage"),
    size_uk: Optional[str] = Query(None, max_length=10, description="UK shoe size"),
    retailer: Optional[str] = Query(None, max_length=100, description="Retailer name"),
    in_stock: bool = Query(True, description="Only show in-stock items"),
    limit: int = Query(50, ge=1, le=100, description="Number of results to return"),
    offset: int = Query(0, ge=0, description="Number of results to skip"),
    deal_service: DealService = Depends(get_deal_service)
):
    """Get filtered Air Max 1 deals with comprehensive validation"""
    logger.info(f"Getting deals with filters: min_discount={min_discount}, max_discount={max_discount}, retailer={retailer}")
    
    # Validate max_discount >= min_discount
    if max_discount < min_discount:
        raise HTTPException(
            status_code=400, 
            detail="max_discount must be greater than or equal to min_discount"
        )
    
    # Validate retailer name if provided
    if retailer and not re.match(r'^[a-zA-Z0-9\s\-\?\&\.]+$', retailer):
        raise HTTPException(
            status_code=400,
            detail="Retailer name contains invalid characters"
        )
    
    # Validate size_uk format if provided
    if size_uk and not re.match(r'^(\d+(\.\d)?|UK\s?\d+(\.\d)?)$', size_uk):
        raise HTTPException(
            status_code=400,
            detail="Invalid UK shoe size format. Use format like '8', '8.5', 'UK 8', or 'UK8'"
        )
    
    try:
        if retailer:
            deals = await deal_service.get_deals_by_retailer(retailer)
        else:
            deals = await deal_service.get_all_deals(skip=offset, limit=limit)
        
        # Apply additional filtering for discount range
        filtered_deals = [
            deal for deal in deals 
            if min_discount <= deal["discount_percentage"] <= max_discount
        ]
        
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
                    "savingsAmount": round(deal["original_price"] - deal["price"], 2),
                    "dealStart": deal["created_at"],
                    "retailerDomain": deal["retailer"].lower().replace(" ", "").replace("?", "") + ".co.uk"
                }
                for deal in filtered_deals
            ],
            "total": len(filtered_deals),
            "filters": {
                "min_discount": min_discount,
                "max_discount": max_discount,
                "size_uk": size_uk,
                "retailer": retailer,
                "in_stock": in_stock,
                "limit": limit,
                "offset": offset
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching deals: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch deals")

@router.get("/{deal_id}")
async def get_deal(
    deal_id: int = Depends(validate_deal_id),
    deal_service: DealService = Depends(get_deal_service)
):
    """Get specific deal details with validation"""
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
            "savingsAmount": round(deal["original_price"] - deal["price"], 2),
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
async def get_deals_summary(deal_service: DealService = Depends(get_deal_service)):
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
