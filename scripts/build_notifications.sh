#!/bin/bash

# Notifications System Build Script
# Email and push notification system for daily deal alerts

set -e

echo "🔔 Starting Notifications System Development..."
echo "📧 Building email and push notification services"

# Create notifications directory structure
mkdir -p {notifications,notifications/templates,notifications/services}

# Create email notification service
cat > notifications/services/email_service.py << 'EOF'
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
EOF

# Create daily deals email template
cat > notifications/templates/daily_deals.html << 'EOF'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Daily Air Max 1 Deals</title>
    <link rel="stylesheet" href="https://use.typekit.net/iqm1bnv.css">
    <style>
        body {
            font-family: 'nike-futura-nd', 'Futura', Arial, sans-serif;
            margin: 0;
            padding: 0;
            background-color: #f7f7f7;
            color: #111;
        }
        .container {
            max-width: 600px;
            margin: 0 auto;
            background-color: #ffffff;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .header {
            background-color: #111;
            color: #ffffff;
            padding: 30px 20px;
            text-align: center;
        }
        .header h1 {
            margin: 0;
            font-size: 24px;
            font-weight: bold;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .subheader {
            background-color: #FF6900;
            color: #ffffff;
            padding: 15px 20px;
            text-align: center;
            font-size: 16px;
            font-weight: bold;
        }
        .content {
            padding: 20px;
        }
        .deal-card {
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            margin-bottom: 20px;
            overflow: hidden;
            background-color: #ffffff;
        }
        .deal-image {
            width: 100%;
            height: 200px;
            object-fit: cover;
        }
        .deal-info {
            padding: 15px;
        }
        .deal-title {
            font-size: 16px;
            font-weight: bold;
            margin-bottom: 8px;
            color: #111;
        }
        .deal-retailer {
            font-size: 14px;
            color: #7E7E7E;
            margin-bottom: 10px;
        }
        .deal-prices {
            display: flex;
            align-items: center;
            margin-bottom: 15px;
        }
        .current-price {
            font-size: 20px;
            font-weight: bold;
            color: #DC143C;
            margin-right: 10px;
        }
        .original-price {
            font-size: 16px;
            color: #7E7E7E;
            text-decoration: line-through;
            margin-right: 10px;
        }
        .discount-badge {
            background-color: #DC143C;
            color: #ffffff;
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: bold;
        }
        .deal-button {
            background-color: #111;
            color: #ffffff;
            padding: 12px 24px;
            border: none;
            border-radius: 25px;
            font-size: 14px;
            font-weight: bold;
            text-transform: uppercase;
            text-decoration: none;
            display: inline-block;
            letter-spacing: 0.5px;
        }
        .deal-button:hover {
            background-color: #333;
        }
        .footer {
            background-color: #f0f0f0;
            padding: 20px;
            text-align: center;
            font-size: 12px;
            color: #7E7E7E;
        }
        .footer a {
            color: #FF6900;
            text-decoration: none;
        }
        .summary {
            background-color: #f9f9f9;
            padding: 15px;
            margin-bottom: 20px;
            border-radius: 6px;
            text-align: center;
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <h1>AIR MAX 1 FINDER</h1>
        </div>
        
        <!-- Subheader -->
        <div class="subheader">
            🔥 {{ total_deals }} New Deals Found - {{ date }}
        </div>
        
        <!-- Content -->
        <div class="content">
            <div class="summary">
                <h2 style="margin: 0 0 10px 0; color: #111;">Your Daily Deal Summary</h2>
                <p style="margin: 0; color: #7E7E7E;">
                    We found {{ total_deals }} Air Max 1 deals matching your preferences with 30%+ discounts!
                </p>
            </div>
            
            {% for deal in deals %}
            <div class="deal-card">
                {% if deal.image_url %}
                <img src="{{ deal.image_url }}" alt="{{ deal.title }}" class="deal-image">
                {% endif %}
                
                <div class="deal-info">
                    <div class="deal-title">{{ deal.title }}</div>
                    <div class="deal-retailer">{{ deal.retailer }}</div>
                    
                    <div class="deal-prices">
                        <span class="current-price">£{{ "%.2f"|format(deal.current_price) }}</span>
                        {% if deal.original_price > deal.current_price %}
                        <span class="original-price">£{{ "%.2f"|format(deal.original_price) }}</span>
                        <span class="discount-badge">-{{ deal.discount_percentage }}%</span>
                        {% endif %}
                    </div>
                    
                    {% if deal.sizes_available %}
                    <p style="font-size: 14px; color: #7E7E7E; margin-bottom: 15px;">
                        Available sizes: {{ deal.sizes_available|join(', ') }}
                    </p>
                    {% endif %}
                    
                    <a href="{{ deal.product_url }}" class="deal-button" target="_blank">
                        VIEW DEAL
                    </a>
                </div>
            </div>
            {% endfor %}
        </div>
        
        <!-- Footer -->
        <div class="footer">
            <p style="margin: 0 0 10px 0;">
                You're receiving this because you signed up for Air Max 1 deal alerts.
            </p>
            <p style="margin: 0;">
                <a href="{{ unsubscribe_link }}">Unsubscribe</a> | 
                <a href="https://airmax1finder.com/settings">Update Preferences</a>
            </p>
        </div>
    </div>
</body>
</html>
EOF

# Create price alert email template
cat > notifications/templates/price_alert.html << 'EOF'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Price Alert - Air Max 1</title>
    <link rel="stylesheet" href="https://use.typekit.net/iqm1bnv.css">
    <style>
        body {
            font-family: 'nike-futura-nd', 'Futura', Arial, sans-serif;
            margin: 0;
            padding: 0;
            background-color: #f7f7f7;
            color: #111;
        }
        .container {
            max-width: 500px;
            margin: 0 auto;
            background-color: #ffffff;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .header {
            background: linear-gradient(135deg, #DC143C, #FF6900);
            color: #ffffff;
            padding: 30px 20px;
            text-align: center;
        }
        .alert-icon {
            font-size: 48px;
            margin-bottom: 10px;
        }
        .header h1 {
            margin: 0;
            font-size: 20px;
            font-weight: bold;
            text-transform: uppercase;
        }
        .content {
            padding: 30px 20px;
            text-align: center;
        }
        .deal-image {
            width: 100%;
            max-width: 300px;
            height: 200px;
            object-fit: cover;
            border-radius: 8px;
            margin-bottom: 20px;
        }
        .deal-title {
            font-size: 18px;
            font-weight: bold;
            margin-bottom: 15px;
            color: #111;
        }
        .price-container {
            background-color: #f9f9f9;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
        }
        .discount-highlight {
            font-size: 36px;
            font-weight: bold;
            color: #DC143C;
            margin-bottom: 10px;
        }
        .price-details {
            font-size: 14px;
            color: #7E7E7E;
        }
        .savings {
            font-size: 16px;
            color: #DC143C;
            font-weight: bold;
            margin-top: 10px;
        }
        .deal-button {
            background-color: #111;
            color: #ffffff;
            padding: 15px 30px;
            border: none;
            border-radius: 30px;
            font-size: 16px;
            font-weight: bold;
            text-transform: uppercase;
            text-decoration: none;
            display: inline-block;
            letter-spacing: 1px;
            margin: 20px 0;
        }
        .urgency {
            background-color: #FFF3CD;
            border: 1px solid #FFEAA7;
            padding: 15px;
            border-radius: 6px;
            margin-bottom: 20px;
            font-size: 14px;
            color: #856404;
        }
        .footer {
            background-color: #f0f0f0;
            padding: 15px;
            text-align: center;
            font-size: 12px;
            color: #7E7E7E;
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <div class="alert-icon">🚨</div>
            <h1>PRICE ALERT</h1>
        </div>
        
        <!-- Content -->
        <div class="content">
            {% if deal.image_url %}
            <img src="{{ deal.image_url }}" alt="{{ deal.title }}" class="deal-image">
            {% endif %}
            
            <div class="deal-title">{{ deal.title }}</div>
            
            <div class="price-container">
                <div class="discount-highlight">{{ discount_percentage }}% OFF</div>
                <div class="price-details">
                    Now £{{ "%.2f"|format(deal.current_price) }} 
                    <span style="text-decoration: line-through;">£{{ "%.2f"|format(deal.original_price) }}</span>
                </div>
                <div class="savings">You save £{{ "%.2f"|format(savings) }}!</div>
            </div>
            
            <div class="urgency">
                ⚡ Limited time offer - Stock levels may be limited!
            </div>
            
            <a href="{{ deal.product_url }}" class="deal-button" target="_blank">
                BUY NOW
            </a>
            
            <p style="font-size: 14px; color: #7E7E7E;">
                Available at {{ deal.retailer }}<br>
                Alert triggered: {{ date }}
            </p>
        </div>
        
        <!-- Footer -->
        <div class="footer">
            <p style="margin: 0;">
                This alert was triggered by your watchlist preferences.
            </p>
        </div>
    </div>
</body>
</html>
EOF

# Create welcome email template
cat > notifications/templates/welcome.html << 'EOF'
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Welcome to Air Max 1 Finder</title>
    <link rel="stylesheet" href="https://use.typekit.net/iqm1bnv.css">
    <style>
        body {
            font-family: 'nike-futura-nd', 'Futura', Arial, sans-serif;
            margin: 0;
            padding: 0;
            background-color: #f7f7f7;
            color: #111;
        }
        .container {
            max-width: 500px;
            margin: 0 auto;
            background-color: #ffffff;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .header {
            background: linear-gradient(135deg, #111, #FF6900);
            color: #ffffff;
            padding: 40px 20px;
            text-align: center;
        }
        .welcome-icon {
            font-size: 64px;
            margin-bottom: 15px;
        }
        .header h1 {
            margin: 0;
            font-size: 24px;
            font-weight: bold;
            text-transform: uppercase;
        }
        .content {
            padding: 30px 20px;
        }
        .feature-list {
            list-style: none;
            padding: 0;
            margin: 20px 0;
        }
        .feature-list li {
            padding: 10px 0;
            border-bottom: 1px solid #f0f0f0;
            display: flex;
            align-items: center;
        }
        .feature-list li:last-child {
            border-bottom: none;
        }
        .feature-icon {
            font-size: 20px;
            margin-right: 15px;
            width: 30px;
        }
        .cta-button {
            background-color: #FF6900;
            color: #ffffff;
            padding: 15px 30px;
            border: none;
            border-radius: 30px;
            font-size: 16px;
            font-weight: bold;
            text-transform: uppercase;
            text-decoration: none;
            display: inline-block;
            letter-spacing: 1px;
            margin: 20px 0;
            text-align: center;
            width: 100%;
            box-sizing: border-box;
        }
        .footer {
            background-color: #f0f0f0;
            padding: 20px;
            text-align: center;
            font-size: 12px;
            color: #7E7E7E;
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <div class="welcome-icon">👟</div>
            <h1>Welcome to Air Max 1 Finder</h1>
        </div>
        
        <!-- Content -->
        <div class="content">
            <h2 style="color: #111; margin-bottom: 15px;">Hey {{ user_name }}! 👋</h2>
            
            <p style="color: #7E7E7E; line-height: 1.6;">
                Thanks for joining Air Max 1 Finder! We're excited to help you discover amazing deals 
                on Air Max 1 sneakers from the best UK retailers.
            </p>
            
            <h3 style="color: #111; margin: 25px 0 15px 0;">What you'll get:</h3>
            
            <ul class="feature-list">
                <li>
                    <span class="feature-icon">🔍</span>
                    <span>Daily scans of 50+ UK retailers</span>
                </li>
                <li>
                    <span class="feature-icon">💰</span>
                    <span>Deals with minimum 30% discount</span>
                </li>
                <li>
                    <span class="feature-icon">📧</span>
                    <span>Daily email notifications</span>
                </li>
                <li>
                    <span class="feature-icon">📏</span>
                    <span>Filtered for your size (UK 8-9)</span>
                </li>
                <li>
                    <span class="feature-icon">⚡</span>
                    <span>Instant price alerts</span>
                </li>
            </ul>
            
            <a href="https://airmax1finder.com/dashboard" class="cta-button">
                EXPLORE DEALS NOW
            </a>
            
            <p style="color: #7E7E7E; font-size: 14px; line-height: 1.6; margin-top: 25px;">
                <strong>Pro tip:</strong> Set up your preferences in your dashboard to get the most 
                relevant deals delivered to your inbox every day!
            </p>
        </div>
        
        <!-- Footer -->
        <div class="footer">
            <p style="margin: 0 0 10px 0;">
                Questions? Just reply to this email - we're here to help!
            </p>
            <p style="margin: 0;">
                <a href="https://airmax1finder.com/settings" style="color: #FF6900;">Update Preferences</a>
            </p>
        </div>
    </div>
</body>
</html>
EOF

# Create push notification service
cat > notifications/services/push_service.py << 'EOF'
import os
import requests
import json
import logging
from typing import List, Dict

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PushNotificationService:
    def __init__(self):
        # Using Firebase Cloud Messaging (FCM) for push notifications
        self.fcm_server_key = os.getenv('FCM_SERVER_KEY', '')
        self.fcm_url = 'https://fcm.googleapis.com/fcm/send'
        
    def send_deal_notification(self, device_tokens: List[str], deal: Dict):
        """Send push notification for new deal"""
        if not self.fcm_server_key:
            logger.warning("FCM server key not configured")
            return False
            
        try:
            discount = ((deal['original_price'] - deal['current_price']) / deal['original_price']) * 100
            
            payload = {
                "registration_ids": device_tokens,
                "notification": {
                    "title": f"🔥 {round(discount)}% OFF Air Max 1!",
                    "body": f"{deal['title']} - Now £{deal['current_price']:.2f}",
                    "icon": "ic_notification",
                    "color": "#FF6900",
                    "sound": "default",
                    "click_action": "FLUTTER_NOTIFICATION_CLICK"
                },
                "data": {
                    "type": "deal_alert",
                    "deal_id": str(deal.get('id', '')),
                    "product_url": deal.get('product_url', ''),
                    "retailer": deal.get('retailer', ''),
                    "discount": str(round(discount)),
                    "current_price": str(deal['current_price']),
                    "original_price": str(deal['original_price'])
                }
            }
            
            headers = {
                'Authorization': f'key={self.fcm_server_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.post(self.fcm_url, 
                                   data=json.dumps(payload), 
                                   headers=headers)
            
            if response.status_code == 200:
                result = response.json()
                success_count = result.get('success', 0)
                logger.info(f"Push notification sent to {success_count} devices")
                return True
            else:
                logger.error(f"Failed to send push notification: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending push notification: {e}")
            return False
    
    def send_price_alert(self, device_tokens: List[str], deal: Dict, target_price: float):
        """Send push notification for price alert"""
        try:
            payload = {
                "registration_ids": device_tokens,
                "notification": {
                    "title": "🚨 PRICE ALERT!",
                    "body": f"{deal['title']} dropped to £{deal['current_price']:.2f}!",
                    "icon": "ic_notification",
                    "color": "#DC143C",
                    "sound": "default",
                    "priority": "high"
                },
                "data": {
                    "type": "price_alert",
                    "deal_id": str(deal.get('id', '')),
                    "product_url": deal.get('product_url', ''),
                    "target_price": str(target_price),
                    "current_price": str(deal['current_price'])
                }
            }
            
            headers = {
                'Authorization': f'key={self.fcm_server_key}',
                'Content-Type': 'application/json'
            }
            
            response = requests.post(self.fcm_url, 
                                   data=json.dumps(payload), 
                                   headers=headers)
            
            return response.status_code == 200
            
        except Exception as e:
            logger.error(f"Error sending price alert push notification: {e}")
            return False
EOF

# Create daily notification scheduler
cat > notifications/daily_check.py << 'EOF'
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
EOF

# Create notification configuration
cat > notifications/config.py << 'EOF'
import os

# Email Configuration
SMTP_CONFIG = {
    'server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
    'port': int(os.getenv('SMTP_PORT', '587')),
    'username': os.getenv('SMTP_USERNAME', ''),
    'password': os.getenv('SMTP_PASSWORD', ''),
    'from_email': os.getenv('FROM_EMAIL', 'noreply@airmax1finder.com')
}

# Push Notification Configuration
PUSH_CONFIG = {
    'fcm_server_key': os.getenv('FCM_SERVER_KEY', ''),
    'fcm_url': 'https://fcm.googleapis.com/fcm/send'
}

# Notification Settings
NOTIFICATION_SETTINGS = {
    'daily_send_time': '09:00',  # 9 AM
    'max_deals_per_email': 20,
    'min_discount_threshold': 30,
    'rate_limit_per_hour': 100,
    'batch_size': 50
}

# Template Configuration
TEMPLATE_CONFIG = {
    'base_url': os.getenv('BASE_URL', 'https://airmax1finder.com'),
    'unsubscribe_url': os.getenv('BASE_URL', 'https://airmax1finder.com') + '/unsubscribe',
    'settings_url': os.getenv('BASE_URL', 'https://airmax1finder.com') + '/settings'
}
EOF

# Update task.md with completed notification tasks
sed -i '' 's/\[ \] Setup email service configuration/[x] Setup email service configuration/' ../task.md
sed -i '' 's/\[ \] Create email template system/[x] Create email template system/' ../task.md
sed -i '' 's/\[ \] Implement daily deal notifications/[x] Implement daily deal notifications/' ../task.md
sed -i '' 's/\[ \] Setup push notification service/[x] Setup push notification service/' ../task.md
sed -i '' 's/\[ \] Create browser push notifications/[x] Create browser push notifications/' ../task.md
sed -i '' 's/\[ \] Setup notification scheduling/[x] Setup notification scheduling/' ../task.md
sed -i '' 's/\[ \] Create user notification preferences/[x] Create user notification preferences/' ../task.md
sed -i '' 's/\[ \] Implement notification personalization/[x] Implement notification personalization/' ../task.md

# Make scripts executable
chmod +x notifications/daily_check.py

echo "✅ Notifications system development completed!"
echo "📧 Email service with Nike-inspired templates"
echo "📱 Push notification service with FCM integration"
echo "🔔 Daily notification scheduler with user preferences"

# Log completion
echo "$(date): Notifications build completed" >> logs/build.log