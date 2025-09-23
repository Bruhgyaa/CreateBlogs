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

        st.subheader("🏁 Competitor Analysis")
        comp_mode = st.radio("Analyze by:", ["keywords", "domain"], horizontal=True)
        comp_input = st.text_input("Keywords or Domain", placeholder="e.g., ai blog generator OR example.com")
        num_results = st.slider("Results", 3, 10, 5)
        if st.button("Analyze Competitors") and comp_input:
            try:
                payload = {"num_results": num_results}
                if comp_mode == "domain":
                    payload["domain"] = comp_input
                else:
                    payload["keywords"] = comp_input
                resp = requests.post(f"{API_BASE_URL}/competitor-analysis", json=payload, timeout=30)
                if resp.status_code == 200:
                    st.session_state.competitor_data = resp.json()
                    st.success("Competitor analysis ready.")
                else:
                    st.error(resp.json().get("detail", "Error running competitor analysis"))
            except Exception as e:
                st.error(str(e))

        # Google Ads metrics
        st.subheader("📈 Google Ads Keyword Metrics")
        ads_kw_input = st.text_input("Seed keywords (comma-separated)", placeholder="AI blog generator, AI content tools")
        if st.button("Fetch Ads Metrics") and ads_kw_input.strip():
            try:
                keywords = [k.strip() for k in ads_kw_input.split(",") if k.strip()]
                payload = {"keywords": keywords}
                resp = requests.post(f"{API_BASE_URL}/ads/keyword-metrics", json=payload, timeout=30)
                if resp.status_code == 200:
                    st.session_state.ads_metrics = resp.json().get("items", [])
                    st.success("Fetched Ads metrics.")
                else:
                    st.error(resp.json().get("detail", "Error fetching Ads metrics"))
            except Exception as e:
                st.error(str(e))
        if "ads_metrics" in st.session_state and st.session_state.ads_metrics:
            for row in st.session_state.ads_metrics:
                with st.container():
                    st.markdown(f"- {row.get('keyword','')} — {row.get('avg_monthly_searches',0):,} searches, {row.get('competition','UNKNOWN').title()} competition")
        
        # Compare with our generated content
        if 'generated_blog' in st.session_state and 'competitor_data' in st.session_state:
            if st.button("Compare with Our Content"):
                try:
                    competitor_urls = [comp['link'] for comp in st.session_state.competitor_data.get('competitors', [])]
                    comparison_payload = {
                        'our_content': st.session_state.generated_blog['content'],
                        'competitor_urls': competitor_urls,
                        'focus_keywords': st.session_state.focus_keywords
                    }
                    resp = requests.post(f"{API_BASE_URL}/compare-with-competitors", json=comparison_payload, timeout=60)
                    if resp.status_code == 200:
                        st.session_state.comparison_data = resp.json()
                        st.success("Comparison analysis ready.")
                    else:
                        st.error(resp.json().get("detail", "Error running comparison"))
                except Exception as e:
                    st.error(str(e))
    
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

    # Display competitor analysis if available
    if 'competitor_data' in st.session_state:
        display_competitors(st.session_state.competitor_data)
    
    # Display comparison analysis if available
    if 'comparison_data' in st.session_state:
        display_comparison(st.session_state.comparison_data)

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

# ===== Helper functions for references (defined before use) =====
def make_inline_reference_links(content: str, references: List[Dict]) -> str:
    """Replace [ref:N] markers with markdown links to sources.

    For videos, append ?t=<seconds> or &t=<seconds> depending on URL.
    """
    ref_map: Dict[str, Dict] = {str(r.get('ref')): r for r in references if 'ref' in r}

    def replace_marker(match):
        token = match.group(0)  # e.g., [ref:1]
        ref_id = match.group(1)
        ref = ref_map.get(ref_id)
        if not ref:
            return token
        src = ref.get('source', '')
        if not src:
            return token
        if ref.get('type') == 'video' and ref.get('timestamp'):
            link = build_timestamp_link(src, ref['timestamp'])
        else:
            link = src
        return f"[{token}]({link})"

    import re
    return re.sub(r"\[ref:(\d+)\]", replace_marker, content)

def build_timestamp_link(url: str, hhmmss: str) -> str:
    """Build a YouTube (or generic) timestamped URL using t=<seconds>."""
    seconds = hhmmss_to_seconds(hhmmss)
    if '?' in url:
        sep = '&'
    else:
        sep = '?'
    return f"{url}{sep}t={seconds}"

