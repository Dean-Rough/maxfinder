from fastapi import FastAPI, HTTPException, Depends, status, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from contextlib import asynccontextmanager
import uvicorn
import os
from dotenv import load_dotenv
import time

from backend.api.v1 import deals, auth
from backend.utils.logging import setup_logging

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    setup_logging()
    print("🚀 Air Max 1 Finder API Starting...")

    # Initialize database
    from backend.database.connection import init_db
    try:
        init_db()
        print("✅ Database initialized successfully")
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")

    print("🚀 Air Max 1 Finder API Ready")
    yield
    # Shutdown
    print("🛑 Air Max 1 Finder API Shutdown")

app = FastAPI(
    title="Air Max 1 Finder API",
    description="Personal Air Max 1 deal finder for UK retailers",
    version="1.0.0",
    lifespan=lifespan
)

# Rate limiting storage (in production, use Redis)
request_counts = {}

@app.middleware("http")
async def security_headers_middleware(request: Request, call_next):
    """Add security headers and basic rate limiting"""
    
    # Basic rate limiting (100 requests per minute per IP)
    client_ip = request.client.host
    current_time = int(time.time() / 60)  # Current minute
    
    if client_ip not in request_counts:
        request_counts[client_ip] = {}
    
    if current_time not in request_counts[client_ip]:
        request_counts[client_ip][current_time] = 0
    
    # Clean old entries
    for ip in list(request_counts.keys()):
        request_counts[ip] = {k: v for k, v in request_counts[ip].items() if k >= current_time - 1}
        if not request_counts[ip]:
            del request_counts[ip]
    
    if request_counts[client_ip][current_time] >= 100:
        return Response(
            content='{"detail": "Rate limit exceeded"}',
            status_code=429,
            headers={"Content-Type": "application/json"}
        )
    
    request_counts[client_ip][current_time] += 1
    
    # Process request
    response = await call_next(request)
    
    # Add security headers
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    
    return response

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://your-domain.com"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["authentication"])
app.include_router(deals.router, prefix="/api/v1/deals", tags=["deals"])

@app.get("/")
async def root():
    return {"message": "Air Max 1 Finder API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "air-max-1-finder"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
