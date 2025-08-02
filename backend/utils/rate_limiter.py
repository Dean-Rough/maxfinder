from typing import Dict, Tuple
from datetime import datetime, timedelta
import logging
from functools import wraps
from fastapi import HTTPException, Request
import asyncio

logger = logging.getLogger(__name__)

class RateLimiter:
    """Simple in-memory rate limiter for authentication endpoints"""
    
    def __init__(self):
        self.requests: Dict[str, list] = {}
        self.blocked_ips: Dict[str, datetime] = {}
        self.cleanup_task = None
        
    def get_client_ip(self, request: Request) -> str:
        """Extract client IP from request"""
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        return request.client.host if request.client else "unknown"
    
    def is_rate_limited(self, client_ip: str, endpoint: str, max_requests: int = 5, window_minutes: int = 15) -> Tuple[bool, int]:
        """Check if client is rate limited"""
        now = datetime.utcnow()
        key = f"{client_ip}:{endpoint}"
        
        # Check if IP is temporarily blocked
        if client_ip in self.blocked_ips:
            if now < self.blocked_ips[client_ip]:
                remaining_time = int((self.blocked_ips[client_ip] - now).total_seconds())
                return True, remaining_time
            else:
                # Unblock IP
                del self.blocked_ips[client_ip]
        
        # Initialize request history for this key
        if key not in self.requests:
            self.requests[key] = []
        
        # Remove old requests outside the window
        window_start = now - timedelta(minutes=window_minutes)
        self.requests[key] = [req_time for req_time in self.requests[key] if req_time > window_start]
        
        # Check rate limit
        if len(self.requests[key]) >= max_requests:
            # Block IP for 1 hour after exceeding rate limit
            self.blocked_ips[client_ip] = now + timedelta(hours=1)
            logger.warning(f"Rate limit exceeded for {client_ip} on {endpoint}. IP blocked for 1 hour.")
            return True, 3600  # 1 hour in seconds
        
        # Record this request
        self.requests[key].append(now)
        return False, 0
    
    def cleanup_old_entries(self):
        """Cleanup old entries to prevent memory leaks"""
        now = datetime.utcnow()
        
        # Cleanup request history older than 1 hour
        cutoff = now - timedelta(hours=1)
        keys_to_remove = []
        
        for key, timestamps in self.requests.items():
            self.requests[key] = [t for t in timestamps if t > cutoff]
            if not self.requests[key]:
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            del self.requests[key]
        
        # Cleanup expired IP blocks
        expired_blocks = [ip for ip, block_until in self.blocked_ips.items() if now >= block_until]
        for ip in expired_blocks:
            del self.blocked_ips[ip]
        
        logger.info(f"Rate limiter cleanup: removed {len(keys_to_remove)} request keys and {len(expired_blocks)} IP blocks")

# Global rate limiter instance
rate_limiter = RateLimiter()

def rate_limit(endpoint: str, max_requests: int = 5, window_minutes: int = 15):
    """Decorator for rate limiting endpoints"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Find the request object in the arguments
            request = None
            for arg in args:
                if isinstance(arg, Request):
                    request = arg
                    break
            
            # Check if request is in kwargs
            if not request and 'request' in kwargs:
                request = kwargs['request']
            
            if request:
                client_ip = rate_limiter.get_client_ip(request)
                is_limited, remaining_time = rate_limiter.is_rate_limited(
                    client_ip, endpoint, max_requests, window_minutes
                )
                
                if is_limited:
                    raise HTTPException(
                        status_code=429,
                        detail=f"Rate limit exceeded. Try again in {remaining_time} seconds.",
                        headers={"Retry-After": str(remaining_time)}
                    )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator

# Periodic cleanup task
async def start_cleanup_task():
    """Start periodic cleanup of rate limiter"""
    while True:
        await asyncio.sleep(3600)  # Run every hour
        rate_limiter.cleanup_old_entries()