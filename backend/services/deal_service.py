from typing import List, Optional, Dict, Any
from datetime import datetime
import logging
import subprocess
import json

logger = logging.getLogger(__name__)

class DealService:
    """
    Service class for managing Air Max 1 deals.
    Handles business logic for deal operations with real database queries.
    """
    
    def __init__(self):
        self.container_name = "maxfinder-postgres-1"
        logger.info("DealService initialized with database connection")
    
    def _execute_query(self, query: str) -> List[Dict[str, Any]]:
        """Execute SQL query in the database container and return results"""
        try:
            cmd = [
                "docker", "exec", "-e", "PGUSER=airmax1user", 
                self.container_name, "psql", "-d", "airmax1finder", 
                "-c", query, "-t", "-A", "-F", "|"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            lines = [line.strip() for line in result.stdout.strip().split('\n') if line.strip()]
            
            return lines
        except subprocess.CalledProcessError as e:
            logger.error(f"Database query failed: {e}")
            return []
    
    async def get_all_deals(self, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Retrieve all deals with pagination from real database.
        
        Args:
            skip: Number of deals to skip
            limit: Maximum number of deals to return
            
        Returns:
            List of deal dictionaries
        """
        logger.info(f"Fetching deals from database with skip={skip}, limit={limit}")
        
        query = f"""
        SELECT 
            d.id,
            p.title,
            d.deal_price as price,
            d.original_price,
            r.name as retailer,
            p.product_url as url,
            p.image_url,
            d.size_uk,
            d.discount_percentage,
            d.created_at
        FROM deals d
        JOIN products p ON d.product_id = p.id
        JOIN retailers r ON p.retailer_id = r.id
        WHERE d.is_active = true
        ORDER BY d.discount_percentage DESC
        LIMIT {limit} OFFSET {skip};
        """
        
        try:
            rows = self._execute_query(query)
            deals = []
            
            for row in rows:
                if not row:
                    continue
                    
                parts = row.split('|')
                if len(parts) >= 10:
                    deal = {
                        "id": int(parts[0]),
                        "title": parts[1],
                        "price": float(parts[2]),
                        "original_price": float(parts[3]),
                        "retailer": parts[4],
                        "url": parts[5],
                        "image_url": parts[6],
                        "size_availability": [f"UK {parts[7]}"],
                        "discount_percentage": float(parts[8]),
                        "created_at": parts[9]
                    }
                    deals.append(deal)
            
            logger.info(f"Returned {len(deals)} deals from database")
            return deals
            
        except Exception as e:
            logger.error(f"Error fetching deals: {e}")
            return []
    
    async def get_deal_by_id(self, deal_id: int) -> Optional[Dict[str, Any]]:
        """
        Retrieve a specific deal by ID from database.
        
        Args:
            deal_id: The deal ID to search for
            
        Returns:
            Deal dictionary if found, None otherwise
        """
        logger.info(f"Fetching deal with ID: {deal_id}")
        
        query = f"""
        SELECT 
            d.id,
            p.title,
            d.deal_price as price,
            d.original_price,
            r.name as retailer,
            p.product_url as url,
            p.image_url,
            d.size_uk,
            d.discount_percentage,
            d.created_at
        FROM deals d
        JOIN products p ON d.product_id = p.id
        JOIN retailers r ON p.retailer_id = r.id
        WHERE d.id = {deal_id} AND d.is_active = true;
        """
        
        try:
            rows = self._execute_query(query)
            if not rows:
                logger.warning(f"Deal with ID {deal_id} not found")
                return None
                
            row = rows[0]
            parts = row.split(',')
            if len(parts) >= 10:
                return {
                    "id": int(parts[0]),
                    "title": parts[1],
                    "price": float(parts[2]),
                    "original_price": float(parts[3]),
                    "retailer": parts[4],
                    "url": parts[5],
                    "image_url": parts[6],
                    "size_availability": [f"UK {parts[7]}"],
                    "discount_percentage": float(parts[8]),
                    "created_at": parts[9]
                }
            
        except Exception as e:
            logger.error(f"Error fetching deal {deal_id}: {e}")
        
        return None
    
    async def search_deals(self, query: str, min_discount: int = 0) -> List[Dict[str, Any]]:
        """
        Search deals by title and filter by minimum discount using database queries.
        
        Args:
            query: Search query string
            min_discount: Minimum discount percentage
            
        Returns:
            List of matching deals
        """
        logger.info(f"Searching deals with query='{query}', min_discount={min_discount}")
        
        sql_query = f"""
        SELECT 
            d.id,
            p.title,
            d.deal_price as price,
            d.original_price,
            r.name as retailer,
            p.product_url as url,
            p.image_url,
            d.size_uk,
            d.discount_percentage,
            d.created_at
        FROM deals d
        JOIN products p ON d.product_id = p.id
        JOIN retailers r ON p.retailer_id = r.id
        WHERE d.is_active = true 
        AND LOWER(p.title) LIKE LOWER('%{query}%')
        AND d.discount_percentage >= {min_discount}
        ORDER BY d.discount_percentage DESC;
        """
        
        try:
            rows = self._execute_query(sql_query)
            deals = []
            
            for row in rows:
                if not row:
                    continue
                    
                parts = row.split('|')
                if len(parts) >= 10:
                    deal = {
                        "id": int(parts[0]),
                        "title": parts[1],
                        "price": float(parts[2]),
                        "original_price": float(parts[3]),
                        "retailer": parts[4],
                        "url": parts[5],
                        "image_url": parts[6],
                        "size_availability": [f"UK {parts[7]}"],
                        "discount_percentage": float(parts[8]),
                        "created_at": parts[9]
                    }
                    deals.append(deal)
            
            logger.info(f"Found {len(deals)} deals matching criteria")
            return deals
            
        except Exception as e:
            logger.error(f"Error searching deals: {e}")
            return []
    
    async def get_deals_by_retailer(self, retailer: str) -> List[Dict[str, Any]]:
        """
        Get all deals from a specific retailer using database queries.
        
        Args:
            retailer: Retailer name
            
        Returns:
            List of deals from the specified retailer
        """
        logger.info(f"Fetching deals from retailer: {retailer}")
        
        sql_query = f"""
        SELECT 
            d.id,
            p.title,
            d.deal_price as price,
            d.original_price,
            r.name as retailer,
            p.product_url as url,
            p.image_url,
            d.size_uk,
            d.discount_percentage,
            d.created_at
        FROM deals d
        JOIN products p ON d.product_id = p.id
        JOIN retailers r ON p.retailer_id = r.id
        WHERE d.is_active = true 
        AND LOWER(r.name) = LOWER('{retailer}')
        ORDER BY d.discount_percentage DESC;
        """
        
        try:
            rows = self._execute_query(sql_query)
            deals = []
            
            for row in rows:
                if not row:
                    continue
                    
                parts = row.split('|')
                if len(parts) >= 10:
                    deal = {
                        "id": int(parts[0]),
                        "title": parts[1],
                        "price": float(parts[2]),
                        "original_price": float(parts[3]),
                        "retailer": parts[4],
                        "url": parts[5],
                        "image_url": parts[6],
                        "size_availability": [f"UK {parts[7]}"],
                        "discount_percentage": float(parts[8]),
                        "created_at": parts[9]
                    }
                    deals.append(deal)
            
            logger.info(f"Found {len(deals)} deals from {retailer}")
            return deals
            
        except Exception as e:
            logger.error(f"Error fetching deals from retailer {retailer}: {e}")
            return []