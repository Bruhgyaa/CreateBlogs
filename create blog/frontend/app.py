import streamlit as st
import requests
import json
import time
from typing import List, Dict
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
API_BASE_URL = "http://localhost:8000"

# Page configuration
st.set_page_config(
    page_title="AI Blog Generator",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #667eea;
        margin: 0.5rem 0;
    }
    
    .blog-style-toggle {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border: 2px solid #e9ecef;
        margin: 1rem 0;
    }
    
    .input-section {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        border: 1px solid #e9ecef;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .generated-content {
        background: #f8f9fa;
        padding: 2rem;
        border-radius: 10px;
        border: 1px solid #e9ecef;
        margin: 1rem 0;
    }
    
    .expanded-queries {
        background: #e3f2fd;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #2196f3;
        margin: 1rem 0;
    }
    
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 25px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    
    .loading-spinner {
        text-align: center;
        padding: 2rem;
    }
    
    .error-message {
        background: #ffebee;
        color: #c62828;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #f44336;
        margin: 1rem 0;
    }
    
    .success-message {
        background: #e8f5e8;
        color: #2e7d32;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #4caf50;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application function"""
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>✍️ AI Blog Generator</h1>
        <p>Create high-quality blog content powered by Google Gemini with advanced Query Fan-Out technology</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Status Check
        if st.button("🔍 Check API Status"):
            check_api_status()
        
        # Blog Style Selection
        st.subheader("📝 Blog Style")
        blog_style = st.radio(
            "Choose your writing style:",
            ["classic", "professional"],
            format_func=lambda x: "Classic (Casual, Storytelling)" if x == "classic" else "Professional (Formal, Business)",
            help="Classic: Casual, conversational, personal tone. Professional: Formal, authoritative, business-oriented."
        )
        
        # Display style description
        if blog_style == "classic":
            st.info("🎭 **Classic Style**: Personal, conversational, storytelling format with 'you' and 'I' pronouns.")
        else:
            st.info("💼 **Professional Style**: Formal, authoritative, data-driven content with third-person perspective.")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Input Form
        with st.form("blog_generator_form"):
            st.subheader("📝 Blog Content Input")
            
            # Focus Keywords
            focus_keywords = st.text_input(
                "🎯 Focus Keywords *",
                placeholder="e.g., artificial intelligence, machine learning, automation",
                help="Main topic and keywords for your blog post"
            )
            
            # Secondary Keywords
            secondary_keywords = st.text_input(
                "🔍 Secondary Keywords",
                placeholder="e.g., AI trends, future of work, digital transformation",
                help="Additional keywords to enhance content depth"
            )
            
            # Video Links
            st.subheader("🎥 Video Resources")
            video_links_input = st.text_area(
                "YouTube or Video Links",
                placeholder="Enter video URLs, one per line:\nhttps://youtube.com/watch?v=...\nhttps://youtu.be/...",
                help="Add video links to provide additional context for your blog"
            )
            
            # Other Links
            st.subheader("🔗 Other Resources")
            other_links_input = st.text_area(
                "Articles, Websites, or Other Links",
                placeholder="Enter URLs, one per line:\nhttps://example.com/article\nhttps://blog.example.com",
                help="Add web articles or websites for additional research context"
            )
            
            # Submit Button
            submit_button = st.form_submit_button(
                "🚀 Generate Blog",
                use_container_width=True
            )
    
    with col2:
        # Quick Tips
        st.subheader("💡 Quick Tips")
        st.markdown("""
        - **Focus Keywords**: Be specific and relevant
        - **Video Links**: YouTube URLs work best
        - **Other Links**: Include authoritative sources
        - **Style Choice**: Classic for personal blogs, Professional for business
        """)
        
        # Example Keywords
        st.subheader("🎯 Example Keywords")
        if st.button("Load AI Example"):
            st.session_state.focus_keywords = "artificial intelligence"
            st.session_state.secondary_keywords = "machine learning, automation, future of work"
            st.session_state.video_links = "https://youtube.com/watch?v=dQw4w9WgXcQ"
            st.session_state.other_links = "https://openai.com/blog"
            st.rerun()
    
    # Process form submission
    if submit_button and focus_keywords:
        # Parse links
        video_links = [link.strip() for link in video_links_input.split('\n') if link.strip()] if video_links_input else []
        other_links = [link.strip() for link in other_links_input.split('\n') if link.strip()] if other_links_input else []
        
        # Generate blog
        generate_blog(focus_keywords, secondary_keywords, video_links, other_links, blog_style)
    
    # Display generated content if available
    if 'generated_blog' in st.session_state:
        display_generated_content()

def check_api_status():
    """Check if the FastAPI backend is running"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            st.success("✅ API is running and healthy!")
        else:
            st.error("❌ API returned an error")
    except requests.exceptions.RequestException:
        st.error("❌ Cannot connect to API. Make sure the backend is running on http://localhost:8000")

def generate_blog(focus_keywords: str, secondary_keywords: str, video_links: List[str], other_links: List[str], blog_style: str):
    """Generate blog content using the API"""
    
    # Show loading state
    with st.spinner("🤖 Google Gemini is generating your blog content..."):
        try:
            # Prepare request data
            request_data = {
                "blog_style": blog_style,
                "focus_keywords": focus_keywords,
                "secondary_keywords": secondary_keywords,
                "video_links": video_links,
                "other_links": other_links
            }
            
            # Make API request
            response = requests.post(
                f"{API_BASE_URL}/generate-blog",
                json=request_data,
                timeout=120
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Store in session state
                st.session_state.generated_blog = result
                st.session_state.focus_keywords = focus_keywords
                st.session_state.blog_style = blog_style
                
                st.success("🎉 Blog generated successfully!")
                st.rerun()
                
            else:
                error_msg = response.json().get('detail', 'Unknown error occurred')
                st.error(f"❌ Error generating blog: {error_msg}")
                
        except requests.exceptions.RequestException as e:
            st.error(f"❌ Connection error: {str(e)}")
            st.info("💡 Make sure the FastAPI backend is running on http://localhost:8000")
        except Exception as e:
            st.error(f"❌ Unexpected error: {str(e)}")

def display_generated_content():
    """Display the generated blog content"""
    
    blog_data = st.session_state.generated_blog
    
    st.markdown("---")
    st.markdown("## 📖 Generated Blog Content")
    
    # Blog Style Badge
    style_emoji = "🎭" if st.session_state.blog_style == "classic" else "💼"
    style_text = "Classic Style" if st.session_state.blog_style == "classic" else "Professional Style"
    st.markdown(f"{style_emoji} **{style_text}** | 🎯 **Focus**: {st.session_state.focus_keywords}")
    
    # Metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("📊 Word Count", blog_data['word_count'])
    with col2:
        st.metric("⭐ SEO Score", f"{blog_data['seo_score']}/100")
    with col3:
        st.metric("🔍 Expanded Queries", len(blog_data['expanded_queries']))
    
    # Expanded Queries
    with st.expander("🔍 View Expanded Queries (Query Fan-Out Results)", expanded=False):
        st.markdown("**Topics and queries used to enhance your content:**")
        for i, query in enumerate(blog_data['expanded_queries'], 1):
            st.markdown(f"{i}. {query}")
    
    # Blog Content
    st.markdown("### 📝 Blog Content")
    
    # Content editor with copy functionality
    content = blog_data['content']
    
    # Add copy button
    if st.button("📋 Copy to Clipboard", key="copy_content"):
        st.write("Content copied to clipboard!")
    
    # Display content with markdown rendering
    st.markdown(content)
    
    # Download options
    st.markdown("### 💾 Download Options")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("📄 Download as Markdown"):
            download_content(content, "blog_post.md", "text/markdown")
    
    with col2:
        if st.button("📝 Download as Text"):
            download_content(content, "blog_post.txt", "text/plain")
    
    # Regenerate option
    st.markdown("---")
    if st.button("🔄 Regenerate with Different Style"):
        del st.session_state.generated_blog
        st.rerun()

def download_content(content: str, filename: str, mime_type: str):
    """Download content as a file"""
    st.download_button(
        label=f"Download {filename}",
        data=content,
        file_name=filename,
        mime=mime_type
    )

if __name__ == "__main__":
    main()
