"""
Topic Loader
Manages topic configuration and rotation from YAML file
"""
import yaml
from typing import Dict, Optional, List
from datetime import datetime
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class TopicLoader:
    """Load and manage topics from configuration file"""
    
    def __init__(self, config_path: str = "topics.yaml"):
        """
        Initialize topic loader
        
        Args:
            config_path: Path to topics configuration file
        """
        self.config_path = Path(config_path)
        self.topics = {}
        self.custom_topics = []
        self.special_topics = []
        
        self.load_topics()
        
    def load_topics(self):
        """Load topics from YAML file"""
        try:
            if not self.config_path.exists():
                logger.warning(f"Topics file not found: {self.config_path}")
                self._create_default_config()
                
            with open(self.config_path, 'r') as f:
                config = yaml.safe_load(f)
                
            self.topics = config.get('topics', {})
            self.custom_topics = config.get('custom_topics', [])
            self.special_topics = config.get('special_topics', [])
            
            logger.info(
                f"Loaded topics: {len(self.topics)} daily, "
                f"{len(self.custom_topics)} custom, "
                f"{len(self.special_topics)} special"
            )
            
        except Exception as e:
            logger.error(f"Failed to load topics: {e}")
            self.topics = {}
            
    def _create_default_config(self):
        """Create default topics configuration"""
        default_config = {
            'topics': {
                'monday': {
                    'topic': 'System Design and Architecture',
                    'context': 'Focus on scalable patterns and best practices',
                    'style': 'technical'
                },
                'tuesday': {
                    'topic': 'AI and Machine Learning',
                    'context': 'Practical applications and emerging technologies',
                    'style': 'professional'
                },
                'wednesday': {
                    'topic': 'Full Stack Development',
                    'context': 'Modern frameworks and development practices',
                    'style': 'technical'
                },
                'thursday': {
                    'topic': 'Automation and DevOps',
                    'context': 'Workflow optimization and CI/CD',
                    'style': 'professional'
                },
                'friday': {
                    'topic': 'Career Development',
                    'context': 'Learning strategies and professional growth',
                    'style': 'casual'
                }
            },
            'custom_topics': [],
            'special_topics': []
        }
        
        with open(self.config_path, 'w') as f:
            yaml.dump(default_config, f, default_flow_style=False)
            
        logger.info(f"Created default topics configuration: {self.config_path}")
        
    def get_topic_for_today(self) -> Dict[str, str]:
        """
        Get topic for today based on day of week
        
        Returns:
            Dict with topic, context, and style
        """
        # Check for special topic first
        today = datetime.now().strftime("%Y-%m-%d")
        for special in self.special_topics:
            if special.get('schedule') == today:
                logger.info(f"Using special topic for {today}")
                return {
                    'topic': special['topic'],
                    'context': special.get('context', ''),
                    'style': special.get('style', 'professional')
                }
                
        # Get day of week
        day_name = datetime.now().strftime("%A").lower()
        
        if day_name in self.topics:
            topic_config = self.topics[day_name]
            logger.info(f"Using {day_name} topic: {topic_config['topic']}")
            return topic_config
        else:
            # Fallback to Saturday/Sunday or default
            if self.custom_topics:
                import random
                topic_config = random.choice(self.custom_topics)
                logger.info(f"Using random custom topic: {topic_config['topic']}")
                return topic_config
            else:
                logger.warning("No topic configured, using default")
                return {
                    'topic': 'Technology Insights',
                    'context': 'Share valuable insights from recent learnings',
                    'style': 'professional'
                }
                
    def get_topic_by_day(self, day_name: str) -> Optional[Dict[str, str]]:
        """
        Get topic for a specific day
        
        Args:
            day_name: Day name (e.g., 'monday', 'tuesday')
            
        Returns:
            Topic configuration or None
        """
        return self.topics.get(day_name.lower())
        
    def get_custom_topics(self) -> List[Dict[str, str]]:
        """Get all custom topics"""
        return self.custom_topics
        
    def add_custom_topic(
        self,
        topic: str,
        context: str = "",
        style: str = "professional"
    ):
        """Add a new custom topic"""
        new_topic = {
            'topic': topic,
            'context': context,
            'style': style
        }
        self.custom_topics.append(new_topic)
        self._save_config()
        logger.info(f"Added custom topic: {topic}")
        
    def add_special_topic(
        self,
        topic: str,
        schedule: str,
        context: str = "",
        style: str = "professional"
    ):
        """
        Add a special topic for a specific date
        
        Args:
            topic: Topic text
            schedule: Date in YYYY-MM-DD format
            context: Additional context
            style: Post style
        """
        new_topic = {
            'topic': topic,
            'context': context,
            'style': style,
            'schedule': schedule
        }
        self.special_topics.append(new_topic)
        self._save_config()
        logger.info(f"Added special topic for {schedule}: {topic}")
        
    def _save_config(self):
        """Save current configuration to file"""
        config = {
            'topics': self.topics,
            'custom_topics': self.custom_topics,
            'special_topics': self.special_topics
        }
        
        with open(self.config_path, 'w') as f:
            yaml.dump(config, f, default_flow_style=False)
            
        logger.info("Topics configuration saved")
        
    def get_next_week_schedule(self) -> Dict[str, str]:
        """Get posting schedule for the next week"""
        from datetime import timedelta
        
        schedule = {}
        today = datetime.now()
        
        for i in range(7):
            date = today + timedelta(days=i)
            day_name = date.strftime("%A").lower()
            date_str = date.strftime("%Y-%m-%d")
            
            # Check for special topic
            special_topic = None
            for special in self.special_topics:
                if special.get('schedule') == date_str:
                    special_topic = special['topic']
                    break
                    
            if special_topic:
                schedule[date_str] = special_topic
            elif day_name in self.topics:
                schedule[date_str] = self.topics[day_name]['topic']
            else:
                schedule[date_str] = "Custom topic (weekend)"
                
        return schedule


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Load topics
    loader = TopicLoader()
    
    # Get today's topic
    today_topic = loader.get_topic_for_today()
    print("\n📅 Today's Topic:")
    print(f"  Topic: {today_topic['topic']}")
    print(f"  Context: {today_topic['context']}")
    print(f"  Style: {today_topic['style']}")
    
    # Get next week schedule
    print("\n📆 Next Week Schedule:")
    schedule = loader.get_next_week_schedule()
    for date, topic in schedule.items():
        print(f"  {date}: {topic}")
        
    # Add a custom topic
    loader.add_custom_topic(
        topic="WebSocket Streaming with LLMs",
        context="Real-time AI applications",
        style="technical"
    )
