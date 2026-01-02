"""
Logging system for Twitter scheduler
"""
import os
from datetime import datetime
from typing import Literal

LogLevel = Literal["INFO", "SUCCESS", "WARNING", "ERROR"]


class Logger:
    """Thread-safe logging system for the Twitter scheduler"""
    
    def __init__(self, log_file: str = "posting_log.txt"):
        self.log_file = log_file
        self._ensure_log_file_exists()
    
    def _ensure_log_file_exists(self):
        """Create log file if it doesn't exist"""
        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w') as f:
                f.write("=== Twitter Auto-Scheduler Log ===\n")
    
    def write_log(self, level: LogLevel, message: str):
        """Write a log entry with timestamp and level"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {level}: {message}\n"
        
        # Write to file
        with open(self.log_file, 'a') as f:
            f.write(log_entry)
        
        # Also print to console with color
        colors = {
            "INFO": "\033[94m",      # Blue
            "SUCCESS": "\033[92m",   # Green
            "WARNING": "\033[93m",   # Yellow
            "ERROR": "\033[91m"      # Red
        }
        reset = "\033[0m"
        print(f"{colors.get(level, '')}{log_entry.strip()}{reset}")
    
    def info(self, message: str):
        """Log an info message"""
        self.write_log("INFO", message)
    
    def success(self, message: str):
        """Log a success message"""
        self.write_log("SUCCESS", message)
    
    def warning(self, message: str):
        """Log a warning message"""
        self.write_log("WARNING", message)
    
    def error(self, message: str):
        """Log an error message"""
        self.write_log("ERROR", message)
    
    def log_tweet_posted(self, tweet_id: str, url: str, text: str = ""):
        """Log a successful tweet post"""
        msg = f"Posted tweet_id {tweet_id}: {url}"
        if text:
            msg += f" - '{text[:50]}...'" if len(text) > 50 else f" - '{text}'"
        self.success(msg)
    
    def log_tweet_failed(self, tweet_id: str, reason: str):
        """Log a failed tweet post"""
        self.error(f"Failed to post tweet_id {tweet_id} - {reason}")
    
    def log_retry_attempt(self, tweet_id: str, attempt: int, max_attempts: int = 3):
        """Log a retry attempt"""
        self.warning(f"Retrying tweet_id {tweet_id} (attempt {attempt}/{max_attempts})")
    
    def log_rate_limit_info(self, tweets_this_hour: int, tweets_this_day: int, 
                           max_per_hour: int, max_per_day: int):
        """Log current rate limit status"""
        self.info(f"Rate limit status - Hour: {tweets_this_hour}/{max_per_hour}, "
                 f"Day: {tweets_this_day}/{max_per_day}")


# Global logger instance
_logger_instance = None


def get_logger(log_file: str = "posting_log.txt") -> Logger:
    """Get the global logger instance"""
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = Logger(log_file)
    return _logger_instance
