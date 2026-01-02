"""
Validation for CSV and configuration
"""
import re
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple
import pandas as pd
from posting_log import get_logger
from config import Config

logger = get_logger()


class ValidationResult:
    """Result of validation operation"""
    
    def __init__(self):
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.info: List[str] = []
    
    def add_error(self, message: str):
        """Add an error message"""
        self.errors.append(message)
        logger.error(f"Validation error: {message}")
    
    def add_warning(self, message: str):
        """Add a warning message"""
        self.warnings.append(message)
        logger.warning(f"Validation warning: {message}")
    
    def add_info(self, message: str):
        """Add an info message"""
        self.info.append(message)
        logger.info(f"Validation info: {message}")
    
    def is_valid(self) -> bool:
        """Check if validation passed (no errors)"""
        return len(self.errors) == 0
    
    def get_report(self) -> str:
        """Get formatted validation report"""
        report = ["=== Validation Report ===\n"]
        
        if self.errors:
            report.append(f"❌ ERRORS ({len(self.errors)}):")
            for error in self.errors:
                report.append(f"  - {error}")
            report.append("")
        
        if self.warnings:
            report.append(f"⚠️  WARNINGS ({len(self.warnings)}):")
            for warning in self.warnings:
                report.append(f"  - {warning}")
            report.append("")
        
        if self.info:
            report.append(f"ℹ️  INFO ({len(self.info)}):")
            for info in self.info:
                report.append(f"  - {info}")
            report.append("")
        
        if self.is_valid():
            report.append("✅ Validation passed!")
        else:
            report.append("❌ Validation failed! Please fix the errors above.")
        
        return "\n".join(report)


def validate_date_format(date_str: str) -> bool:
    """Validate date format (YYYY-MM-DD)"""
    try:
        datetime.strptime(str(date_str), "%Y-%m-%d")
        return True
    except:
        return False


def validate_time_format(time_str: str) -> bool:
    """Validate time format (HH:MM)"""
    try:
        datetime.strptime(str(time_str), "%H:%M")
        return True
    except:
        return False


def validate_url(url: str, timeout: int = 5) -> bool:
    """Validate that a URL is accessible"""
    if not url or url.strip() == "":
        return True  # Empty URLs are okay
    
    try:
        response = requests.head(url, timeout=timeout, allow_redirects=True)
        return response.status_code == 200
    except:
        return False


def validate_tweet_text_length(text: str, max_length: int = 280) -> Tuple[bool, int]:
    """Validate tweet text length"""
    length = len(str(text))
    return length <= max_length, length


