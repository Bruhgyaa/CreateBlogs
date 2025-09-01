from pydantic import BaseModel, Field
from typing import List, Optional

class BlogRequest(BaseModel):
    """Request model for blog generation"""
    blog_style: str = Field(..., description="Blog style: 'classic' or 'professional'")
    focus_keywords: str = Field(..., description="Main focus keywords for the blog")
    secondary_keywords: Optional[str] = Field("", description="Additional secondary keywords")
    video_links: Optional[List[str]] = Field([], description="List of video links (YouTube, etc.)")
    other_links: Optional[List[str]] = Field([], description="List of other web links (articles, websites)")

class QueryExpansionRequest(BaseModel):
    """Request model for query expansion"""
    keywords: str = Field(..., description="Keywords to expand")
    links: Optional[List[str]] = Field([], description="Links to analyze and expand")

class BlogResponse(BaseModel):
    """Response model for blog generation"""
    content: str = Field(..., description="Generated blog content")
    expanded_queries: List[str] = Field(..., description="List of expanded queries used")
    word_count: int = Field(..., description="Total word count of the blog")
    seo_score: float = Field(..., description="SEO optimization score (0-100)")

class QueryExpansionResponse(BaseModel):
    """Response model for query expansion"""
    expanded_queries: List[str] = Field(..., description="List of expanded queries")
    source_analysis: dict = Field(..., description="Analysis of source links")
    keyword_suggestions: List[str] = Field(..., description="Suggested additional keywords")

class HealthResponse(BaseModel):
    """Health check response model"""
    status: str = Field(..., description="Service status")
    message: str = Field(..., description="Status message")
    timestamp: str = Field(..., description="Current timestamp")
