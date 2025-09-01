from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

from backend.services.openai_service import GeminiService
from backend.services.query_expansion import QueryExpansionService
from backend.services.serpapi_service import SerperService

# Load environment variables
load_dotenv()

app = FastAPI(
    title="AI Blog Generator API",
    description="Generate high-quality blog content using Google Gemini and advanced query expansion",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
gemini_service = GeminiService()
query_expansion_service = QueryExpansionService()
serper_service = SerperService()

class BlogRequest(BaseModel):
    blog_style: str  # "classic" or "professional"
    focus_keywords: str
    secondary_keywords: Optional[str] = ""
    video_links: Optional[List[str]] = []
    other_links: Optional[List[str]] = []

class QueryExpansionRequest(BaseModel):
    keywords: str
    links: Optional[List[str]] = []

class BlogResponse(BaseModel):
    content: str
    expanded_queries: List[str]
    word_count: int
    seo_score: float

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "AI Blog Generator API is running"}

@app.post("/expand-queries", response_model=List[str])
async def expand_queries(request: QueryExpansionRequest):
    """Expand keywords and links using Query Fan-Out tool"""
    try:
        expanded_queries = await query_expansion_service.expand_queries(
            keywords=request.keywords,
            links=request.links or []
        )
        return expanded_queries
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error expanding queries: {str(e)}")

@app.post("/generate-blog", response_model=BlogResponse)
async def generate_blog(request: BlogRequest):
    """Generate blog content based on style and expanded queries"""
    try:
        # Validate blog style
        if request.blog_style not in ["classic", "professional"]:
            raise HTTPException(status_code=400, detail="Blog style must be 'classic' or 'professional'")
        
        # Expand queries using Query Fan-Out
        all_keywords = f"{request.focus_keywords} {request.secondary_keywords}".strip()
        expanded_queries = await query_expansion_service.expand_queries(
            keywords=all_keywords,
            links=request.video_links + request.other_links
        )
        
        # Generate blog content
        blog_content = await gemini_service.generate_blog(
            style=request.blog_style,
            focus_keywords=request.focus_keywords,
            expanded_queries=expanded_queries,
            video_links=request.video_links,
            other_links=request.other_links
        )
        
        # Calculate metrics
        word_count = len(blog_content.split())
        seo_score = calculate_seo_score(blog_content, request.focus_keywords)
        
        return BlogResponse(
            content=blog_content,
            expanded_queries=expanded_queries,
            word_count=word_count,
            seo_score=seo_score
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating blog: {str(e)}")

def calculate_seo_score(content: str, focus_keywords: str) -> float:
    """Calculate a basic SEO score based on keyword usage and content structure"""
    try:
        content_lower = content.lower()
        keywords_lower = focus_keywords.lower().split()
        
        # Count keyword occurrences
        keyword_count = sum(content_lower.count(keyword) for keyword in keywords_lower)
        
        # Check for headings (H1, H2, H3)
        heading_count = content.count('#') + content.count('##') + content.count('###')
        
        # Basic scoring algorithm
        score = min(100, (keyword_count * 10) + (heading_count * 5) + 20)
        return round(score, 2)
    except:
        return 50.0

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
