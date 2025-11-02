from typing import List, Optional, Dict, Any
from datetime import datetime
import logging
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, desc

from backend.models.deals import Deal, Product, Retailer, Price

logger = logging.getLogger(__name__)

class DealService:
    """
    Service class for managing Air Max 1 deals.
    Handles business logic for deal operations using SQLAlchemy ORM.
    """

    def __init__(self, db: Session):
        self.db = db
        logger.info("DealService initialized with database session")
    
    async def get_all_deals(
        self,
        skip: int = 0,
        limit: int = 100,
        min_discount: Optional[int] = None,
        retailer: Optional[str] = None,
        size_uk: Optional[float] = None,
        in_stock_only: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Retrieve all deals with pagination and filters from database using ORM.

        Args:
            skip: Number of deals to skip
            limit: Maximum number of deals to return
            min_discount: Minimum discount percentage
            retailer: Filter by retailer name
            size_uk: Filter by UK size
            in_stock_only: Only show in-stock deals

        Returns:
            List of deal dictionaries
        """
        logger.info(f"Fetching deals with skip={skip}, limit={limit}, filters: discount={min_discount}, retailer={retailer}, size={size_uk}")

        try:
            # Build query with eager loading
            query = self.db.query(Deal).join(Product).join(Retailer).filter(Deal.is_active == True)

            # Apply filters
            if min_discount:
                query = query.filter(Deal.discount_percentage >= min_discount)

            if retailer:
                query = query.filter(Retailer.name.ilike(f"%{retailer}%"))

            if size_uk:
                query = query.filter(Deal.size_uk == size_uk)

            # Order by discount percentage descending
            query = query.order_by(desc(Deal.discount_percentage))

            # Apply pagination
            deals_db = query.offset(skip).limit(limit).all()

            # Convert to dictionaries
            deals = []
            for deal in deals_db:
                product = deal.product
                retailer_obj = product.retailer

                # Get stock status from latest price
                price = self.db.query(Price).filter(
                    and_(Price.product_id == product.id, Price.size_uk == deal.size_uk)
                ).order_by(desc(Price.scraped_at)).first()

                in_stock = price.in_stock if price else True

                if in_stock_only and not in_stock:
                    continue

                deal_dict = {
                    "id": deal.id,
                    "title": product.title,
                    "price": float(deal.deal_price),
                    "original_price": float(deal.original_price),
                    "retailer": retailer_obj.name,
                    "url": product.product_url,
                    "image_url": product.image_url,
                    "size_availability": [f"UK {deal.size_uk}"],
                    "discount_percentage": float(deal.discount_percentage),
                    "savings": float(deal.savings_amount),
                    "in_stock": in_stock,
                    "created_at": deal.created_at.isoformat() if deal.created_at else None
                }
                deals.append(deal_dict)

            logger.info(f"Returned {len(deals)} deals from database")
            return deals

        except Exception as e:
            logger.error(f"Error fetching deals: {e}", exc_info=True)
            return []
    
    async def get_deal_by_id(self, deal_id: int) -> Optional[Dict[str, Any]]:
        """
        Retrieve a specific deal by ID from database using ORM.

        Args:
            deal_id: The deal ID to search for

        Returns:
            Deal dictionary if found, None otherwise
        """
        logger.info(f"Fetching deal with ID: {deal_id}")

        try:
            deal = self.db.query(Deal).filter(
                and_(Deal.id == deal_id, Deal.is_active == True)
            ).first()

            if not deal:
                logger.warning(f"Deal with ID {deal_id} not found")
                return None

            product = deal.product
            retailer_obj = product.retailer

            # Get stock status
            price = self.db.query(Price).filter(
                and_(Price.product_id == product.id, Price.size_uk == deal.size_uk)
            ).order_by(desc(Price.scraped_at)).first()

            in_stock = price.in_stock if price else True

            return {
                "id": deal.id,
                "title": product.title,
                "price": float(deal.deal_price),
                "original_price": float(deal.original_price),
                "retailer": retailer_obj.name,
                "url": product.product_url,
                "image_url": product.image_url,
                "size_availability": [f"UK {deal.size_uk}"],
                "discount_percentage": float(deal.discount_percentage),
                "savings": float(deal.savings_amount),
                "in_stock": in_stock,
                "created_at": deal.created_at.isoformat() if deal.created_at else None,
                "sku": product.sku,
                "brand": product.brand,
                "model": product.model
            }

        except Exception as e:
            logger.error(f"Error fetching deal {deal_id}: {e}", exc_info=True)
            return None
    
    async def search_deals(self, query: str, min_discount: int = 0) -> List[Dict[str, Any]]:
        """
        Search deals by title and filter by minimum discount using ORM.

        Args:
            query: Search query string
            min_discount: Minimum discount percentage

        Returns:
            List of matching deals
        """
        logger.info(f"Searching deals with query='{query}', min_discount={min_discount}")

        try:
            deals_db = self.db.query(Deal).join(Product).join(Retailer).filter(
                and_(
                    Deal.is_active == True,
                    Product.title.ilike(f"%{query}%"),
                    Deal.discount_percentage >= min_discount
                )
            ).order_by(desc(Deal.discount_percentage)).all()

            deals = []
            for deal in deals_db:
                product = deal.product
                retailer_obj = product.retailer

                price = self.db.query(Price).filter(
                    and_(Price.product_id == product.id, Price.size_uk == deal.size_uk)
                ).order_by(desc(Price.scraped_at)).first()

                in_stock = price.in_stock if price else True

                deal_dict = {
                    "id": deal.id,
                    "title": product.title,
                    "price": float(deal.deal_price),
                    "original_price": float(deal.original_price),
                    "retailer": retailer_obj.name,
                    "url": product.product_url,
                    "image_url": product.image_url,
                    "size_availability": [f"UK {deal.size_uk}"],
                    "discount_percentage": float(deal.discount_percentage),
                    "savings": float(deal.savings_amount),
                    "in_stock": in_stock,
                    "created_at": deal.created_at.isoformat() if deal.created_at else None
                }
                deals.append(deal_dict)

            logger.info(f"Found {len(deals)} deals matching criteria")
            return deals

        except Exception as e:
            logger.error(f"Error searching deals: {e}", exc_info=True)
            return []
    
    async def get_deals_by_retailer(self, retailer: str) -> List[Dict[str, Any]]:
        """
        Get all deals from a specific retailer using ORM.

        Args:
            retailer: Retailer name

        Returns:
            List of deals from the specified retailer
        """
        logger.info(f"Fetching deals from retailer: {retailer}")

        try:
            deals_db = self.db.query(Deal).join(Product).join(Retailer).filter(
                and_(
                    Deal.is_active == True,
                    Retailer.name.ilike(retailer)
                )
            ).order_by(desc(Deal.discount_percentage)).all()

            deals = []
            for deal in deals_db:
                product = deal.product
                retailer_obj = product.retailer

                price = self.db.query(Price).filter(
                    and_(Price.product_id == product.id, Price.size_uk == deal.size_uk)
                ).order_by(desc(Price.scraped_at)).first()

                in_stock = price.in_stock if price else True

                deal_dict = {
                    "id": deal.id,
                    "title": product.title,
                    "price": float(deal.deal_price),
                    "original_price": float(deal.original_price),
                    "retailer": retailer_obj.name,
                    "url": product.product_url,
                    "image_url": product.image_url,
                    "size_availability": [f"UK {deal.size_uk}"],
                    "discount_percentage": float(deal.discount_percentage),
                    "savings": float(deal.savings_amount),
                    "in_stock": in_stock,
                    "created_at": deal.created_at.isoformat() if deal.created_at else None
                }
                deals.append(deal_dict)

            logger.info(f"Found {len(deals)} deals from {retailer}")
            return deals

        except Exception as e:
            logger.error(f"Error fetching deals from retailer {retailer}: {e}", exc_info=True)
            return []

    async def get_deal_stats(self) -> Dict[str, Any]:
        """
        Get statistics about deals in the database.

        Returns:
            Dictionary with deal statistics
        """
        try:
            total_deals = self.db.query(Deal).filter(Deal.is_active == True).count()
            total_retailers = self.db.query(Retailer).filter(Retailer.is_active == True).count()
            total_products = self.db.query(Product).filter(Product.is_active == True).count()

            # Average discount
            from sqlalchemy import func
            avg_discount = self.db.query(func.avg(Deal.discount_percentage)).filter(
                Deal.is_active == True
            ).scalar() or 0

            # Top retailer by deal count
            from sqlalchemy import func
            top_retailer = self.db.query(
                Retailer.name, func.count(Deal.id).label('deal_count')
            ).join(Product).join(Deal).filter(
                Deal.is_active == True
            ).group_by(Retailer.name).order_by(desc('deal_count')).first()

            return {
                "total_deals": total_deals,
                "total_retailers": total_retailers,
                "total_products": total_products,
                "average_discount": float(avg_discount),
                "top_retailer": top_retailer[0] if top_retailer else None,
                "top_retailer_deals": top_retailer[1] if top_retailer else 0
            }
        except Exception as e:
            logger.error(f"Error fetching deal stats: {e}", exc_info=True)
            return {}