def hhmmss_to_seconds(hhmmss: str) -> int:
    try:
        parts = hhmmss.strip().split(':')
        parts = [int(p) for p in parts]
        if len(parts) == 3:
            h, m, s = parts
        elif len(parts) == 2:
            h, m, s = 0, parts[0], parts[1]
        else:
            return int(parts[0])
        return h * 3600 + m * 60 + s
    except Exception:
        return 0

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
    
    # Expanded Queries (Clustered + Flat)
    with st.expander("🔍 View Expanded Queries (Query Fan-Out Results)", expanded=False):
        st.markdown("**Clustered keywords:**")
        clusters = blog_data.get('clustered_expansions', {})
        if clusters:
            colA, colB, colC = st.columns(3)
            with colA:
                st.markdown("### 🎯 Focus")
                for item in clusters.get('focus', []):
                    st.markdown(f"- {item}")
            with colB:
                st.markdown("### 🔍 Secondary")
                for item in clusters.get('secondary', []):
                    st.markdown(f"- {item}")
            with colC:
                st.markdown("### 🌐 Semantic")
                for item in clusters.get('semantic', []):
                    st.markdown(f"- {item}")

        st.markdown("---")
        st.markdown("**Flattened list used for generation:**")
        for i, query in enumerate(blog_data['expanded_queries'], 1):
            st.markdown(f"{i}. {query}")
    
    # Blog Content
    st.markdown("### 📝 Blog Content")
    
    # Content editor with copy functionality
    content = blog_data['content']
    refs = blog_data.get('references', [])

    # Transform [ref:N] markers to clickable links using references
    if refs and content:
        content = make_inline_reference_links(content, refs)
    
    # Add copy button
    if st.button("📋 Copy to Clipboard", key="copy_content"):
        st.write("Content copied to clipboard!")
    
    # Display content with markdown rendering
    st.markdown(content)
    
    # References (if available)
    if refs:
        with st.expander("📚 View Source References", expanded=False):
            for ref in refs:
                ref_type = ref.get('type', 'article')
                src = ref.get('source', '')
                ts = ref.get('timestamp', '')
                sentences = ref.get('sentences', [])
                sentence_str = ", ".join(map(str, sentences)) if sentences else "-"
                if ref_type == 'video' and ts:
                    link = build_timestamp_link(src, ts)
                    st.markdown(f"- [ref:{ref.get('ref','?')}] Video: [{src}]({link}) (at {ts}) — sentences: {sentence_str}")
                else:
                    st.markdown(f"- [ref:{ref.get('ref','?')}] Article: [{src}]({src}) — sentences: {sentence_str}")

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

def display_competitors(data: Dict):
    st.markdown("---")
    st.markdown("## 🏁 Competitor Blogs")
    st.caption(f"Query: {data.get('query','')}")
    items = data.get('competitors', [])
    if not items:
        st.info("No competitors found.")
        return
    for it in items:
        with st.container():
            st.markdown(f"### [{it.get('title','')}]({it.get('link','')})")
            c1, c2 = st.columns([4,1])
            with c1:
                st.write(it.get('snippet',''))
            with c2:
                st.metric("Relevance", f"{int(it.get('score',0))}/100")

def display_comparison(data: Dict):
    st.markdown("---")
    st.markdown("## 📊 Content Comparison Analysis")
    
    # Our content metrics
    our_content = data.get('our_content', {})
    st.markdown("### Our Content")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Word Count", our_content.get('word_count', 0))
    with col2:
        st.metric("Headings", our_content.get('heading_count', 0))
    with col3:
        st.metric("SEO Score", f"{our_content.get('seo_score', 0)}/100")
    
    # Competitor analysis
    competitors = data.get('competitors', [])
    if competitors:
        st.markdown("### Competitor Analysis")
        for comp in competitors:
            with st.expander(f"📄 {comp.get('title', 'Unknown')}", expanded=False):
                st.markdown(f"**URL:** [{comp.get('url', '')}]({comp.get('url', '')})")
                st.markdown(f"**Snippet:** {comp.get('snippet', '')}")
                st.metric("Relevance Score", f"{comp.get('relevance_score', 0)}/100")
    
    # AI-generated insights
    insights = data.get('insights', [])
    if insights:
        st.markdown("### 🤖 AI Insights for Improvement")
        for insight in insights:
            if insight.strip():
                st.markdown(f"• {insight.strip()}")

if __name__ == "__main__":
    main()

# ===== Helper functions for references =====
def make_inline_reference_links(content: str, references: List[Dict]) -> str:
    """Replace [ref:N] markers with markdown links to sources.

    For videos, append ?t=<seconds> or &t=<seconds> depending on URL.
    """
    ref_map: Dict[str, Dict] = {str(r.get('ref')): r for r in references if 'ref' in r}

    def replace_marker(match):
        token = match.group(0)  # e.g., [ref:1]
        ref_id = match.group(1)
        ref = ref_map.get(ref_id)
        if not ref:
            return token
        src = ref.get('source', '')
        if not src:
            return token
        if ref.get('type') == 'video' and ref.get('timestamp'):
            link = build_timestamp_link(src, ref['timestamp'])
        else:
            link = src
        return f"[{token}]({link})"

    import re
    return re.sub(r"\[ref:(\d+)\]", replace_marker, content)

def build_timestamp_link(url: str, hhmmss: str) -> str:
    """Build a YouTube (or generic) timestamped URL using t=<seconds>."""
    seconds = hhmmss_to_seconds(hhmmss)
    if '?' in url:
        sep = '&'
    else:
        sep = '?'
    return f"{url}{sep}t={seconds}"

def hhmmss_to_seconds(hhmmss: str) -> int:
    try:
        parts = hhmmss.strip().split(':')
        parts = [int(p) for p in parts]
        if len(parts) == 3:
            h, m, s = parts
        elif len(parts) == 2:
            h, m, s = 0, parts[0], parts[1]
        else:
            return int(parts[0])
        return h * 3600 + m * 60 + s
    except Exception:
        return 0
