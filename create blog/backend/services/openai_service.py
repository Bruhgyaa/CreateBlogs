import os
import logging
import google.generativeai as genai
from typing import List, Optional
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self):
        """Initialize Gemini service with API key"""
        self.api_key = os.getenv("GEMINI_API_KEY")
        logger.debug(f"GEMINI_API_KEY loaded: {self.api_key}")
        self.model_name = os.getenv("MODEL", "gemini-1.5-flash")
        
        if not self.api_key:
            logger.error("GEMINI_API_KEY not found in environment variables")
            raise ValueError("GEMINI_API_KEY is required")
        
        try:
            # Configure Gemini
            logger.info(f"Configuring Gemini with model: {self.model_name}")
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.model_name)
            logger.info("Gemini service initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini: {str(e)}", exc_info=True)
            raise

    async def generate_blog(
        self,
        style: str,
        focus_keywords: str,
        expanded_queries: List[str],
        video_links: Optional[List[str]] = None,
        other_links: Optional[List[str]] = None
    ) -> str:
        """Generate blog content using Google Gemini"""
        logger.info(f"Generating blog with style: {style}")
        logger.debug(f"Keywords: {focus_keywords}")
        logger.debug(f"Expanded queries: {expanded_queries}")
        
        try:
            prompt = self._build_classic_prompt(focus_keywords, expanded_queries, video_links, other_links) \
                    if style == "classic" else \
                    self._build_professional_prompt(focus_keywords, expanded_queries, video_links, other_links)
            
            logger.debug("Sending prompt to Gemini")
            response = await self.model.generate_content_async(prompt)
            
            if response.text:
                logger.info("Successfully generated blog content")
                return response.text
            else:
                logger.error("Received empty response from Gemini")
                return ""
                
        except Exception as e:
            logger.error(f"Error generating blog content: {str(e)}", exc_info=True)
            raise

    def _build_classic_prompt(
        self,
        focus_keywords: str,
        expanded_queries: List[str],
        video_links: Optional[List[str]] = None,
        other_links: Optional[List[str]] = None
    ) -> str:
        """Build prompt for classic (casual, storytelling) blog style"""
        
        prompt = f"""
        Write a casual, engaging blog post about: {focus_keywords}
        
        Style: Casual, conversational, storytelling format. Use "you" and "I" pronouns. Make it personal and relatable.
        
        Use these expanded topics and queries to add depth and context:
        {', '.join(expanded_queries)}
        
        Structure:
        - Start with an engaging hook or personal story
        - Use conversational headings (not too formal)
        - Include personal anecdotes or examples
        - End with a call-to-action that feels natural
        
        Format the output with:
        - # Main Title
        - ## Subheadings
        - Bullet points where appropriate
        - Bold text for emphasis
        
        Additional context from links:
        """
        
        if video_links:
            prompt += f"\nVideo resources: {', '.join(video_links)}"
        
        if other_links:
            prompt += f"\nArticle references: {', '.join(other_links)}"
        
        prompt += "\n\nMake the content 800-1200 words, engaging, and easy to read."
        
        return prompt

    def _build_professional_prompt(
        self,
        focus_keywords: str,
        expanded_queries: List[str],
        video_links: Optional[List[str]] = None,
        other_links: Optional[List[str]] = None
    ) -> str:
        """Build prompt for professional (formal, business-oriented) blog style"""
        
        prompt = f"""
        Write a professional, business-oriented blog post about: {focus_keywords}
        
        Style: Formal, authoritative, data-driven. Use third-person perspective. Include industry insights and professional analysis.
        
        Use these expanded topics and queries to add depth and context:
        {', '.join(expanded_queries)}
        
        Structure:
        - Start with a compelling business case or industry insight
        - Use professional, clear headings
        - Include data points, statistics, or industry trends
        - End with actionable business recommendations
        
        Format the output with:
        - # Main Title
        - ## Subheadings
        - Bullet points for key takeaways
        - Bold text for important concepts
        - Professional tone throughout
        
        Additional context from links:
        """
        
        if video_links:
            prompt += f"\nVideo resources: {', '.join(video_links)}"
        
        if other_links:
            prompt += f"\nArticle references: {', '.join(other_links)}"
        
        prompt += "\n\nMake the content 1000-1500 words, professional, and actionable for business readers."
        
        return prompt

    async def generate_title_suggestions(self, keywords: str, style: str) -> List[str]:
        """Generate title suggestions for the blog post"""
        try:
            style_desc = "casual and engaging" if style == "classic" else "professional and business-oriented"
            
            prompt = f"Generate 5 {style_desc} blog title suggestions for: {keywords}. Return only the titles, one per line."
            
            response = self.model.generate_content(prompt)
            
            if response.text:
                titles = response.text.strip().split('\n')
                return [title.strip() for title in titles if title.strip()]
            else:
                return [f"Blog about {keywords}"]
                
        except Exception as e:
            return [f"Blog about {keywords}"]
