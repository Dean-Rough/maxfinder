from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import logging
import secrets
import os
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from sqlalchemy import and_

from backend.models.deals import User, Watchlist, Product, Deal

logger = logging.getLogger(__name__)

class AuthService:
    """
    Service class for managing user authentication using SQLAlchemy ORM.
    """

    def __init__(self, db: Session):
        self.db = db
        # Generate secure JWT secret if not provided in environment
        self.secret_key = os.getenv("JWT_SECRET_KEY") or self._generate_secure_secret()
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 30

        # Initialize password context with bcrypt (12 rounds minimum)
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=12)

        logger.info("AuthService initialized with database session and secure configuration")
        if not os.getenv("JWT_SECRET_KEY"):
            logger.warning("JWT_SECRET_KEY not found in environment, using generated secret")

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

    async def register_user(
        self,
        email: str,
        password: str,
        preferred_sizes: str = "8,8.5,9",
        min_discount: int = 30
    ) -> Dict[str, Any]:
        """Register a new user in the database using ORM"""
        logger.info(f"Registering user: {email}")

        # Validate password strength
        if not self._validate_password_strength(password):
            raise ValueError(
                "Password must be at least 8 characters long and contain "
                "uppercase, lowercase, digit, and special character"
            )

        # Check if user exists
        existing_user = self.db.query(User).filter(User.email == email).first()
        if existing_user:
            raise ValueError("Email already registered")

        # Hash password
        hashed_password = self._hash_password(password)

        # Create new user
        new_user = User(
            email=email,
            hashed_password=hashed_password,
            preferred_sizes=preferred_sizes,
            min_discount=min_discount,
            email_notifications=True,
            push_notifications=False,
            is_active=True,
            created_at=datetime.utcnow()
        )

        try:
            self.db.add(new_user)
            self.db.commit()
            self.db.refresh(new_user)

            # Create access token
            access_token_expires = timedelta(minutes=self.access_token_expire_minutes)
            access_token = self.create_access_token(
                data={"sub": email, "user_id": new_user.id},
                expires_delta=access_token_expires
            )

            logger.info(f"User {email} registered successfully")
            return {
                "access_token": access_token,
                "token_type": "bearer",
                "user": {
                    "id": new_user.id,
                    "email": new_user.email,
                    "created_at": new_user.created_at.isoformat() if new_user.created_at else None
                }
            }

        except Exception as e:
            self.db.rollback()
            logger.error(f"Error registering user: {e}", exc_info=True)
            raise ValueError("Failed to register user")

    async def login_user(self, email: str, password: str) -> Dict[str, Any]:
        """Login user and return access token using ORM"""
        logger.info(f"Login attempt for user: {email}")

        try:
            # Get user from database
            user = self.db.query(User).filter(
                and_(User.email == email, User.is_active == True)
            ).first()

            if not user:
                raise ValueError("Invalid email or password")

            # Verify password
            if not self._verify_password(password, user.hashed_password):
                raise ValueError("Invalid email or password")

            # Update last login
            user.last_login = datetime.utcnow()
            self.db.commit()

            # Create access token
            access_token_expires = timedelta(minutes=self.access_token_expire_minutes)
            access_token = self.create_access_token(
                data={"sub": email, "user_id": user.id},
                expires_delta=access_token_expires
            )

            logger.info(f"User {email} logged in successfully")
            return {
                "access_token": access_token,
                "token_type": "bearer",
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "last_login": user.last_login.isoformat() if user.last_login else None
                }
            }

        except ValueError:
            raise
        except Exception as e:
            logger.error(f"Error during login: {e}", exc_info=True)
            raise ValueError("Login failed")

    async def get_current_user(self, token: str) -> Optional[Dict[str, Any]]:
        """Get current user from JWT token using ORM"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            email: str = payload.get("sub")
            user_id: int = payload.get("user_id")

            if email is None or user_id is None:
                return None

            # Get user from database
            user = self.db.query(User).filter(
                and_(User.id == user_id, User.is_active == True)
            ).first()

            if user:
                return {
                    "id": user.id,
                    "email": user.email,
                    "preferred_sizes": user.preferred_sizes,
                    "min_discount": user.min_discount,
                    "email_notifications": user.email_notifications,
                    "push_notifications": user.push_notifications
                }

            return None

        except JWTError:
            return None
        except Exception as e:
            logger.error(f"Error getting current user: {e}", exc_info=True)
            return None

    async def get_user_count(self) -> int:
        """Get total number of registered users using ORM"""
        try:
            count = self.db.query(User).filter(User.is_active == True).count()
            return count
        except Exception as e:
            logger.error(f"Error getting user count: {e}", exc_info=True)
            return 0

    async def update_user_profile(
        self,
        user_id: int,
        preferred_sizes: str = None,
        min_discount: int = None,
        email_notifications: bool = None,
        push_notifications: bool = None
    ) -> Dict[str, Any]:
        """Update user profile preferences using ORM"""
        logger.info(f"Updating profile for user ID: {user_id}")

        try:
            user = self.db.query(User).filter(
                and_(User.id == user_id, User.is_active == True)
            ).first()

            if not user:
                raise ValueError("User not found")

            # Update fields if provided
            if preferred_sizes is not None:
                user.preferred_sizes = preferred_sizes
            if min_discount is not None:
                user.min_discount = min_discount
            if email_notifications is not None:
                user.email_notifications = email_notifications
            if push_notifications is not None:
                user.push_notifications = push_notifications

            user.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(user)

            return {
                "id": user.id,
                "email": user.email,
                "preferred_sizes": user.preferred_sizes,
                "min_discount": user.min_discount,
                "email_notifications": user.email_notifications,
                "push_notifications": user.push_notifications
            }

        except ValueError:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating user profile: {e}", exc_info=True)
            raise ValueError("Failed to update profile")

    async def add_to_watchlist(
        self,
        user_id: int,
        product_id: int,
        size_uk: float,
        target_price: Optional[float] = None
    ) -> Dict[str, Any]:
        """Add a product to user's watchlist using ORM"""
        logger.info(f"Adding product {product_id} to watchlist for user {user_id}")

        try:
            # Check if already in watchlist
            existing = self.db.query(Watchlist).filter(
                and_(
                    Watchlist.user_id == user_id,
                    Watchlist.product_id == product_id,
                    Watchlist.size_uk == size_uk
                )
            ).first()

            if existing:
                raise ValueError("Product already in watchlist")

            # Add to watchlist
            watchlist_item = Watchlist(
                user_id=user_id,
                product_id=product_id,
                size_uk=size_uk,
                target_price=target_price,
                created_at=datetime.utcnow()
            )

            self.db.add(watchlist_item)
            self.db.commit()
            self.db.refresh(watchlist_item)

            return {
                "id": watchlist_item.id,
                "product_id": watchlist_item.product_id,
                "size_uk": watchlist_item.size_uk,
                "target_price": watchlist_item.target_price,
                "created_at": watchlist_item.created_at.isoformat() if watchlist_item.created_at else None,
                "message": "Product added to watchlist"
            }

        except ValueError:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error adding to watchlist: {e}", exc_info=True)
            raise ValueError("Failed to add product to watchlist")

    async def remove_from_watchlist(self, user_id: int, watchlist_id: int) -> Dict[str, Any]:
        """Remove a product from user's watchlist using ORM"""
        logger.info(f"Removing watchlist item {watchlist_id} for user {user_id}")

        try:
            watchlist_item = self.db.query(Watchlist).filter(
                and_(Watchlist.id == watchlist_id, Watchlist.user_id == user_id)
            ).first()

            if not watchlist_item:
                raise ValueError("Watchlist item not found")

            self.db.delete(watchlist_item)
            self.db.commit()

            return {"message": "Product removed from watchlist"}

        except ValueError:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error removing from watchlist: {e}", exc_info=True)
            raise ValueError("Failed to remove product from watchlist")

    async def get_user_watchlist(self, user_id: int) -> Dict[str, Any]:
        """Get user's watchlist with product details using ORM"""
        logger.info(f"Getting watchlist for user {user_id}")

        try:
            watchlist_items = self.db.query(Watchlist).filter(
                Watchlist.user_id == user_id
            ).all()

            watchlist = []
            for item in watchlist_items:
                product = item.product
                if not product:
                    continue

                # Get latest deal for this product and size
                deal = self.db.query(Deal).filter(
                    and_(
                        Deal.product_id == product.id,
                        Deal.size_uk == item.size_uk,
                        Deal.is_active == True
                    )
                ).first()

                watchlist.append({
                    "watchlist_id": item.id,
                    "product_id": product.id,
                    "title": product.title,
                    "size_uk": item.size_uk,
                    "target_price": float(item.target_price) if item.target_price else None,
                    "current_price": float(deal.deal_price) if deal else None,
                    "original_price": float(deal.original_price) if deal else None,
                    "discount_percentage": float(deal.discount_percentage) if deal else None,
                    "image_url": product.image_url,
                    "product_url": product.product_url,
                    "added_at": item.created_at.isoformat() if item.created_at else None,
                    "in_deal": deal is not None
                })

            return {
                "watchlist": watchlist,
                "count": len(watchlist)
            }

        except Exception as e:
            logger.error(f"Error getting watchlist: {e}", exc_info=True)
            return {"watchlist": [], "count": 0}
