#!/usr/bin/env python3
"""
Startup script for AI Blog Generator Frontend
"""

import subprocess
import sys
import os
from pathlib import Path

def check_dependencies():
    """Check if required packages are installed"""
    try:
        import streamlit
        print("✅ Streamlit is installed")
    except ImportError:
        print("❌ Streamlit is not installed")
        print("   Please run: pip install -r requirements.txt")
        return False
    
    try:
        import requests
        print("✅ Requests is installed")
    except ImportError:
        print("❌ Requests is not installed")
        print("   Please run: pip install -r requirements.txt")
        return False
    
    return True

def check_backend():
    """Check if backend is running"""
    try:
        import requests
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend is running")
            return True
        else:
            print("⚠️  Backend is running but returned an error")
            return False
    except:
        print("❌ Backend is not running")
        print("   Please start the backend first with: python start_backend.py")
        return False

def main():
    """Main function to start the frontend"""
    print("🎨 Starting AI Blog Generator Frontend...")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check backend
    print("\n🔍 Checking backend status...")
    backend_running = check_backend()
    
    if not backend_running:
        print("\n💡 To start the backend, run in another terminal:")
        print("   python start_backend.py")
        print("\n⚠️  Frontend will start but may not work without backend")
    
    print("\n" + "=" * 50)
    print("🚀 Starting Streamlit frontend...")
    print("📍 Frontend will be available at: http://localhost:8501")
    print("🔗 Backend should be running at: http://localhost:8000")
    print("\nPress Ctrl+C to stop the frontend")
    print("=" * 50)
    
    # Start Streamlit
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "frontend/app.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ])
    except KeyboardInterrupt:
        print("\n👋 Frontend stopped by user")
    except Exception as e:
        print(f"❌ Error starting frontend: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