def validate_tweets(df: pd.DataFrame, config: Config) -> ValidationResult:
    """Validate tweets in DataFrame"""
    result = ValidationResult()
    
    result.add_info(f"Validating {len(df)} tweets...")
    
    # Check for required columns
    required_columns = ['tweet_id', 'tweet_text', 'scheduled_date', 'scheduled_time', 
                       'tweet_type', 'thread_position', 'thread_id', 'status']
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        result.add_error(f"Missing required columns: {', '.join(missing_columns)}")
        return result
    
    # Track duplicate texts
    seen_texts = {}
    thread_groups = {}
    
    for idx, row in df.iterrows():
        tweet_id = str(row['tweet_id'])
        tweet_text = str(row['tweet_text'])
        scheduled_date = str(row['scheduled_date'])
        scheduled_time = str(row['scheduled_time'])
        tweet_type = str(row['tweet_type'])
        thread_position = str(row.get('thread_position', ''))
        thread_id = str(row.get('thread_id', ''))
        media_url = str(row.get('media_url', ''))
        status = str(row.get('status', 'pending')).lower()
        
        # Skip already posted tweets
        if status in ['posted', 'duplicate', 'skipped']:
            continue
        
        # Validate date format
        if not validate_date_format(scheduled_date):
            result.add_error(f"Tweet {tweet_id}: Invalid date format '{scheduled_date}'. Expected YYYY-MM-DD")
        
        # Validate time format
        if not validate_time_format(scheduled_time):
            result.add_error(f"Tweet {tweet_id}: Invalid time format '{scheduled_time}'. Expected HH:MM")
        
        # Check if scheduled time is in the past
        try:
            scheduled_datetime = datetime.strptime(f"{scheduled_date} {scheduled_time}", "%Y-%m-%d %H:%M")
            if scheduled_datetime < datetime.now():
                result.add_warning(f"Tweet {tweet_id}: Scheduled time is in the past ({scheduled_datetime})")
        except:
            pass
        
        # Validate tweet text length
        is_valid_length, length = validate_tweet_text_length(tweet_text)
        if not is_valid_length:
            result.add_error(f"Tweet {tweet_id}: Text too long ({length} chars, max 280)")
        elif length > 260:
            result.add_warning(f"Tweet {tweet_id}: Text is close to limit ({length}/280 chars)")
        
        # Check for empty tweet text
        if not tweet_text or tweet_text.strip() == "":
            result.add_error(f"Tweet {tweet_id}: Empty tweet text")
        
        # Check for duplicate tweet text
        if tweet_text in seen_texts:
            result.add_warning(f"Tweet {tweet_id}: Duplicate text found (same as tweet {seen_texts[tweet_text]})")
        else:
            seen_texts[tweet_text] = tweet_id
        
        # Validate media URL if present
        if media_url and media_url.strip() != "":
            result.add_info(f"Tweet {tweet_id}: Checking media URL...")
            if not validate_url(media_url):
                result.add_warning(f"Tweet {tweet_id}: Media URL not accessible: {media_url}")
        
        # Track threads
        if tweet_type.lower() == 'thread' and thread_id and thread_id.strip() != "":
            if thread_id not in thread_groups:
                thread_groups[thread_id] = []
            try:
                pos = int(thread_position) if thread_position else 0
                thread_groups[thread_id].append((pos, tweet_id))
            except ValueError:
                result.add_error(f"Tweet {tweet_id}: Invalid thread_position '{thread_position}'")
    
    # Validate thread sequences
    for thread_id, positions in thread_groups.items():
        positions.sort()
        expected_positions = list(range(1, len(positions) + 1))
        actual_positions = [pos for pos, _ in positions]
        
        if actual_positions != expected_positions:
            result.add_error(f"Thread {thread_id}: Incomplete sequence. "
                           f"Expected positions {expected_positions}, got {actual_positions}")
    
    # Summary
    pending_count = len(df[df['status'].str.lower().isin(['pending', ''])])
    result.add_info(f"Found {pending_count} pending tweets")
    result.add_info(f"Found {len(thread_groups)} thread groups")
    
    return result


def validate_config(config: Config) -> ValidationResult:
    """Validate configuration"""
    result = ValidationResult()
    
    result.add_info("Validating configuration...")
    
    # Check timezone
    try:
        import pytz
        if config.timezone not in pytz.all_timezones:
            result.add_warning(f"Timezone '{config.timezone}' may not be valid")
    except ImportError:
        result.add_info("pytz not installed, skipping timezone validation")
    
    # Check rate limits
    if config.max_tweets_per_hour < 1:
        result.add_error("max_tweets_per_hour must be at least 1")
    
    if config.max_tweets_per_day < 1:
        result.add_error("max_tweets_per_day must be at least 1")
    
    if config.max_tweets_per_hour > config.max_tweets_per_day:
        result.add_error("max_tweets_per_hour cannot be greater than max_tweets_per_day")
    
    # Check thread delay
    if config.thread_delay_seconds < 0:
        result.add_error("thread_delay_seconds cannot be negative")
    
    # Check posting windows
    posting_windows = config.posting_windows
    if not posting_windows.get('weekday'):
        result.add_error("No weekday posting windows defined")
    
    if not posting_windows.get('weekend'):
        result.add_error("No weekend posting windows defined")
    
    # Validate window times
    for day_type in ['weekday', 'weekend']:
        windows = posting_windows.get(day_type, [])
        for i, window in enumerate(windows):
            start = window.get('start', '')
            end = window.get('end', '')
            
            if not validate_time_format(start):
                result.add_error(f"{day_type} window {i+1}: Invalid start time '{start}'")
            
            if not validate_time_format(end):
                result.add_error(f"{day_type} window {i+1}: Invalid end time '{end}'")
    
    result.add_info("Configuration validation complete")
    
    return result


def run_full_validation(df: pd.DataFrame, config: Config) -> ValidationResult:
    """Run full validation on tweets and config"""
    logger.info("Running full validation...")
    
    result = ValidationResult()
    
    # Validate config
    config_result = validate_config(config)
    result.errors.extend(config_result.errors)
    result.warnings.extend(config_result.warnings)
    result.info.extend(config_result.info)
    
    # Validate tweets
    tweets_result = validate_tweets(df, config)
    result.errors.extend(tweets_result.errors)
    result.warnings.extend(tweets_result.warnings)
    result.info.extend(tweets_result.info)
    
    logger.info(f"Validation complete: {len(result.errors)} errors, {len(result.warnings)} warnings")
    
    return result
