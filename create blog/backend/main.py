from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import logging
import re
import os
from dotenv import load_dotenv

from backend.services.openai_service import GeminiService
from backend.services.query_expansion import QueryExpansionService
from backend.services.serpapi_service import SerperService
from backend.services.google_ads_service import GoogleAdsService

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
google_ads_service = GoogleAdsService()

class BlogRequest(BaseModel):
    blog_style: str  # "classic" or "professional"
    focus_keywords: str
    secondary_keywords: Optional[str] = ""
    video_links: Optional[List[str]] = []
    other_links: Optional[List[str]] = []

class QueryExpansionRequest(BaseModel):
    keywords: str
    links: Optional[List[str]] = []

class ClusteredExpansionResponse(BaseModel):
    focus: List[str]
    secondary: List[str]
    semantic: List[str]

class BlogResponse(BaseModel):
    content: str
    expanded_queries: List[str]
    word_count: int
    seo_score: float
    clustered_expansions: Dict[str, List[str]]
    references: List[Dict]

class CompetitorRequest(BaseModel):
    keywords: Optional[str] = None
    domain: Optional[str] = None
    num_results: int = 5

class CompetitorItem(BaseModel):
    title: str
    link: str
    snippet: str
    score: float

class CompetitorResponse(BaseModel):
    query: str
    competitors: List[CompetitorItem]

class AdsKeywordRequest(BaseModel):
    keywords: List[str]

class AdsKeywordItem(BaseModel):
    keyword: str
    avg_monthly_searches: int
    competition: str

class AdsKeywordResponse(BaseModel):
    items: List[AdsKeywordItem]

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

@app.post("/expand-queries-clustered", response_model=ClusteredExpansionResponse)
async def expand_queries_clustered(request: QueryExpansionRequest):
    """Expand keywords and links, clustered into Focus, Secondary, and Semantic groups"""
    try:
        grouped = await query_expansion_service.expand_queries_clustered(
            focus_keywords=request.keywords,
            links=request.links or []
        )
        return grouped
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error expanding clustered queries: {str(e)}")

