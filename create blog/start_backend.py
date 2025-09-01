#!/usr/bin/env python3
"""
Startup script for AI Blog Generator Backend
"""

import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

if __name__ == "__main__":
    print("🚀 Starting AI Blog Generator Backend...")
    print("📍 API will be available at: http://localhost:8000")
    print("📚 API Documentation at: http://localhost:8000/docs")
    print("🔍 Health Check at: http://localhost:8000/health")
    print("\nPress Ctrl+C to stop the server")
    print("-" * 50)
    
    # Check for required environment variables
    gemini_key = os.getenv("GEMINI_API_KEY")
    serper_key = os.getenv("SERPER_API_KEY")
    model = os.getenv("MODEL", "gemini-1.5-flash")
    
    if not gemini_key:
        print("⚠️  Warning: GEMINI_API_KEY not found in environment variables")
        print("   Blog generation features will not work properly")
    
    if not serper_key:
        print("⚠️  Warning: SERPER_API_KEY not found in environment variables")
        print("   Query expansion features may be limited")
    
    print(f"🤖 Using Gemini model: {model}")
    print("-" * 50)
    
    # Start the server
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
