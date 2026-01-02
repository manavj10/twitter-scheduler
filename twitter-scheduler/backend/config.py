"""
Configuration loading and validation for Twitter scheduler
"""
import json
import os
from typing import Dict, Any, List, Optional
from jsonschema import validate, ValidationError as JsonValidationError
from posting_log import get_logger

logger = get_logger()


CONFIG_SCHEMA = {
    "type": "object",
    "properties": {
        "timezone": {"type": "string"},
        "posting_windows": {
            "type": "object",
            "properties": {
                "weekday": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "start": {"type": "string", "pattern": "^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$"},
                            "end": {"type": "string", "pattern": "^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$"}
                        },
                        "required": ["start", "end"]
                    }
                },
                "weekend": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "start": {"type": "string", "pattern": "^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$"},
                            "end": {"type": "string", "pattern": "^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$"}
                        },
                        "required": ["start", "end"]
                    }
                }
            },
            "required": ["weekday", "weekend"]
        },
        "thread_delay_seconds": {"type": "integer", "minimum": 0},
        "rate_limits": {
            "type": "object",
            "properties": {
                "max_tweets_per_hour": {"type": "integer", "minimum": 1},
                "max_tweets_per_day": {"type": "integer", "minimum": 1},
                "min_minutes_between_tweets": {"type": "integer", "minimum": 0}
            },
            "required": ["max_tweets_per_hour", "max_tweets_per_day", "min_minutes_between_tweets"]
        },
        "target_communities": {
            "type": "object",
            "properties": {
                "hashtags": {"type": "array", "items": {"type": "string"}},
                "max_hashtags_per_tweet": {"type": "integer", "minimum": 0}
            },
            "required": ["hashtags", "max_hashtags_per_tweet"]
        },
        "safety_rules": {
            "type": "object",
            "properties": {
                "avoid_duplicate_tweets": {"type": "boolean"},
                "check_similar_recent_tweets_hours": {"type": "integer", "minimum": 0},
                "dry_run_mode": {"type": "boolean"}
            },
            "required": ["avoid_duplicate_tweets", "check_similar_recent_tweets_hours", "dry_run_mode"]
        }
    },
    "required": ["timezone", "posting_windows", "thread_delay_seconds", "rate_limits", 
                 "target_communities", "safety_rules"]
}


class Config:
    """Configuration manager for Twitter scheduler"""
    
    def __init__(self, config_file: str = "posting_strategy.json"):
        self.config_file = config_file
        self.config: Dict[str, Any] = {}
        self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """Load and validate configuration from JSON file"""
        if not os.path.exists(self.config_file):
            logger.error(f"Config file not found: {self.config_file}")
            raise FileNotFoundError(f"Config file not found: {self.config_file}")
        
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
            
            # Validate against schema
            validate(instance=self.config, schema=CONFIG_SCHEMA)
            logger.info(f"Configuration loaded successfully from {self.config_file}")
            return self.config
            
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in config file: {e}")
            raise
        except JsonValidationError as e:
            logger.error(f"Config validation error: {e.message}")
            raise
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k, default)
            else:
                return default
        return value
    
    @property
    def timezone(self) -> str:
        """Get timezone setting"""
        return self.get('timezone', 'America/New_York')
    
    @property
    def thread_delay_seconds(self) -> int:
        """Get thread delay in seconds"""
        return self.get('thread_delay_seconds', 60)
    
    @property
    def max_tweets_per_hour(self) -> int:
        """Get max tweets per hour with 20% safety buffer"""
        max_limit = self.get('rate_limits.max_tweets_per_hour', 50)
        return int(max_limit * 0.8)  # 20% safety buffer
    
    @property
    def max_tweets_per_day(self) -> int:
        """Get max tweets per day with 20% safety buffer"""
        max_limit = self.get('rate_limits.max_tweets_per_day', 500)
        return int(max_limit * 0.8)  # 20% safety buffer
    
    @property
    def min_minutes_between_tweets(self) -> int:
        """Get minimum minutes between tweets"""
        return self.get('rate_limits.min_minutes_between_tweets', 1)
    
    @property
    def dry_run_mode(self) -> bool:
        """Check if running in dry run mode"""
        return self.get('safety_rules.dry_run_mode', False)
    
    @property
    def avoid_duplicate_tweets(self) -> bool:
        """Check if duplicate tweet avoidance is enabled"""
        return self.get('safety_rules.avoid_duplicate_tweets', True)
    
    @property
    def check_similar_recent_tweets_hours(self) -> int:
        """Get hours to check for similar recent tweets"""
        return self.get('safety_rules.check_similar_recent_tweets_hours', 24)
    
    @property
    def posting_windows(self) -> Dict[str, List[Dict[str, str]]]:
        """Get posting windows for weekday and weekend"""
        return self.get('posting_windows', {
            'weekday': [{'start': '09:00', 'end': '21:00'}],
            'weekend': [{'start': '10:00', 'end': '20:00'}]
        })
    
    @property
    def max_hashtags_per_tweet(self) -> int:
        """Get max hashtags per tweet"""
        return self.get('target_communities.max_hashtags_per_tweet', 5)
    
    @property
    def hashtags(self) -> List[str]:
        """Get list of hashtags"""
        return self.get('target_communities.hashtags', [])


def load_config(config_file: str = "posting_strategy.json") -> Config:
    """Load configuration from file"""
    return Config(config_file)
