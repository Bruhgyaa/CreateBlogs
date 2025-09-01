import os
import logging
import aiohttp
from typing import List, Dict, Optional
from dotenv import load_dotenv
import requests

load_dotenv()

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

class SerperService:
    def __init__(self):
        """Initialize Serper service"""
        self.api_key = os.getenv("SERPER_API_KEY")
        logger.debug(f"SERPER_API_KEY loaded: {self.api_key}")
        
        if not self.api_key:
            logger.error("SERPER_API_KEY not found in environment variables")
            raise ValueError("SERPER_API_KEY is required")
        
        self.base_url = "https://google.serper.dev/search"
        logger.info("SerperService initialized successfully")

    async def search_web(self, query: str, num_results: int = 10) -> List[Dict]:
        """Search the web using Serper API"""
        logger.info(f"Starting web search for query: {query}")
        
        if not self.api_key:
            logger.error("No API key available for search")
            return []
        
        try:
            headers = {
                "X-API-KEY": self.api_key,
                "Content-Type": "application/json"
            }
            payload = {
                "q": query,
                "num": num_results
            }
            
            logger.debug(f"Making API request to {self.base_url}")
            async with aiohttp.ClientSession() as session:
                async with session.post(self.base_url, headers=headers, json=payload) as response:
                    if response.status != 200:
                        logger.error(f"API request failed with status {response.status}")
                        return []
                    
                    data = await response.json()
                    logger.debug("Successfully received API response")
                    return self._parse_search_results(data)
                    
        except Exception as e:
            logger.error(f"Error during web search: {str(e)}", exc_info=True)
            return []

    def _parse_search_results(self, results: Dict) -> List[Dict]:
        """Parse and format search results"""
        logger.debug("Parsing search results")
        parsed_results = []
        
        try:
            organic_results = results.get("organic", [])
            logger.info(f"Found {len(organic_results)} organic results")
            
            for result in organic_results:
                parsed_results.append({
                    "title": result.get("title", ""),
                    "link": result.get("link", ""),
                    "snippet": result.get("snippet", "")
                })
            
            logger.debug("Successfully parsed search results")
            return parsed_results
            
        except Exception as e:
            logger.error(f"Error parsing search results: {str(e)}", exc_info=True)
            return []

    async def search_youtube(self, query: str, num_results: int = 5) -> List[Dict]:
        if not self.api_key:
            return []
        
        try:
            headers = {
                'X-API-KEY': self.api_key,
                'Content-Type': 'application/json'
            }
            
            payload = {
                'q': f"{query} site:youtube.com",
                'num': num_results
            }
            
            logger.debug(f"Making YouTube search API request to {self.base_url}")
            async with aiohttp.ClientSession() as session:
                async with session.post(self.base_url, headers=headers, json=payload) as response:
                    if response.status != 200:
                        logger.error(f"YouTube search API request failed with status {response.status}")
                        return []
                    
                    results = await response.json()
                    return self._parse_youtube_results(results)
                    
        except Exception as e:
            logger.error(f"Error with Serper YouTube search: {e}", exc_info=True)
            return []

    async def get_related_searches(self, query: str) -> List[str]:
        if not self.api_key:
            return []
        
        try:
            headers = {
                'X-API-KEY': self.api_key,
                'Content-Type': 'application/json'
            }
            
            payload = {
                'q': query,
                'num': 1
            }
            
            logger.debug("Making related searches API request")
            async with aiohttp.ClientSession() as session:
                async with session.post(self.base_url, headers=headers, json=payload) as response:
                    if response.status != 200:
                        logger.error(f"Related searches API request failed with status {response.status}")
                        return []
                    
                    results = await response.json()
                    return self._extract_related_searches(results)
                    
        except Exception as e:
            logger.error(f"Error getting related searches: {e}", exc_info=True)
            return []

    async def analyze_competitor_content(self, domain: str) -> Dict:
        """
        Analyze competitor content for insights
        
        Args:
            domain: Domain to analyze
        
        Returns:
            Analysis results
        """
        if not self.api_key:
            return {}
        
        try:
            headers = {
                'X-API-KEY': self.api_key,
                'Content-Type': 'application/json'
            }
            
            payload = {
                'q': f"site:{domain}",
                'num': 20
            }
            
            response = requests.post(self.base_url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            results = response.json()
            return self._analyze_competitor_data(results, domain)
            
        except Exception as e:
            logging.error(f"Error analyzing competitor content: {e}")
            return {}

    def _parse_youtube_results(self, results: Dict) -> List[Dict]:
        """Parse and format YouTube results"""
        parsed_results = []
        
        try:
            if 'organic' in results:
                for result in results['organic']:
                    if 'youtube.com' in result.get('link', ''):
                        parsed_result = {
                            'title': result.get('title', ''),
                            'link': result.get('link', ''),
                            'snippet': result.get('snippet', ''),
                            'position': result.get('position', 0)
                        }
                        parsed_results.append(parsed_result)
        except Exception as e:
            logging.error(f"Error parsing YouTube results: {e}")
        
        return parsed_results

    def _extract_related_searches(self, results: Dict) -> List[str]:
        """Extract related search suggestions"""
        related_searches = []
        
        try:
            if 'relatedSearches' in results:
                for item in results['relatedSearches']:
                    if 'query' in item:
                        related_searches.append(item['query'])
            
            # Also check for related questions
            if 'relatedQuestions' in results:
                for item in results['relatedQuestions']:
                    if 'question' in item:
                        related_searches.append(item['question'])
                        
        except Exception as e:
            logging.error(f"Error extracting related searches: {e}")
        
        return related_searches[:10]  # Limit to 10 suggestions

    def _analyze_competitor_data(self, results: Dict, domain: str) -> Dict:
        """Analyze competitor content data"""
        analysis = {
            'domain': domain,
            'total_results': 0,
            'content_types': {},
            'common_topics': [],
            'publishing_frequency': 'unknown'
        }
        
        try:
            if 'organic' in results:
                analysis['total_results'] = len(results['organic'])
                
                # Analyze content types and topics
                for result in results['organic']:
                    title = result.get('title', '').lower()
                    snippet = result.get('snippet', '').lower()
                    
                    # Detect content types
                    if any(word in title for word in ['blog', 'article', 'post']):
                        analysis['content_types']['blog'] = analysis['content_types'].get('blog', 0) + 1
                    elif any(word in title for word in ['guide', 'tutorial', 'how-to']):
                        analysis['content_types']['guide'] = analysis['content_types'].get('guide', 0) + 1
                    elif any(word in title for word in ['news', 'update', 'announcement']):
                        analysis['content_types']['news'] = analysis['content_types'].get('news', 0) + 1
                    
                    # Extract common topics
                    common_words = ['ai', 'technology', 'business', 'marketing', 'strategy', 'growth']
                    for word in common_words:
                        if word in title or word in snippet:
                            if word not in analysis['common_topics']:
                                analysis['common_topics'].append(word)
                                
        except Exception as e:
            logging.error(f"Error analyzing competitor data: {e}")
        
        return analysis

    async def get_trending_topics(self, category: str = "general") -> List[str]:
        """
        Get trending topics in a specific category
        
        Args:
            category: Topic category (general, technology, business, etc.)
        
        Returns:
            List of trending topics
        """
        if not self.api_key:
            return []
        
        try:
            headers = {
                'X-API-KEY': self.api_key,
                'Content-Type': 'application/json'
            }
            
            payload = {
                'q': f"trending {category} topics 2024",
                'num': 10
            }
            
            response = requests.post(self.base_url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            results = response.json()
            return self._extract_trending_topics(results)
            
        except Exception as e:
            logging.error(f"Error getting trending topics: {e}")
            return []

    def _extract_trending_topics(self, results: Dict) -> List[str]:
        """Extract trending topics from search results"""
        topics = []
        
        try:
            if 'organic' in results:
                for result in results['organic']:
                    title = result.get('title', '')
                    snippet = result.get('snippet', '')
                    
                    # Extract topic keywords
                    content = f"{title} {snippet}".lower()
                    
                    # Look for trending indicators
                    trending_indicators = [
                        'trending', 'popular', 'viral', 'hot', 'latest', 'new',
                        '2024', 'this year', 'current', 'emerging'
                    ]
                    
                    if any(indicator in content for indicator in trending_indicators):
                        # Extract the main topic
                        words = title.split()
                        for i, word in enumerate(words):
                            if word.lower() in trending_indicators and i + 1 < len(words):
                                topic = words[i + 1]
                                if len(topic) > 3 and topic.lower() not in ['in', 'on', 'at', 'the', 'and']:
                                    topics.append(topic)
                                    break
                                    
        except Exception as e:
            logging.error(f"Error extracting trending topics: {e}")
        
        return list(set(topics))[:10]  # Remove duplicates and limit to 10

    async def generate_blog_post(self, topic: str, keywords: List[str], tone: str = "informative") -> str:
        """
        Generate a blog post using the Serper API and OpenAI GPT model
        
        Args:
            topic: Blog post topic
            keywords: List of keywords to include
            tone: Tone of the blog post (informative, persuasive, etc.)
        
        Returns:
            Generated blog post content
        """
        if not self.api_key:
            return "API key not found."
        
        try:
            # Step 1: Get content outline from Serper API
            outline = await self.get_blog_outline(topic, keywords)
            logging.info(f"Outline received: {outline}")
            
            # Step 2: Generate blog post from outline using OpenAI GPT
            blog_post = await self.generate_content_from_outline(outline, tone)
            logging.info("Blog post generated successfully.")
            
            return blog_post
            
        except Exception as e:
            logging.error(f"Error generating blog: {e}")
            return "Error generating blog post."

    async def get_blog_outline(self, topic: str, keywords: List[str]) -> str:
        """
        Get blog post outline from Serper API
        
        Args:
            topic: Blog post topic
            keywords: List of keywords to include
        
        Returns:
            Blog post outline
        """
        # Implement outline generation logic using Serper API
        return "1. Introduction\n2. Main Point 1\n3. Main Point 2\n4. Conclusion"

    async def generate_content_from_outline(self, outline: str, tone: str) -> str:
        """
        Generate blog post content from outline using OpenAI GPT
        
        Args:
            outline: Blog post outline
            tone: Tone of the blog post (informative, persuasive, etc.)
        
        Returns:
            Generated blog post content
        """
        # Implement content generation logic using OpenAI GPT
        return "This is the generated content of the blog post."
