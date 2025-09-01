#!/usr/bin/env python3
"""
Setup script for AI Blog Generator
"""

import os
import sys
import subprocess
from pathlib import Path

def print_banner():
    """Print the project banner"""
    print("=" * 60)
    print("🚀 AI Blog Generator - Setup Script")
    print("=" * 60)
    print("An intelligent blog generation tool powered by Google Gemini")
    print("with advanced Query Fan-Out technology")
    print("=" * 60)

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def install_dependencies():
    """Install required dependencies"""
    print("\n📦 Installing dependencies...")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def create_env_file():
    """Create .env file from template"""
    env_file = Path(".env")
    env_example = Path("env_example.txt")
    
    if env_file.exists():
        print("✅ .env file already exists")
        return True
    
    if not env_example.exists():
        print("❌ env_example.txt not found")
        return False
    
    try:
        # Copy env_example.txt to .env
        with open(env_example, 'r') as f:
            content = f.read()
        
        with open(env_file, 'w') as f:
            f.write(content)
        
        print("✅ .env file created from template")
        print("⚠️  Please edit .env file with your actual API keys")
        return True
    except Exception as e:
        print(f"❌ Error creating .env file: {e}")
        return False

def check_env_variables():
    """Check if environment variables are set"""
    print("\n🔑 Checking environment variables...")
    
    load_dotenv()
    
    gemini_key = os.getenv("GEMINI_API_KEY")
    serper_key = os.getenv("SERPER_API_KEY")
    model = os.getenv("MODEL", "gemini-1.5-flash")
    
    if gemini_key and gemini_key != "your_gemini_api_key_here":
        print("✅ GEMINI_API_KEY is set")
    else:
        print("❌ GEMINI_API_KEY is not set or is default value")
        print("   Please add your Gemini API key to .env file")
    
    if serper_key and serper_key != "your_serper_api_key_here":
        print("✅ SERPER_API_KEY is set")
    else:
        print("❌ SERPER_API_KEY is not set or is default value")
        print("   Please add your Serper API key to .env file")
    
    print(f"🤖 Model: {model}")
    
    return bool(gemini_key and gemini_key != "your_gemini_api_key_here")

def test_imports():
    """Test if all required packages can be imported"""
    print("\n🧪 Testing imports...")
    
    required_packages = [
        "fastapi", "uvicorn", "google.generativeai", 
        "streamlit", "requests", "beautifulsoup4"
    ]
    
    all_imported = True
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            all_imported = False
    
    return all_imported

def print_next_steps():
    """Print next steps for the user"""
    print("\n" + "=" * 60)
    print("🎉 Setup Complete! Here's what to do next:")
    print("=" * 60)
    
    print("\n1️⃣  Start the Backend:")
    print("   python start_backend.py")
    print("   (This will start the FastAPI server on http://localhost:8000)")
    
    print("\n2️⃣  Start the Frontend (in a new terminal):")
    print("   python start_frontend.py")
    print("   (This will start the Streamlit app on http://localhost:8501)")
    
    print("\n3️⃣  Access the Application:")
    print("   🌐 Frontend: http://localhost:8501")
    print("   🔌 Backend API: http://localhost:8000")
    print("   📚 API Docs: http://localhost:8000/docs")
    
    print("\n4️⃣  Generate Your First Blog:")
    print("   - Choose blog style (Classic or Professional)")
    print("   - Enter focus keywords")
    print("   - Add video/website links (optional)")
    print("   - Click 'Generate Blog'")
    
    print("\n📖 For more information, check the README.md file")
    print("=" * 60)

def main():
    """Main setup function"""
    print_banner()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Setup failed. Please check the error messages above.")
        sys.exit(1)
    
    # Test imports
    if not test_imports():
        print("\n❌ Some packages failed to import. Please check the installation.")
        sys.exit(1)
    
    # Create .env file
    create_env_file()
    
    # Check environment variables
    check_env_variables()
    
    # Print next steps
    print_next_steps()

if __name__ == "__main__":
    try:
        from dotenv import load_dotenv
        main()
    except ImportError:
        print("❌ python-dotenv not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "python-dotenv"])
        from dotenv import load_dotenv
        main()
