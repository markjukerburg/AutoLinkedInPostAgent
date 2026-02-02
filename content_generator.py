"""
LinkedIn Content Generator
Simple, stable implementation for Python 3.10+ with latest packages
Uses direct LLM API calls - NO framework dependencies, NO version conflicts!
"""
from typing import Optional
import logging
from datetime import datetime

# Simple LLM imports - always work with latest versions
try:
    from anthropic import Anthropic, AsyncAnthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

try:
    from openai import OpenAI, AsyncOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

logger = logging.getLogger(__name__)


class LinkedInContentGenerator:
    """
    Generate LinkedIn posts using direct LLM API calls
    Works with Python 3.10, 3.11, 3.12, 3.13+ and ALL package versions!
    """
    
    def __init__(
        self,
        llm_provider: str = "openai",
        model: str = "gpt-4",
        api_key: Optional[str] = None,
        style: str = "professional",
        temperature: float = 0.7
    ):
        """
        Initialize content generator
        
        Args:
            llm_provider: 'openai' or 'anthropic'
            model: Model name (e.g., 'gpt-4', 'claude-3-5-sonnet-20240620')
            api_key: API key for the LLM
            style: Post style (professional, casual, technical)
            temperature: Creativity level (0.0 to 1.0)
        """
        self.llm_provider = llm_provider.lower()
        self.model = model
        self.api_key = api_key
        self.style = style
        self.temperature = temperature
        
        # Initialize client
        if self.llm_provider == "anthropic":
            if not ANTHROPIC_AVAILABLE:
                raise ImportError("anthropic package not installed. Run: pip install anthropic")
            self.client = Anthropic(api_key=api_key)
            self.async_client = AsyncAnthropic(api_key=api_key)
        elif self.llm_provider == "openai":
            if not OPENAI_AVAILABLE:
                raise ImportError("openai package not installed. Run: pip install openai")
            self.client = OpenAI(api_key=api_key)
            self.async_client = AsyncOpenAI(api_key=api_key)
        else:
            raise ValueError(f"Unsupported provider: {llm_provider}. Use 'openai' or 'anthropic'")
    
    def _get_style_guidelines(self) -> str:
        """Get style-specific guidelines"""
        guidelines = {
            "professional": """
            - Use professional, authoritative tone
            - Start with a compelling hook or insight
            - Include actionable takeaways
            - Keep paragraphs short (2-3 sentences each)
            - End with a thought-provoking question or call-to-action
            - Avoid excessive emojis
            """,
            "casual": """
            - Use conversational, friendly tone
            - Share personal experiences or anecdotes when relevant
            - Use emojis sparingly (1-2 max) to add warmth
            - Be authentic and relatable
            - Engage with storytelling
            - Keep it genuine and down-to-earth
            """,
            "technical": """
            - Use precise technical terminology
            - Include specific examples or technical details when relevant
            - Focus on implementation and best practices
            - Explain complex concepts clearly
            - Reference methodologies or standards
            - Maintain technical depth while being accessible
            """
        }
        return guidelines.get(self.style, guidelines["professional"])
    
    def _get_trending_hashtags(self, topic: str) -> str:
        """Get relevant hashtags based on topic"""
        hashtag_map = {
            "ai": "#ArtificialIntelligence #MachineLearning #AI #DeepLearning #GenAI",
            "ml": "#MachineLearning #DataScience #AI #MLOps #ML",
            "automation": "#Automation #RPA #DigitalTransformation #WorkflowAutomation #AI",
            "development": "#SoftwareDevelopment #Coding #Programming #DevOps #Tech",
            "data": "#DataScience #BigData #Analytics #DataEngineering #ML",
            "cloud": "#CloudComputing #AWS #Azure #DevOps #Cloud",
            "career": "#CareerDevelopment #ProfessionalGrowth #Learning #Career #Tech",
            "linkedin": "#LinkedIn #Networking #ProfessionalNetworking #CareerTips",
            "python": "#Python #Programming #Coding #Developer #Tech",
            "javascript": "#JavaScript #WebDev #Coding #Developer #Programming"
        }
        
        topic_lower = topic.lower()
        for key, tags in hashtag_map.items():
            if key in topic_lower:
                return tags
        
        return "#Technology #Innovation #ProfessionalDevelopment #Tech #Learning"
    
    def _create_prompt(self, topic: str, context: Optional[str] = None) -> str:
        """Create the prompt for content generation"""
        
        current_date = datetime.now().strftime('%B %d, %Y')
        suggested_hashtags = self._get_trending_hashtags(topic)
        
        prompt = f"""Create an engaging LinkedIn post about: {topic}

Style: {self.style}

Style Guidelines:
{self._get_style_guidelines()}

{f'Additional Context: {context}' if context else ''}

Current Date: {current_date}

Requirements:
1. Start with a compelling hook (first line is crucial - shows before "see more")
2. Provide valuable insights and actionable information
3. Length: 150-300 words for optimal engagement
4. Use line breaks between ideas for readability (every 2-3 sentences)
5. Be authentic and conversational
6. Include relevant hashtags at the end (suggested: {suggested_hashtags})
7. End with engagement: question, call-to-action, or thought-provoker

Best Practices:
- Focus on providing genuine value to readers
- Avoid overly promotional language
- Be specific and concrete with examples
- Make it relatable and human

Generate the complete LinkedIn post now:"""
        
        return prompt
    
    async def generate_post(
        self,
        topic: str,
        context: Optional[str] = None
    ) -> str:
        """
        Generate a LinkedIn post (async version)
        
        Args:
            topic: Main topic for the post
            context: Additional context or specific points to cover
            
        Returns:
            Generated LinkedIn post content
        """
        try:
            prompt = self._create_prompt(topic, context)
            
            if self.llm_provider == "anthropic":
                response = await self.async_client.messages.create(
                    model=self.model,
                    max_tokens=1024,
                    temperature=self.temperature,
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
                content = response.content[0].text
                
            elif self.llm_provider == "openai":
                response = await self.async_client.chat.completions.create(
                    model=self.model,
                    temperature=self.temperature,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert LinkedIn content creator who writes engaging, valuable posts."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
                content = response.choices[0].message.content
            
            else:
                raise ValueError(f"Unsupported provider: {self.llm_provider}")
            
            logger.info(f"Generated post successfully for topic: {topic}")
            return content.strip()
            
        except Exception as e:
            logger.error(f"Failed to generate post: {e}", exc_info=True)
            raise
    
    def generate_post_sync(
        self,
        topic: str,
        context: Optional[str] = None
    ) -> str:
        """
        Generate a LinkedIn post (synchronous version)
        
        Args:
            topic: Main topic for the post
            context: Additional context or specific points to cover
            
        Returns:
            Generated LinkedIn post content
        """
        try:
            prompt = self._create_prompt(topic, context)
            
            if self.llm_provider == "anthropic":
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=1024,
                    temperature=self.temperature,
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
                content = response.content[0].text
                
            elif self.llm_provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.model,
                    temperature=self.temperature,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert LinkedIn content creator who writes engaging, valuable posts."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
                content = response.choices[0].message.content
            
            else:
                raise ValueError(f"Unsupported provider: {self.llm_provider}")
            
            logger.info(f"Generated post successfully for topic: {topic}")
            return content.strip()
            
        except Exception as e:
            logger.error(f"Failed to generate post: {e}", exc_info=True)
            raise


# Example usage
async def example_usage_async():
    """Example of async usage"""
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    logging.basicConfig(level=logging.INFO)
    
    # With Anthropic
    generator = LinkedInContentGenerator(
        llm_provider="anthropic",
        model="claude-3-5-sonnet-20240620",
        api_key=os.getenv("ANTHROPIC_API_KEY"),
        style="professional"
    )
    
    post = await generator.generate_post(
        topic="AI automation trends in 2025",
        context="Focus on practical applications and real-world impact"
    )
    
    print("\n" + "="*60)
    print("Generated LinkedIn Post:")
    print("="*60)
    print(post)
    print("="*60)


def example_usage_sync():
    """Example of sync usage"""
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    logging.basicConfig(level=logging.INFO)
    
    # With OpenAI
    generator = LinkedInContentGenerator(
        llm_provider="openai",
        model="gpt-4",
        api_key=os.getenv("OPENAI_API_KEY"),
        style="casual"
    )
    
    post = generator.generate_post_sync(
        topic="Building AI agents",
        context="Share practical tips and lessons learned"
    )
    
    print("\n" + "="*60)
    print("Generated LinkedIn Post:")
    print("="*60)
    print(post)
    print("="*60)


if __name__ == "__main__":
    import asyncio
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "sync":
        example_usage_sync()
    else:
        asyncio.run(example_usage_async())
