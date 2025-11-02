from fastapi import APIRouter, HTTPException, status, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from datetime import datetime, timedelta
from pydantic import BaseModel, EmailStr, validator
from sqlalchemy.orm import Session
import logging

from backend.services.auth_service import AuthService
from backend.database.connection import get_db
from backend.utils.rate_limiter import rate_limit
from backend.utils.validators import (
    validate_password_strength, validate_preferred_sizes,
    validate_discount_percentage, sanitize_string, SecurityHeaders
)

router = APIRouter()
security = HTTPBearer()
logger = logging.getLogger(__name__)

def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    """Dependency injection for AuthService"""
    return AuthService(db)

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    preferred_sizes: str = "8,8.5,9"
    min_discount: int = 30
    
    @validator('password')
    def validate_password(cls, v):
        is_valid, error_msg = validate_password_strength(v)
        if not is_valid:
            raise ValueError(error_msg)
        return v
    
    @validator('preferred_sizes')
    def validate_sizes(cls, v):
        is_valid, error_msg = validate_preferred_sizes(v)
        if not is_valid:
            raise ValueError(error_msg)
        return sanitize_string(v, 100)
    
    @validator('min_discount')
    def validate_discount(cls, v):
        is_valid, error_msg = validate_discount_percentage(v)
        if not is_valid:
            raise ValueError(error_msg)
        return v

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class UserResponse(BaseModel):
    id: int
    email: str
    preferred_sizes: str
    min_discount: int
    email_notifications: bool
    push_notifications: bool

class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordReset(BaseModel):
    token: str
    new_password: str
    
    @validator('new_password')
    def validate_new_password(cls, v):
        is_valid, error_msg = validate_password_strength(v)
        if not is_valid:
            raise ValueError(error_msg)
        return v

class UserProfileUpdate(BaseModel):
    preferred_sizes: str = None
    min_discount: int = None
    email_notifications: bool = None
    push_notifications: bool = None
    
    @validator('preferred_sizes')
    def validate_sizes(cls, v):
        if v is not None:
            is_valid, error_msg = validate_preferred_sizes(v)
            if not is_valid:
                raise ValueError(error_msg)
            return sanitize_string(v, 100)
        return v
    
    @validator('min_discount')
    def validate_discount(cls, v):
        if v is not None:
            is_valid, error_msg = validate_discount_percentage(v)
            if not is_valid:
                raise ValueError(error_msg)
        return v

class WatchlistItem(BaseModel):
    product_id: int
    size_uk: float
    target_price: float = None

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth_service: AuthService = Depends(get_auth_service)
):
    """Get current user from JWT token"""
    try:
        user = await auth_service.get_current_user(credentials.credentials)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return user
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

@router.post("/register", response_model=Token)
@rate_limit("register", max_requests=3, window_minutes=15)
async def register(
    user: UserCreate,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Register a new user with database integration"""
    logger.info(f"Registering user: {user.email}")
    
    try:
        result = await auth_service.register_user(
            email=user.email,
            password=user.password,
            preferred_sizes=user.preferred_sizes,
            min_discount=user.min_discount
        )
        
        logger.info(f"User {user.email} registered successfully")
        return {"access_token": result["access_token"], "token_type": result["token_type"]}
        
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(
            status_code=500,
            detail="Registration failed"
        )

@router.post("/login", response_model=Token)
@rate_limit("login", max_requests=5, window_minutes=15)
async def login(
    user: UserLogin,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Login user with database authentication"""
    logger.info(f"Login attempt for user: {user.email}")
    
    try:
        result = await auth_service.login_user(user.email, user.password)
        
        logger.info(f"User {user.email} logged in successfully")
        return {"access_token": result["access_token"], "token_type": result["token_type"]}
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(
            status_code=500,
            detail="Login failed"
        )

@router.get("/me", response_model=UserResponse)
async def get_user_profile(current_user: dict = Depends(get_current_user)):
    """Get current user profile"""
    return current_user

@router.post("/password-reset-request")
@rate_limit("password_reset_request", max_requests=3, window_minutes=60)
async def request_password_reset(
    reset_request: PasswordResetRequest,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Request password reset token"""
    try:
        result = await auth_service.request_password_reset(reset_request.email)
        return result
    except Exception as e:
        logger.error(f"Password reset request error: {e}")
        return {"message": "If the email exists, you will receive reset instructions"}

@router.post("/password-reset")
@rate_limit("password_reset", max_requests=3, window_minutes=60)
async def reset_password(
    reset_data: PasswordReset,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Reset password using token"""
    try:
        result = await auth_service.reset_password(reset_data.token, reset_data.new_password)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Password reset error: {e}")
        raise HTTPException(status_code=500, detail="Password reset failed")

@router.put("/profile", response_model=UserResponse)
async def update_profile(
    profile_data: UserProfileUpdate,
    current_user: dict = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """Update user profile"""
    try:
        result = await auth_service.update_user_profile(
            user_id=current_user["id"],
            preferred_sizes=profile_data.preferred_sizes,
            min_discount=profile_data.min_discount,
            email_notifications=profile_data.email_notifications,
            push_notifications=profile_data.push_notifications
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Profile update error: {e}")
        raise HTTPException(status_code=500, detail="Profile update failed")

@router.post("/watchlist")
async def add_to_watchlist(
    item: WatchlistItem,
    current_user: dict = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """Add product to user's watchlist"""
    try:
        result = await auth_service.add_to_watchlist(
            current_user["id"],
            item.product_id,
            item.size_uk,
            item.target_price
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Add to watchlist error: {e}")
        raise HTTPException(status_code=500, detail="Failed to add to watchlist")

@router.delete("/watchlist/{watchlist_id}")
async def remove_from_watchlist(
    watchlist_id: int,
    current_user: dict = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """Remove product from user's watchlist"""
    try:
        result = await auth_service.remove_from_watchlist(current_user["id"], watchlist_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Remove from watchlist error: {e}")
        raise HTTPException(status_code=500, detail="Failed to remove from watchlist")

@router.get("/watchlist")
async def get_watchlist(
    current_user: dict = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """Get user's watchlist"""
    try:
        result = await auth_service.get_user_watchlist(current_user["id"])
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Get watchlist error: {e}")
        raise HTTPException(status_code=500, detail="Failed to get watchlist")

@router.get("/status")
async def auth_status(auth_service: AuthService = Depends(get_auth_service)):
    """Check authentication service status"""
    user_count = await auth_service.get_user_count()
    return {
        "status": "healthy",
        "service": "authentication",
        "registered_users": user_count,
        "timestamp": datetime.utcnow().isoformat()
    }
