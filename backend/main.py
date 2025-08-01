from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from contextlib import asynccontextmanager
import uvicorn
import os
from dotenv import load_dotenv

from api.v1 import deals, auth
from utils.logging import setup_logging

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    setup_logging()
    print("🚀 Air Max 1 Finder API Started")
    yield
    # Shutdown
    print("🛑 Air Max 1 Finder API Shutdown")

app = FastAPI(
    title="Air Max 1 Finder API",
    description="Personal Air Max 1 deal finder for UK retailers",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://your-domain.com"],
    allow_credentials=True,
    allow_methods=["*"],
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
