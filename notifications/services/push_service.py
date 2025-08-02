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
