"""
LinkedIn Automated Posting Agent
Main application integrating LangChain, MCP, and scheduling
"""
import asyncio
import os
import logging
from typing import Optional
from datetime import datetime
from dotenv import load_dotenv

from content_generator import LinkedInContentGenerator
from mcp_linkedin_client import LinkedInMCPClient
from scheduler import LinkedInPostScheduler
from topic_loader import TopicLoader

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('linkedin_agent.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class LinkedInAgent:
    """Main agent for automated LinkedIn posting"""
    
    def __init__(
        self,
        mcp_server_path: str,
        llm_provider: str = "anthropic",
        llm_model: str = "claude-sonnet-4-5-20250929",
        api_key: Optional[str] = None,
        post_style: str = "professional",
        timezone: str = "America/Phoenix"
    ):
        """
        Initialize LinkedIn Agent
        
        Args:
            mcp_server_path: Path to LinkedIn MCP server
            llm_provider: 'openai' or 'anthropic'
            llm_model: Model name
            api_key: API key for LLM
            post_style: Style of posts (professional, casual, technical)
            timezone: Timezone for scheduling
        """
        self.mcp_server_path = mcp_server_path
        
        # Initialize content generator
        self.content_generator = LinkedInContentGenerator(
            llm_provider=llm_provider,
            model=llm_model,
            api_key=api_key,
            style=post_style
        )
        
        # Initialize scheduler
        self.scheduler = LinkedInPostScheduler(timezone=timezone)
        
        # Initialize topic loader
        self.topic_loader = TopicLoader()
        
        # Store configuration
        self.config = {
            "default_topic": os.getenv("DEFAULT_TOPIC", "AI and Machine Learning"),
            "max_post_length": int(os.getenv("MAX_POST_LENGTH", "3000")),
            "visibility": "PUBLIC"
        }
        
        logger.info("LinkedIn Agent initialized successfully")
        
    async def create_and_post(
        self,
        topic: str,
        context: Optional[str] = None,
        visibility: str = "PUBLIC"
    ) -> dict:
        """
        Generate content and post to LinkedIn
        
        Args:
            topic: Topic for the post
            context: Additional context
            visibility: Post visibility (PUBLIC, CONNECTIONS, LOGGED_IN)
            
        Returns:
            Result from LinkedIn API
        """
        try:
            logger.info(f"Starting post creation for topic: {topic}")
            
            # Generate content using LangChain agent
            logger.info("Generating content with LangChain agent...")
            content = await self.content_generator.generate_post(topic, context)
            
            # Validate content length
             # Start scheduled posting
            if len(content) > self.config["max_post_length"]:
                logger.warning(f"Content too long ({len(content)} chars), truncating...")
                content = content[:self.config["max_post_length"]] + "..."
                
            logger.info(f"Content generated ({len(content)} characters)")
            logger.info(f"Content preview: {content[:100]}...")
            
            # Post to LinkedIn via MCP
            logger.info("Connecting to LinkedIn via MCP...")
            async with LinkedInMCPClient(self.mcp_server_path) as linkedin_client:
                result = await linkedin_client.create_post(
                    content=content,
                    visibility=visibility
                )
                
            logger.info(f"Post published successfully! Result: {result}")
            
            return {
                "success": True,
                "content": content,
                "result": result,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to create and post: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
            
    async def scheduled_post_job(self):
        """Job function for scheduled posts"""
        logger.info("=" * 60)
        logger.info("Executing scheduled LinkedIn post")
        logger.info("=" * 60)
        
        # Get topic for today from topic loader
        topic_config = self.topic_loader.get_topic_for_today()
        
        # logger.info(f"Today's topic: {topic_config['topic']}")
        # logger.info(f"Style: {topic_config['style']}")
        
        # Temporarily override style for this post
        original_style = self.content_generator.style
        self.content_generator.style = topic_config.get('style', 'professional')
        
        try:
            result = await self.create_and_post(
                topic=topic_config['topic'],
                context=topic_config.get('context', '')
            )
            
            if result["success"]:
                logger.info("Scheduled post completed successfully")
            else:
                logger.error(f"Scheduled post failed: {result.get('error')}")
        finally:
            # Restore original style
            self.content_generator.style = original_style
            
    def schedule_daily_post(self, hour: int, minute: int = 0):
        """
        Schedule a daily post
        
        Args:
            hour: Hour to post (0-23)
            minute: Minute to post (0-59)
        """
        self.scheduler.add_daily_post_job(
            job_func=self.scheduled_post_job,
            hour=hour,
            minute=minute
        )
        
        logger.info(f"Daily post scheduled at {hour:02d}:{minute:02d}")
        
    def start(self):
        """Start the agent and scheduler"""
        logger.info("Starting LinkedIn Agent...")
        self.scheduler.start()
        
        # Log scheduled jobs
        jobs = self.scheduler.list_jobs()
        if jobs:
            logger.info(f"Active scheduled jobs: {len(jobs)}")
            for job in jobs:
                logger.info(f"  - {job['id']}: Next run at {job['next_run']}")
        else:
            logger.warning("No jobs scheduled")
            
    def stop(self):
        """Stop the agent and scheduler"""
        logger.info("Stopping LinkedIn Agent...")
        self.scheduler.stop()
        

async def main():
    """Main entry point"""
    # Load environment variables
    load_dotenv()
    
    # Get configuration from environment
    mcp_server_path = os.getenv("MCP_SERVER_PATH")
    if not mcp_server_path:
        raise ValueError("MCP_SERVER_PATH not set in .env file")
        
    # Determine LLM provider and get API key
    llm_provider = "anthropic"  # or "openai"
    api_key = os.getenv("ANTHROPIC_API_KEY") or os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        raise ValueError("No API key found. Set ANTHROPIC_API_KEY or OPENAI_API_KEY")
        
    # Get scheduling configuration
    post_time = os.getenv("POST_TIME", "09:00")
    hour, minute = map(int, post_time.split(":"))
    
    post_style = os.getenv("POST_STYLE", "professional")
    timezone = os.getenv("POST_TIMEZONE", "America/Phoenix")
    
    # Initialize agent
    agent = LinkedInAgent(
        mcp_server_path=mcp_server_path,
        llm_provider=llm_provider,
        llm_model="claude-sonnet-4-5-20250929",
        api_key=api_key,
        post_style=post_style,
        timezone=timezone
    )
    
    # Schedule daily post
    agent.schedule_daily_post(hour=hour, minute=minute)
    
    # Start the agent
    agent.start()
    
    logger.info("LinkedIn Agent is running. Press Ctrl+C to stop.")
    
    # Keep running
    try:
        while True:
            await asyncio.sleep(60)
    except KeyboardInterrupt:
        logger.info("\nReceived interrupt signal")
        agent.stop()
        logger.info("LinkedIn Agent stopped")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
