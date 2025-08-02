from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import logging
import subprocess
import bcrypt
import secrets
import os
from jose import JWTError, jwt
from passlib.context import CryptContext

logger = logging.getLogger(__name__)

class AuthService:
    """
    Service class for managing user authentication with database integration.
    """
    
    def __init__(self):
        self.container_name = "maxfinder-postgres-1"
        # Generate secure JWT secret if not provided in environment
        self.secret_key = os.getenv("JWT_SECRET_KEY") or self._generate_secure_secret()
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 30
        
        # Initialize password context with bcrypt (12 rounds minimum)
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)
        
        logger.info("AuthService initialized with database connection and secure configuration")
        if not os.getenv("JWT_SECRET_KEY"):
            logger.warning("JWT_SECRET_KEY not found in environment, using generated secret")
    
    def _execute_query(self, query: str) -> list:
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
    
    def _generate_secure_secret(self) -> str:
        """Generate a secure random secret key for JWT"""
        return secrets.token_urlsafe(32)
    
    def _hash_password(self, password: str) -> str:
        """Hash a password using bcrypt with 12 rounds minimum"""
        return self.pwd_context.hash(password)
    
    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash"""
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def _validate_password_strength(self, password: str) -> bool:
        """Validate password meets security requirements"""
        if len(password) < 8:
            return False
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password)
        return has_upper and has_lower and has_digit and has_special
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None):
        """Create a JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=15)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    async def register_user(self, email: str, password: str, preferred_sizes: str = "8,8.5,9", min_discount: int = 30) -> Dict[str, Any]:
        """Register a new user in the database"""
        logger.info(f"Registering user: {email}")
        
        # Validate password strength
        if not self._validate_password_strength(password):
            raise ValueError("Password must be at least 8 characters long and contain uppercase, lowercase, digit, and special character")
        
        # Check if user exists
        check_query = f"SELECT email FROM users WHERE email = '{email}';"
        existing_users = self._execute_query(check_query)
        
        if existing_users:
            raise ValueError("Email already registered")
        
        # Hash password
        hashed_password = self._hash_password(password)
        
        # Insert new user
        insert_query = f"""
        INSERT INTO users (email, hashed_password, preferred_sizes, min_discount, email_notifications, push_notifications, created_at)
        VALUES ('{email}', '{hashed_password}', '{preferred_sizes}', {min_discount}, true, false, CURRENT_TIMESTAMP)
        RETURNING id, email, created_at;
        """
        
        try:
            result = self._execute_query(insert_query)
            if result:
                parts = result[0].split('|')
                user_id, email, created_at = parts[0], parts[1], parts[2]
                
                # Create access token
                access_token_expires = timedelta(minutes=self.access_token_expire_minutes)
                access_token = self.create_access_token(
                    data={"sub": email, "user_id": int(user_id)}, 
                    expires_delta=access_token_expires
                )
                
                logger.info(f"User {email} registered successfully")
                return {
                    "access_token": access_token,
                    "token_type": "bearer",
                    "user": {
                        "id": int(user_id),
                        "email": email,
                        "created_at": created_at
                    }
                }
            
        except Exception as e:
            logger.error(f"Error registering user: {e}")
            raise ValueError("Failed to register user")
    
    async def login_user(self, email: str, password: str) -> Dict[str, Any]:
        """Login user and return access token"""
        logger.info(f"Login attempt for user: {email}")
        
        # Get user from database
        query = f"SELECT id, email, hashed_password, last_login FROM users WHERE email = '{email}' AND is_active = true;"
        
        try:
            result = self._execute_query(query)
            if not result:
                raise ValueError("Invalid email or password")
            
            parts = result[0].split('|')
            user_id, user_email, hashed_password, last_login = parts[0], parts[1], parts[2], parts[3] if len(parts) > 3 else None
            
            # Verify password
            if not self._verify_password(password, hashed_password):
                raise ValueError("Invalid email or password")
            
            # Update last login
            update_query = f"UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = {user_id};"
            self._execute_query(update_query)
            
            # Create access token
            access_token_expires = timedelta(minutes=self.access_token_expire_minutes)
            access_token = self.create_access_token(
                data={"sub": email, "user_id": int(user_id)}, 
                expires_delta=access_token_expires
            )
            
            logger.info(f"User {email} logged in successfully")
            return {
                "access_token": access_token,
                "token_type": "bearer",
                "user": {
                    "id": int(user_id),
                    "email": user_email,
                    "last_login": last_login
                }
            }
            
        except ValueError:
            raise
        except Exception as e:
            logger.error(f"Error during login: {e}")
            raise ValueError("Login failed")
    
    async def get_current_user(self, token: str) -> Optional[Dict[str, Any]]:
        """Get current user from JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            email: str = payload.get("sub")
            user_id: int = payload.get("user_id")
            
            if email is None or user_id is None:
                return None
                
            # Get user from database
            query = f"SELECT id, email, preferred_sizes, min_discount, email_notifications, push_notifications FROM users WHERE id = {user_id} AND is_active = true;"
            result = self._execute_query(query)
            
            if result:
                parts = result[0].split('|')
                return {
                    "id": int(parts[0]),
                    "email": parts[1],
                    "preferred_sizes": parts[2],
                    "min_discount": int(parts[3]) if parts[3] else 30,
                    "email_notifications": parts[4] == 't',
                    "push_notifications": parts[5] == 't'
                }
            
            return None
            
        except JWTError:
            return None
        except Exception as e:
            logger.error(f"Error getting current user: {e}")
            return None
    
    async def get_user_count(self) -> int:
        """Get total number of registered users"""
        try:
            query = "SELECT COUNT(*) FROM users WHERE is_active = true;"
            result = self._execute_query(query)
            return int(result[0]) if result else 0
        except Exception as e:
            logger.error(f"Error getting user count: {e}")
            return 0
    
    async def request_password_reset(self, email: str) -> Dict[str, Any]:
        """Generate a password reset token for user"""
        logger.info(f"Password reset requested for: {email}")
        
        # Check if user exists
        query = f"SELECT id, email FROM users WHERE email = '{email}' AND is_active = true;"
        result = self._execute_query(query)
        
        if not result:
            # Don't reveal if email exists or not for security
            return {"message": "If the email exists, you will receive reset instructions"}
        
        parts = result[0].split('|')
        user_id, user_email = parts[0], parts[1]
        
        # Generate reset token (expires in 1 hour)
        reset_token_expires = timedelta(hours=1)
        reset_token = self.create_access_token(
            data={"sub": email, "user_id": int(user_id), "purpose": "password_reset"}, 
            expires_delta=reset_token_expires
        )
        
        # Store reset token in database
        update_query = f"""
        UPDATE users 
        SET reset_token = '{reset_token}', reset_token_expires = CURRENT_TIMESTAMP + INTERVAL '1 hour'
        WHERE id = {user_id};
        """
        self._execute_query(update_query)
        
        logger.info(f"Password reset token generated for user: {email}")
        return {
            "message": "If the email exists, you will receive reset instructions",
            "reset_token": reset_token  # In production, this should be sent via email
        }
    
    async def reset_password(self, token: str, new_password: str) -> Dict[str, Any]:
        """Reset password using reset token"""
        logger.info("Password reset attempt")
        
        try:
            # Decode and validate reset token
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            email = payload.get("sub")
            user_id = payload.get("user_id")
            purpose = payload.get("purpose")
            
            if not email or not user_id or purpose != "password_reset":
                raise ValueError("Invalid reset token")
            
            # Validate new password strength
            if not self._validate_password_strength(new_password):
                raise ValueError("Password must be at least 8 characters long and contain uppercase, lowercase, digit, and special character")
            
            # Check if token is still valid in database
            query = f"""
            SELECT id, reset_token, reset_token_expires 
            FROM users 
            WHERE id = {user_id} AND email = '{email}' AND is_active = true
            AND reset_token_expires > CURRENT_TIMESTAMP;
            """
            result = self._execute_query(query)
            
            if not result:
                raise ValueError("Reset token expired or invalid")
            
            parts = result[0].split('|')
            stored_token = parts[1] if len(parts) > 1 else None
            
            if stored_token != token:
                raise ValueError("Invalid reset token")
            
            # Hash new password and update
            hashed_password = self._hash_password(new_password)
            update_query = f"""
            UPDATE users 
            SET hashed_password = '{hashed_password}', 
                reset_token = NULL, 
                reset_token_expires = NULL,
                last_password_change = CURRENT_TIMESTAMP
            WHERE id = {user_id};
            """
            self._execute_query(update_query)
            
            logger.info(f"Password reset successful for user: {email}")
            return {"message": "Password reset successful"}
            
        except JWTError:
            raise ValueError("Invalid or expired reset token")
        except Exception as e:
            logger.error(f"Error during password reset: {e}")
            raise ValueError("Password reset failed")
    
    async def update_user_profile(self, user_id: int, preferred_sizes: str = None, min_discount: int = None, 
                                email_notifications: bool = None, push_notifications: bool = None) -> Dict[str, Any]:
        """Update user profile preferences"""
        logger.info(f"Updating profile for user ID: {user_id}")
        
        # Build update query dynamically
        updates = []
        if preferred_sizes is not None:
            updates.append(f"preferred_sizes = '{preferred_sizes}'")
        if min_discount is not None:
            updates.append(f"min_discount = {min_discount}")
        if email_notifications is not None:
            updates.append(f"email_notifications = {email_notifications}")
        if push_notifications is not None:
            updates.append(f"push_notifications = {push_notifications}")
        
        if not updates:
            raise ValueError("No updates provided")
        
        updates.append("updated_at = CURRENT_TIMESTAMP")
        update_query = f"""
        UPDATE users 
        SET {', '.join(updates)}
        WHERE id = {user_id} AND is_active = true
        RETURNING id, email, preferred_sizes, min_discount, email_notifications, push_notifications;
        """
        
        try:
            result = self._execute_query(update_query)
            if result:
                parts = result[0].split('|')
                return {
                    "id": int(parts[0]),
                    "email": parts[1],
                    "preferred_sizes": parts[2],
                    "min_discount": int(parts[3]),
                    "email_notifications": parts[4] == 't',
                    "push_notifications": parts[5] == 't'
                }
            else:
                raise ValueError("User not found")
                
        except Exception as e:
            logger.error(f"Error updating user profile: {e}")
            raise ValueError("Failed to update profile")
    
    async def add_to_watchlist(self, user_id: int, deal_id: int) -> Dict[str, Any]:
        """Add a deal to user's watchlist"""
        logger.info(f"Adding deal {deal_id} to watchlist for user {user_id}")
        
        # Check if already in watchlist
        check_query = f"SELECT id FROM user_watchlist WHERE user_id = {user_id} AND deal_id = {deal_id};"
        existing = self._execute_query(check_query)
        
        if existing:
            raise ValueError("Deal already in watchlist")
        
        # Add to watchlist
        insert_query = f"""
        INSERT INTO user_watchlist (user_id, deal_id, created_at)
        VALUES ({user_id}, {deal_id}, CURRENT_TIMESTAMP)
        RETURNING id, deal_id, created_at;
        """
        
        try:
            result = self._execute_query(insert_query)
            if result:
                parts = result[0].split('|')
                return {
                    "id": int(parts[0]),
                    "deal_id": int(parts[1]),
                    "created_at": parts[2],
                    "message": "Deal added to watchlist"
                }
        except Exception as e:
            logger.error(f"Error adding to watchlist: {e}")
            raise ValueError("Failed to add deal to watchlist")
    
    async def remove_from_watchlist(self, user_id: int, deal_id: int) -> Dict[str, Any]:
        """Remove a deal from user's watchlist"""
        logger.info(f"Removing deal {deal_id} from watchlist for user {user_id}")
        
        delete_query = f"DELETE FROM user_watchlist WHERE user_id = {user_id} AND deal_id = {deal_id};"
        
        try:
            self._execute_query(delete_query)
            return {"message": "Deal removed from watchlist"}
        except Exception as e:
            logger.error(f"Error removing from watchlist: {e}")
            raise ValueError("Failed to remove deal from watchlist")
    
    async def get_user_watchlist(self, user_id: int) -> Dict[str, Any]:
        """Get user's watchlist with deal details"""
        logger.info(f"Getting watchlist for user {user_id}")
        
        query = f"""
        SELECT w.deal_id, w.created_at, d.title, d.price, d.original_price, d.discount_percentage, d.retailer
        FROM user_watchlist w
        JOIN deals d ON w.deal_id = d.id
        WHERE w.user_id = {user_id}
        ORDER BY w.created_at DESC;
        """
        
        try:
            result = self._execute_query(query)
            watchlist = []
            
            for row in result:
                parts = row.split('|')
                if len(parts) >= 7:
                    watchlist.append({
                        "deal_id": int(parts[0]),
                        "added_at": parts[1],
                        "title": parts[2],
                        "price": float(parts[3]) if parts[3] else None,
                        "original_price": float(parts[4]) if parts[4] else None,
                        "discount_percentage": int(parts[5]) if parts[5] else None,
                        "retailer": parts[6]
                    })
            
            return {
                "watchlist": watchlist,
                "count": len(watchlist)
            }
            
        except Exception as e:
            logger.error(f"Error getting watchlist: {e}")
            raise ValueError("Failed to get watchlist")