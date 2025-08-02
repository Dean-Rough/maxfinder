"""
Security Configuration for MaxFinder Authentication System
Contains all security-related settings and constants
"""

import os
from typing import Dict, List

class SecurityConfig:
    """Security configuration constants and settings"""
    
    # JWT Configuration
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "")  # Should be set in production
    JWT_ALGORITHM = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES = 30
    JWT_RESET_TOKEN_EXPIRE_HOURS = 1
    
    # Password Configuration
    PASSWORD_MIN_LENGTH = 8
    PASSWORD_MAX_LENGTH = 128
    BCRYPT_ROUNDS = 12  # Minimum 12 rounds for security
    
    # Rate Limiting Configuration
    RATE_LIMITS = {
        "register": {"max_requests": 3, "window_minutes": 15},
        "login": {"max_requests": 5, "window_minutes": 15},
        "password_reset_request": {"max_requests": 3, "window_minutes": 60},
        "password_reset": {"max_requests": 3, "window_minutes": 60},
    }
    
    # IP Blocking Configuration
    IP_BLOCK_DURATION_HOURS = 1  # Block IP for 1 hour after rate limit exceeded
    
    # Input Validation
    MAX_EMAIL_LENGTH = 255
    MAX_PREFERRED_SIZES_LENGTH = 100
    MAX_STRING_INPUT_LENGTH = 255
    
    # Security Headers
    SECURITY_HEADERS = {
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "X-XSS-Protection": "1; mode=block",
        "Referrer-Policy": "strict-origin-when-cross-origin",
        "Content-Security-Policy": "default-src 'self'",
        "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    }
    
    # Database Security
    DB_CONNECTION_TIMEOUT = 30
    DB_QUERY_TIMEOUT = 60
    
    # Audit Settings
    LOG_FAILED_ATTEMPTS = True
    LOG_SUCCESSFUL_LOGINS = True
    LOG_PASSWORD_RESETS = True
    
    @classmethod
    def get_password_requirements(cls) -> Dict[str, str]:
        """Get password requirements for client display"""
        return {
            "min_length": cls.PASSWORD_MIN_LENGTH,
            "max_length": cls.PASSWORD_MAX_LENGTH,
            "requirements": [
                "At least one uppercase letter",
                "At least one lowercase letter", 
                "At least one digit",
                "At least one special character (!@#$%^&*()_+-=[]{}|;:,.<>?)",
                f"Between {cls.PASSWORD_MIN_LENGTH} and {cls.PASSWORD_MAX_LENGTH} characters"
            ]
        }
    
    @classmethod
    def get_rate_limit_info(cls) -> Dict[str, Dict[str, int]]:
        """Get rate limiting information"""
        return cls.RATE_LIMITS
    
    @classmethod
    def validate_environment(cls) -> List[str]:
        """Validate security environment configuration"""
        warnings = []
        
        if not cls.JWT_SECRET_KEY:
            warnings.append("JWT_SECRET_KEY not set - using generated secret")
        elif len(cls.JWT_SECRET_KEY) < 32:
            warnings.append("JWT_SECRET_KEY should be at least 32 characters long")
        
        if cls.BCRYPT_ROUNDS < 12:
            warnings.append(f"BCRYPT rounds ({cls.BCRYPT_ROUNDS}) should be at least 12")
        
        return warnings

class SecurityMetrics:
    """Security metrics and monitoring"""
    
    def __init__(self):
        self.failed_login_attempts = 0
        self.successful_logins = 0
        self.password_resets = 0
        self.rate_limited_requests = 0
        self.blocked_ips = set()
    
    def record_failed_login(self, ip: str = None):
        """Record failed login attempt"""
        self.failed_login_attempts += 1
        # Could send to monitoring system
    
    def record_successful_login(self, user_id: int = None):
        """Record successful login"""
        self.successful_logins += 1
        # Could send to monitoring system
    
    def record_password_reset(self, user_id: int = None):
        """Record password reset"""
        self.password_resets += 1
        # Could send to monitoring system
    
    def record_rate_limit(self, ip: str, endpoint: str):
        """Record rate limiting event"""
        self.rate_limited_requests += 1
        self.blocked_ips.add(ip)
        # Could send alert to monitoring system
    
    def get_metrics(self) -> Dict[str, int]:
        """Get current security metrics"""
        return {
            "failed_login_attempts": self.failed_login_attempts,
            "successful_logins": self.successful_logins,
            "password_resets": self.password_resets,
            "rate_limited_requests": self.rate_limited_requests,
            "blocked_ips_count": len(self.blocked_ips)
        }

# Global security metrics instance
security_metrics = SecurityMetrics()

# Security best practices documentation
SECURITY_BEST_PRACTICES = """
MaxFinder Authentication Security Implementation

1. Password Security:
   - Minimum 8 characters with complexity requirements
   - bcrypt hashing with 12+ rounds
   - Password strength validation
   - Protection against common passwords

2. JWT Token Security:
   - Secure random secret key generation
   - Short expiration times (30 minutes for access tokens)
   - Proper token validation and error handling
   - Separate tokens for password reset (1 hour expiration)

3. Rate Limiting:
   - Registration: 3 attempts per 15 minutes
   - Login: 5 attempts per 15 minutes  
   - Password reset: 3 attempts per hour
   - IP blocking after rate limit exceeded

4. Input Security:
   - Comprehensive input validation
   - SQL injection protection via parameterized queries
   - XSS protection headers
   - Input sanitization and length limits

5. API Security:
   - HTTPS-ready configuration
   - Security headers (HSTS, CSP, etc.)
   - Proper error handling without information leakage
   - Authentication required for protected endpoints

6. Database Security:
   - Connection timeouts
   - Parameterized queries
   - User isolation with dedicated database user
   - Audit logging of authentication events

7. Monitoring & Alerting:
   - Failed login attempt tracking
   - Rate limiting alerts
   - Password reset monitoring
   - Security metrics collection

8. Data Protection:
   - No plain text password storage
   - Secure token handling
   - User data access controls
   - GDPR-ready user management
"""