import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from jinja2 import Template
import logging
from typing import List, Dict
import requests
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailService:
    def __init__(self):
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.smtp_username = os.getenv('SMTP_USERNAME', '')
        self.smtp_password = os.getenv('SMTP_PASSWORD', '')
        self.from_email = os.getenv('FROM_EMAIL', 'noreply@airmax1finder.com')
        
    def create_connection(self):
        """Create SMTP connection"""
        try:
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.smtp_username, self.smtp_password)
            return server
        except Exception as e:
            logger.error(f"Failed to create SMTP connection: {e}")
            return None
    
    def send_daily_deals_email(self, to_email: str, deals: List[Dict], user_preferences: Dict = None):
        """Send daily deals notification email"""
        try:
            # Load email template
            with open('notifications/templates/daily_deals.html', 'r') as f:
                template_content = f.read()
            
            template = Template(template_content)
            
            # Filter deals based on user preferences
            if user_preferences:
                min_discount = user_preferences.get('min_discount', 30)
                preferred_sizes = user_preferences.get('preferred_sizes', ['8', '8.5', '9'])
                
                filtered_deals = []
                for deal in deals:
                    discount = ((deal['original_price'] - deal['current_price']) / deal['original_price']) * 100
                    if discount >= min_discount:
                        # Check if any preferred size is available
                        if any(size in deal.get('sizes_available', []) for size in preferred_sizes):
                            deal['discount_percentage'] = round(discount, 1)
                            deal['savings'] = deal['original_price'] - deal['current_price']
                            filtered_deals.append(deal)
                
                deals = filtered_deals
            
            if not deals:
                logger.info(f"No deals matching preferences for {to_email}")
                return True
            
            # Render email content
            html_content = template.render(
                deals=deals,
                total_deals=len(deals),
                date=datetime.now().strftime("%A, %B %d, %Y"),
                user_email=to_email,
                unsubscribe_link=f"https://airmax1finder.com/unsubscribe?email={to_email}"
            )
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🔥 {len(deals)} New Air Max 1 Deals Found!"
            msg['From'] = self.from_email
            msg['To'] = to_email
            
            # Add HTML content
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Send email
            server = self.create_connection()
            if server:
                server.send_message(msg)
                server.quit()
                logger.info(f"Daily deals email sent to {to_email} ({len(deals)} deals)")
                return True
            else:
                logger.error(f"Failed to send email to {to_email}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending daily deals email: {e}")
            return False
    
    def send_price_alert_email(self, to_email: str, deal: Dict):
        """Send immediate price alert for watchlist item"""
        try:
            # Load price alert template
            with open('notifications/templates/price_alert.html', 'r') as f:
                template_content = f.read()
            
            template = Template(template_content)
            
            # Calculate savings
            discount_percentage = ((deal['original_price'] - deal['current_price']) / deal['original_price']) * 100
            savings = deal['original_price'] - deal['current_price']
            
            # Render email content
            html_content = template.render(
                deal=deal,
                discount_percentage=round(discount_percentage, 1),
                savings=round(savings, 2),
                date=datetime.now().strftime("%A, %B %d, %Y at %I:%M %p"),
                user_email=to_email
            )
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🚨 PRICE ALERT: {deal['title']} - {round(discount_percentage, 1)}% OFF!"
            msg['From'] = self.from_email
            msg['To'] = to_email
            
            # Add HTML content
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Send email
            server = self.create_connection()
            if server:
                server.send_message(msg)
                server.quit()
                logger.info(f"Price alert sent to {to_email} for {deal['title']}")
                return True
            else:
                return False
                
        except Exception as e:
            logger.error(f"Error sending price alert email: {e}")
            return False
    
    def send_welcome_email(self, to_email: str, user_name: str = None):
        """Send welcome email to new users"""
        try:
            with open('notifications/templates/welcome.html', 'r') as f:
                template_content = f.read()
            
            template = Template(template_content)
            
            html_content = template.render(
                user_name=user_name or to_email.split('@')[0],
                user_email=to_email
            )
            
            msg = MIMEMultipart('alternative')
            msg['Subject'] = "👟 Welcome to Air Max 1 Finder!"
            msg['From'] = self.from_email
            msg['To'] = to_email
            
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            server = self.create_connection()
            if server:
                server.send_message(msg)
                server.quit()
                logger.info(f"Welcome email sent to {to_email}")
                return True
            else:
                return False
                
        except Exception as e:
            logger.error(f"Error sending welcome email: {e}")
            return False