@app.post("/generate-blog", response_model=BlogResponse)
async def generate_blog(request: BlogRequest):
    """Generate blog content based on style and expanded queries"""
    try:
        # Validate blog style
        if request.blog_style not in ["classic", "professional"]:
            raise HTTPException(status_code=400, detail="Blog style must be 'classic' or 'professional'")
        
        # Expand queries using clustered Query Fan-Out
        all_keywords = f"{request.focus_keywords} {request.secondary_keywords}".strip()
        clustered = await query_expansion_service.expand_queries_clustered(
            focus_keywords=all_keywords,
            links=request.video_links + request.other_links
        )
        # Flatten for model usage while preserving emphasis order
        expanded_queries = (clustered.get('focus', []) +
                            clustered.get('secondary', []) +
                            clustered.get('semantic', []))[:15]

        # Optional: prioritize expansions using Ads metrics if available
        try:
            ads_items = google_ads_service.get_keyword_metrics([request.focus_keywords])
            score_map = {it['keyword'].lower(): it.get('avg_monthly_searches', 0) for it in ads_items}

            def sort_key(q: str) -> int:
                return score_map.get(q.lower(), 0)

            expanded_queries = sorted(expanded_queries, key=sort_key, reverse=True)
        except Exception:
            pass
        
        # Generate blog content with citations
        blog_content, references = await gemini_service.generate_blog_with_citations(
            style=request.blog_style,
            focus_keywords=request.focus_keywords,
            expanded_queries=expanded_queries,
            video_links=request.video_links,
            other_links=request.other_links
        )
        
        # Calculate metrics
        word_count = len(blog_content.split())
        seo_score = calculate_seo_score(blog_content, request.focus_keywords)
        
        # Log sentence-level reference usage for observability
        try:
            log_reference_usage(blog_content, references)
        except Exception:
            pass

        return BlogResponse(
            content=blog_content,
            expanded_queries=expanded_queries,
            word_count=word_count,
            seo_score=seo_score,
            clustered_expansions=clustered,
            references=references
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating blog: {str(e)}")

@app.post("/competitor-analysis", response_model=CompetitorResponse)
async def competitor_analysis(request: CompetitorRequest):
    """Return a list of competitor blogs using query fan-out for better discovery.

    - If domain provided: search site:domain
    - Else if keywords provided: use query fan-out to expand search terms
    """
    try:
        # Use query fan-out to expand competitor search terms
        if request.keywords:
            expanded_queries = await query_expansion_service.expand_queries(
                keywords=request.keywords,
                links=[]
            )
            # Use the most relevant expanded queries for competitor search
            search_queries = expanded_queries[:3]  # Top 3 expanded queries
        else:
            search_queries = [f"site:{request.domain} blog"] if request.domain else []
        
        if not search_queries:
            raise HTTPException(status_code=400, detail="Provide either 'domain' or 'keywords'")

        # Search for competitors using multiple expanded queries
        all_results = []
        for query in search_queries:
            results = await serper_service.search_web(query, num_results=request.num_results)
            all_results.extend(results)

        # Deduplicate by URL and limit results
        seen_urls = set()
        unique_results = []
        for result in all_results:
            url = result.get('link', '')
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_results.append(result)
                if len(unique_results) >= request.num_results:
                    break

        # Simple scoring: count keyword token hits in title+snippet
        def score_item(item: Dict) -> float:
            text = f"{item.get('title','')} {item.get('snippet','')}".lower()
            tokens = (request.keywords or request.domain or "").lower().split()
            hits = sum(text.count(tok) for tok in tokens if tok)
            return float(min(100, hits * 10))

        competitors: List[CompetitorItem] = []
        for it in unique_results:
            competitors.append(CompetitorItem(
                title=it.get("title", ""),
                link=it.get("link", ""),
                snippet=it.get("snippet", ""),
                score=score_item(it)
            ))

        return CompetitorResponse(query=f"Expanded from: {request.keywords or request.domain}", competitors=competitors)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing competitors: {str(e)}")

@app.post("/compare-with-competitors", response_model=Dict)
async def compare_with_competitors(request: Dict):
    """Compare our generated content with competitor blogs"""
    try:
        our_content = request.get('our_content', '')
        competitor_urls = request.get('competitor_urls', [])
        
        if not our_content or not competitor_urls:
            raise HTTPException(status_code=400, detail="Provide 'our_content' and 'competitor_urls'")

        # Get competitor content snippets
        competitor_analysis = []
        for url in competitor_urls[:3]:  # Limit to top 3 competitors
            try:
                # Search for the specific URL to get snippet
                results = await serper_service.search_web(f'"{url}"', num_results=1)
                if results:
                    comp_data = results[0]
                    competitor_analysis.append({
                        'url': url,
                        'title': comp_data.get('title', ''),
                        'snippet': comp_data.get('snippet', ''),
                        'relevance_score': 0  # Will be calculated
                    })
            except Exception as e:
                print(f"Error analyzing competitor {url}: {e}")
                continue

        # Simple comparison metrics
        our_word_count = len(our_content.split())
        our_headings = our_content.count('#') + our_content.count('##') + our_content.count('###')
        
        comparison = {
            'our_content': {
                'word_count': our_word_count,
                'heading_count': our_headings,
                'seo_score': calculate_seo_score(our_content, request.get('focus_keywords', ''))
            },
            'competitors': competitor_analysis,
            'insights': []
        }

        # Generate insights using Gemini
        try:
            insights_prompt = f"""
            Compare our blog content with competitor blogs and provide insights:
            
            Our content: {our_content[:500]}...
            
            Competitors:
            {chr(10).join([f"- {comp['title']}: {comp['snippet'][:200]}..." for comp in competitor_analysis])}
            
            Provide 3-5 actionable insights for improvement.
            """
            
            insights_response = await gemini_service.model.generate_content_async(insights_prompt)
            comparison['insights'] = insights_response.text.split('\n') if insights_response.text else []
        except Exception as e:
            comparison['insights'] = ["Unable to generate insights at this time."]

        return comparison
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error comparing with competitors: {str(e)}")

@app.post("/ads/keyword-metrics", response_model=AdsKeywordResponse)
async def get_ads_keyword_metrics(request: AdsKeywordRequest):
    """Return Google Ads keyword ideas/metrics for given seed keywords.

    Works in demo mode if API creds are not configured.
    """
    try:
        if not request.keywords:
            raise HTTPException(status_code=400, detail="Provide at least one keyword")
        results = google_ads_service.get_keyword_metrics(request.keywords)
        items = [AdsKeywordItem(**row) for row in results]
        return AdsKeywordResponse(items=items)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching Ads metrics: {str(e)}")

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

def _split_into_sentences(text: str) -> List[str]:
    """Lightweight sentence splitter for logging reference usage.
    Splits on ., !, ? while preserving basic structure.
    """
    cleaned = re.sub(r"\s+", " ", text).strip()
    tokens = re.split(r"(?<=[\.\!\?])\s+", cleaned)
    return [t.strip() for t in tokens if t.strip()]

def log_reference_usage(content: str, references: List[Dict]):
    """Log each referenced sentence with its source and timestamp if present.
    references schema: [{ref:int, type:str, source:str, timestamp:str, sentences:[int,...]}]
    """
    if not references or not content:
        return
    logger = logging.getLogger("reference_usage")
    logger.setLevel(logging.INFO)

    sentences = _split_into_sentences(content)

    for ref in references:
        ref_id = ref.get("ref")
        ref_type = ref.get("type", "article")
        source = ref.get("source", "")
        ts = ref.get("timestamp", "")
        idxs = ref.get("sentences", []) or []
        for idx in idxs:
            s_txt = sentences[idx - 1] if 1 <= idx <= len(sentences) else ""
            if ref_type == "video" and ts:
                logger.info(f"[ref:{ref_id}] video {source} @ {ts} — {s_txt}")
            else:
                logger.info(f"[ref:{ref_id}] article {source} — {s_txt}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
