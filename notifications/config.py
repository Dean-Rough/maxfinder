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
