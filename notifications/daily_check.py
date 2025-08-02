#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from notifications.services.email_service import EmailService
from notifications.services.push_service import PushNotificationService
from backend.models.deals import User, Deal, Product, Retailer
from backend.database.connection import SessionLocal
import logging
from datetime import datetime, timedelta
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DailyNotificationService:
    def __init__(self):
        self.email_service = EmailService()
        self.push_service = PushNotificationService()
        self.db = SessionLocal()
    
    def get_recent_deals(self, hours=24):
        """Get deals from the last 24 hours"""
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        
        deals = self.db.query(Deal).join(Product).join(Retailer).filter(
            Deal.created_at >= cutoff_time,
            Deal.is_active == True,
            Deal.discount_percentage >= 30  # Minimum 30% discount
        ).all()
        
        return deals
    
    def format_deals_for_email(self, deals):
        """Format deals for email template"""
        formatted_deals = []
        
        for deal in deals:
            formatted_deal = {
                'id': deal.id,
                'title': deal.product.title,
                'retailer': deal.product.retailer.name,
                'image_url': deal.product.image_url,
                'product_url': deal.product.product_url,
                'current_price': deal.deal_price,
                'original_price': deal.original_price,
                'discount_percentage': deal.discount_percentage,
                'sizes_available': [str(deal.size_uk)],  # Convert to string for template
                'in_stock': True  # Assuming in stock if deal is active
            }
            formatted_deals.append(formatted_deal)
        
        return formatted_deals
    
    def send_daily_notifications(self):
        """Send daily notifications to all users"""
        logger.info("Starting daily notification send...")
        
        # Get recent deals
        recent_deals = self.get_recent_deals()
        if not recent_deals:
            logger.info("No new deals found in the last 24 hours")
            return
        
        formatted_deals = self.format_deals_for_email(recent_deals)
        logger.info(f"Found {len(formatted_deals)} deals to notify about")
        
        # Get all active users with email notifications enabled
        users = self.db.query(User).filter(
            User.is_active == True,
            User.email_notifications == True
        ).all()
        
        sent_count = 0
        failed_count = 0
        
        for user in users:
            try:
                # Parse user preferences
                user_preferences = {
                    'min_discount': user.min_discount,
                    'preferred_sizes': user.preferred_sizes.split(',') if user.preferred_sizes else ['8', '8.5', '9']
                }
                
                # Send email notification
                success = self.email_service.send_daily_deals_email(
                    user.email, 
                    formatted_deals, 
                    user_preferences
                )
                
                if success:
                    sent_count += 1
                    logger.info(f"Daily notification sent to {user.email}")
                else:
                    failed_count += 1
                    logger.error(f"Failed to send notification to {user.email}")
                
                # Small delay between emails
                import time
                time.sleep(1)
                
            except Exception as e:
                failed_count += 1
                logger.error(f"Error sending notification to {user.email}: {e}")
        
        logger.info(f"Daily notifications completed: {sent_count} sent, {failed_count} failed")
        
        # Save notification log
        log_entry = {
            'timestamp': datetime.utcnow().isoformat(),
            'total_deals': len(formatted_deals),
            'total_users': len(users),
            'notifications_sent': sent_count,
            'notifications_failed': failed_count,
            'deals': [deal['title'] for deal in formatted_deals[:10]]  # First 10 deals
        }
        
        with open(f'logs/daily_notifications_{datetime.utcnow().strftime("%Y%m%d")}.json', 'w') as f:
            json.dump(log_entry, f, indent=2)
        
        self.db.close()
    
    def send_welcome_notifications(self):
        """Send welcome emails to new users (registered in last hour)"""
        cutoff_time = datetime.utcnow() - timedelta(hours=1)
        
        new_users = self.db.query(User).filter(
            User.created_at >= cutoff_time,
            User.is_active == True
        ).all()
        
        for user in new_users:
            try:
                self.email_service.send_welcome_email(user.email)
                logger.info(f"Welcome email sent to {user.email}")
            except Exception as e:
                logger.error(f"Failed to send welcome email to {user.email}: {e}")
        
        self.db.close()

if __name__ == "__main__":
    notification_service = DailyNotificationService()
    
    if len(sys.argv) > 1 and sys.argv[1] == "welcome":
        notification_service.send_welcome_notifications()
    else:
        notification_service.send_daily_notifications()
