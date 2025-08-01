from fastapi import APIRouter, HTTPException, status
from fastapi.security import HTTPBearer
from datetime import datetime, timedelta
from pydantic import BaseModel, EmailStr
import logging

router = APIRouter()
security = HTTPBearer()
logger = logging.getLogger(__name__)

# Configuration
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Temporary in-memory user storage for testing
temp_users = {}

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    preferred_sizes: str = "8,8.5,9"
    min_discount: int = 30

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

def verify_password(plain_password, stored_password):
    # Simplified password verification for testing
    return plain_password == stored_password

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    # For now, return a simple token format (in production, use proper JWT)
    return f"token_{data.get('sub')}_{int(expire.timestamp())}"

@router.post("/register", response_model=Token)
async def register(user: UserCreate):
    """Register a new user (simplified for testing)"""
    logger.info(f"Registering user: {user.email}")
    
    # Check if user exists
    if user.email in temp_users:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    
    # Create new user in temporary storage
    temp_users[user.email] = {
        "email": user.email,
        "password": user.password,  # In production, hash this!
        "preferred_sizes": user.preferred_sizes,
        "min_discount": user.min_discount,
        "created_at": datetime.utcnow()
    }
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    logger.info(f"User {user.email} registered successfully")
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/login", response_model=Token)
async def login(user: UserLogin):
    """Login user (simplified for testing)"""
    logger.info(f"Login attempt for user: {user.email}")
    
    # Check if user exists and password is correct
    stored_user = temp_users.get(user.email)
    if not stored_user or not verify_password(user.password, stored_user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Update last login
    stored_user["last_login"] = datetime.utcnow()
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    logger.info(f"User {user.email} logged in successfully")
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/status")
async def auth_status():
    """Check authentication service status"""
    return {
        "status": "healthy",
        "service": "authentication",
        "registered_users": len(temp_users),
        "timestamp": datetime.utcnow().isoformat()
    }
