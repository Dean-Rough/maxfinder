import re
from typing import Optional
from email_validator import validate_email, EmailNotValidError

def validate_email_address(email: str) -> bool:
    """Validate email address format"""
    try:
        # This will raise EmailNotValidError if invalid
        validate_email(email)
        return True
    except EmailNotValidError:
        return False

def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    Validate password meets security requirements
    Returns (is_valid, error_message)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if len(password) > 128:
        return False, "Password must be less than 128 characters long"
    
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)
    
    missing = []
    if not has_upper:
        missing.append("uppercase letter")
    if not has_lower:
        missing.append("lowercase letter")
    if not has_digit:
        missing.append("digit")
    if not has_special:
        missing.append("special character")
    
    if missing:
        return False, f"Password must contain at least one: {', '.join(missing)}"
    
    # Check for common weak patterns
    if password.lower() in ['password', '12345678', 'qwerty123', 'password123']:
        return False, "Password is too common"
    
    return True, ""

def validate_preferred_sizes(sizes: str) -> tuple[bool, str]:
    """Validate preferred sizes format"""
    if not sizes:
        return False, "Preferred sizes cannot be empty"
    
    try:
        size_list = [s.strip() for s in sizes.split(',')]
        for size in size_list:
            # Check if it's a valid shoe size (US sizes typically 3-18, including half sizes)
            if not re.match(r'^(\d{1,2}(\.5)?|\d{1,2})$', size):
                return False, f"Invalid shoe size format: {size}"
            
            size_float = float(size)
            if size_float < 3 or size_float > 18:
                return False, f"Shoe size {size} is out of valid range (3-18)"
        
        return True, ""
    except Exception:
        return False, "Invalid sizes format. Use comma-separated numbers (e.g., '8,8.5,9')"

def validate_discount_percentage(discount: int) -> tuple[bool, str]:
    """Validate minimum discount percentage"""
    if not isinstance(discount, int):
        return False, "Discount must be an integer"
    
    if discount < 0 or discount > 100:
        return False, "Discount percentage must be between 0 and 100"
    
    return True, ""

def sanitize_string(input_str: str, max_length: int = 255) -> str:
    """Sanitize string input"""
    if not input_str:
        return ""
    
    # Remove null bytes and control characters
    sanitized = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', input_str)
    
    # Trim whitespace
    sanitized = sanitized.strip()
    
    # Limit length
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized

def validate_deal_id(deal_id: int) -> tuple[bool, str]:
    """Validate deal ID"""
    if not isinstance(deal_id, int):
        return False, "Deal ID must be an integer"
    
    if deal_id <= 0:
        return False, "Deal ID must be positive"
    
    return True, ""

class SecurityHeaders:
    """Security headers for API responses"""
    
    @staticmethod
    def get_security_headers() -> dict:
        return {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "X-XSS-Protection": "1; mode=block",
            "Referrer-Policy": "strict-origin-when-cross-origin",
            "Content-Security-Policy": "default-src 'self'",
        }

def validate_jwt_token_format(token: str) -> tuple[bool, str]:
    """Validate JWT token format (basic structure check)"""
    if not token:
        return False, "Token cannot be empty"
    
    # JWT tokens have 3 parts separated by dots
    parts = token.split('.')
    if len(parts) != 3:
        return False, "Invalid token format"
    
    # Each part should be base64 encoded (basic check)
    for part in parts:
        if not re.match(r'^[A-Za-z0-9_-]+$', part):
            return False, "Invalid token encoding"
    
    return True, ""