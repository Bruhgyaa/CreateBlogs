#!/usr/bin/env python3
"""
Demo script for AI Blog Generator
This script demonstrates the API endpoints with sample data
"""

import requests
import json
import time
from typing import Dict, Any

# Configuration
API_BASE_URL = "http://localhost:8000"

def print_section(title: str):
    """Print a section header"""
    print(f"\n{'='*60}")
    print(f"🔍 {title}")
    print(f"{'='*60}")

def check_api_health():
    """Check if the API is running"""
    print_section("API Health Check")
    
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Status: {data.get('status')}")
            print(f"📝 Message: {data.get('message')}")
            return True
        else:
            print(f"❌ API returned status code: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to API: {e}")
        print("💡 Make sure the backend is running with: python start_backend.py")
        return False

def test_query_expansion():
    """Test the query expansion endpoint"""
    print_section("Testing Query Expansion (Query Fan-Out)")
    
    sample_data = {
        "keywords": "artificial intelligence machine learning",
        "links": [
            "https://youtube.com/watch?v=dQw4w9WgXcQ",
            "https://openai.com/blog"
        ]
    }
    
    try:
        print("📤 Sending request to expand queries...")
        print(f"   Keywords: {sample_data['keywords']}")
        print(f"   Links: {sample_data['links']}")
        
        response = requests.post(
            f"{API_BASE_URL}/expand-queries",
            json=sample_data,
            timeout=30
        )
        
        if response.status_code == 200:
            expanded_queries = response.json()
            print(f"✅ Successfully expanded to {len(expanded_queries)} queries:")
            for i, query in enumerate(expanded_queries, 1):
                print(f"   {i}. {query}")
            return expanded_queries
        else:
            error_msg = response.json().get('detail', 'Unknown error')
            print(f"❌ Error: {error_msg}")
            return []
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        return []

def test_blog_generation():
    """Test the blog generation endpoint"""
    print_section("Testing Blog Generation")
    
    # Test both styles
    styles = ["classic", "professional"]
    
    for style in styles:
        print(f"\n🎭 Testing {style.title()} Style Blog Generation...")
        
        sample_data = {
            "blog_style": style,
            "focus_keywords": "artificial intelligence in healthcare",
            "secondary_keywords": "machine learning, medical diagnosis, patient care",
            "video_links": [
                "https://youtube.com/watch?v=dQw4w9WgXcQ"
            ],
            "other_links": [
                "https://openai.com/blog",
                "https://www.nature.com/subjects/artificial-intelligence"
            ]
        }
        
        try:
            print(f"📤 Generating {style} style blog...")
            print(f"   Focus: {sample_data['focus_keywords']}")
            print(f"   Secondary: {sample_data['secondary_keywords']}")
            
            response = requests.post(
                f"{API_BASE_URL}/generate-blog",
                json=sample_data,
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ {style.title()} blog generated successfully!")
                print(f"   📊 Word Count: {result['word_count']}")
                print(f"   ⭐ SEO Score: {result['seo_score']}/100")
                print(f"   🔍 Expanded Queries: {len(result['expanded_queries'])}")
                
                # Show a preview of the content
                content = result['content']
                preview = content[:200] + "..." if len(content) > 200 else content
                print(f"   📝 Content Preview: {preview}")
                
            else:
                error_msg = response.json().get('detail', 'Unknown error')
                print(f"❌ Error generating {style} blog: {error_msg}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
        
        # Wait between requests
        if style != styles[-1]:
            print("⏳ Waiting 5 seconds before next test...")
            time.sleep(5)

def run_demo():
    """Run the complete demo"""
    print("🚀 AI Blog Generator - API Demo")
    print("This demo will test all the main features of the system")
    
    # Check API health
    if not check_api_health():
        print("\n❌ Demo cannot continue. Please start the backend first.")
        return
    
    # Test query expansion
    expanded_queries = test_query_expansion()
    
    # Test blog generation
    test_blog_generation()
    
    print_section("Demo Complete")
    print("🎉 All tests completed!")
    print("\n💡 Next steps:")
    print("   1. Try the Streamlit frontend: python start_frontend.py")
    print("   2. Explore the API docs: http://localhost:8000/docs")
    print("   3. Generate your own blogs with different keywords and styles")

if __name__ == "__main__":
    try:
        run_demo()
    except KeyboardInterrupt:
        print("\n👋 Demo stopped by user")
    except Exception as e:
        print(f"\n❌ Demo failed with error: {e}")
        print("Please check that the backend is running and try again.")
