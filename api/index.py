"""
Vercel serverless function entry point for FastAPI backend
This file makes the FastAPI app work with Vercel's serverless functions
"""

from backend.main import app

# Vercel will use this as the handler
handler = app
