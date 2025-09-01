import re
import requests
from typing import List, Dict, Set
from urllib.parse import urlparse
import os
from dotenv import load_dotenv

load_dotenv()

class QueryExpansionService:
    def __init__(self):
        """Initialize Query Fan-Out service"""
        self.serper_key = os.getenv("SERPER_API_KEY")
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    async def expand_queries(self, keywords: str, links: List[str] = None) -> List[str]:
        """
        Expand keywords and links using Query Fan-Out technique
        
        Args:
            keywords: Main keywords to expand
            links: Optional list of links to analyze
        
        Returns:
            List of expanded queries and topics
        """
        expanded_queries = set()
        
        # Add original keywords
        expanded_queries.add(keywords.strip())
        
        # Expand keywords semantically
        keyword_expansions = await self._expand_keywords(keywords)
        expanded_queries.update(keyword_expansions)
        
        # Analyze and expand links if provided
        if links:
            link_expansions = await self._analyze_links(links)
            expanded_queries.update(link_expansions)
        
        # Generate related topics
        related_topics = await self._generate_related_topics(keywords)
        expanded_queries.update(related_topics)
        
        # Filter and clean queries
        cleaned_queries = self._clean_queries(expanded_queries)
        
        return list(cleaned_queries)[:15]  # Limit to 15 most relevant queries

    async def _expand_keywords(self, keywords: str) -> Set[str]:
        """Expand keywords using semantic variations and synonyms"""
        expanded = set()
        
        # Split keywords into individual terms
        terms = keywords.lower().split()
        
        # Generate variations
        for term in terms:
            if len(term) > 2:  # Only expand meaningful terms
                # Add singular/plural variations
                if term.endswith('s'):
                    expanded.add(term[:-1])
                else:
                    expanded.add(term + 's')
                
                # Add common prefixes/suffixes
                prefixes = ['best', 'top', 'ultimate', 'complete', 'essential']
                suffixes = ['guide', 'tips', 'strategies', 'methods', 'approaches']
                
                for prefix in prefixes:
                    expanded.add(f"{prefix} {term}")
                
                for suffix in suffixes:
                    expanded.add(f"{term} {suffix}")
        
        # Add the original keywords
        expanded.add(keywords)
        
        return expanded

    async def _analyze_links(self, links: List[str]) -> Set[str]:
        """Analyze links to extract additional topics and keywords"""
        expanded = set()
        
        for link in links:
            try:
                if self._is_youtube_link(link):
                    youtube_topics = await self._extract_youtube_topics(link)
                    expanded.update(youtube_topics)
                else:
                    web_topics = await self._extract_web_topics(link)
                    expanded.update(web_topics)
            except Exception as e:
                print(f"Error analyzing link {link}: {e}")
                continue
        
        return expanded

    def _is_youtube_link(self, url: str) -> bool:
        """Check if the link is a YouTube video"""
        parsed = urlparse(url)
        return 'youtube.com' in parsed.netloc or 'youtu.be' in parsed.netloc

    async def _extract_youtube_topics(self, url: str) -> Set[str]:
        """Extract topics from YouTube video URL"""
        topics = set()
        
        try:
            # Extract video ID
            video_id = self._extract_youtube_video_id(url)
            if not video_id:
                return topics
            
            # Use Serper API to get video information if available
            if self.serper_key:
                serper_results = await self._search_serper(f"youtube video {video_id}")
                if serper_results:
                    topics.update(self._extract_topics_from_serper(serper_results))
            
            # Fallback: generate topics based on URL
            topics.add("video content analysis")
            topics.add("multimedia content")
            topics.add("visual learning")
            
        except Exception as e:
            print(f"Error extracting YouTube topics: {e}")
        
        return topics

    def _extract_youtube_video_id(self, url: str) -> str:
        """Extract YouTube video ID from various URL formats"""
        patterns = [
            r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([^&\n?#]+)',
            r'youtube\.com/v/([^&\n?#]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        return ""

    async def _extract_web_topics(self, url: str) -> Set[str]:
        """Extract topics from web articles and websites"""
        topics = set()
        
        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                # Extract title and meta description
                content = response.text.lower()
                
                # Look for common topic indicators
                topic_indicators = [
                    'how to', 'what is', 'why', 'when', 'where', 'tips', 'guide',
                    'strategies', 'methods', 'benefits', 'advantages', 'challenges'
                ]
                
                for indicator in topic_indicators:
                    if indicator in content:
                        topics.add(indicator)
                
                # Add general web content topics
                topics.add("web content analysis")
                topics.add("online resources")
                topics.add("digital content")
                
        except Exception as e:
            print(f"Error extracting web topics: {e}")
        
        return topics

    async def _search_serper(self, query: str) -> Dict:
        """Search using Serper API for additional context"""
        if not self.serper_key:
            return {}
        
        try:
            headers = {
                'X-API-KEY': self.serper_key,
                'Content-Type': 'application/json'
            }
            
            payload = {
                'q': query,
                'num': 5
            }
            
            response = requests.post(
                'https://google.serper.dev/search',
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {}
                
        except Exception as e:
            print(f"Error with Serper search: {e}")
            return {}

    def _extract_topics_from_serper(self, serper_results: Dict) -> Set[str]:
        """Extract topics from Serper API search results"""
        topics = set()
        
        try:
            if 'organic' in serper_results:
                for result in serper_results['organic']:
                    if 'title' in result:
                        title = result['title'].lower()
                        # Extract key phrases from titles
                        phrases = title.split(' - ')
                        topics.update(phrases)
                        
                        # Extract common words
                        words = title.split()
                        for word in words:
                            if len(word) > 4 and word.lower() not in ['about', 'with', 'from', 'this', 'that']:
                                topics.add(word)
        except Exception as e:
            print(f"Error extracting topics from Serper results: {e}")
        
        return topics

    async def _generate_related_topics(self, keywords: str) -> Set[str]:
        """Generate related topics based on keyword analysis"""
        topics = set()
        
        # Common topic categories
        categories = {
            'technology': ['AI', 'machine learning', 'automation', 'digital transformation'],
            'business': ['strategy', 'growth', 'marketing', 'leadership', 'innovation'],
            'health': ['wellness', 'fitness', 'nutrition', 'mental health'],
            'education': ['learning', 'skills', 'training', 'development'],
            'lifestyle': ['productivity', 'work-life balance', 'personal growth'],
            'finance': ['investment', 'savings', 'budgeting', 'financial planning']
        }
        
        # Add relevant categories based on keywords
        keywords_lower = keywords.lower()
        for category, related in categories.items():
            if any(word in keywords_lower for word in related):
                topics.update(related)
        
        # Add industry-specific topics
        industry_topics = [
            'trends', 'best practices', 'case studies', 'expert insights',
            'industry analysis', 'market research', 'competitive analysis'
        ]
        topics.update(industry_topics)
        
        return topics

    def _clean_queries(self, queries: Set[str]) -> List[str]:
        """Clean and filter expanded queries"""
        cleaned = []
        
        for query in queries:
            if query and len(query.strip()) > 2:
                # Remove duplicates and very similar queries
                query_clean = query.strip().lower()
                if not any(self._is_similar(query_clean, existing) for existing in cleaned):
                    cleaned.append(query.strip())
        
        # Sort by relevance (shorter queries first, then alphabetically)
        cleaned.sort(key=lambda x: (len(x), x.lower()))
        
        return cleaned

    def _is_similar(self, query1: str, query2: str) -> bool:
        """Check if two queries are very similar"""
        words1 = set(query1.split())
        words2 = set(query2.split())
        
        if not words1 or not words2:
            return False
        
        # Calculate Jaccard similarity
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        similarity = intersection / union if union > 0 else 0
        return similarity > 0.7  # 70% similarity threshold
