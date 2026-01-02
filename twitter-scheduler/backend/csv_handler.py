"""
CSV handling with thread-safe operations and backup functionality
"""
import pandas as pd
import os
import shutil
from datetime import datetime
from filelock import FileLock
from typing import List, Dict, Any, Optional
from posting_log import get_logger

logger = get_logger()


REQUIRED_COLUMNS = [
    'tweet_id', 'tweet_text', 'scheduled_date', 'scheduled_time', 
    'tweet_type', 'thread_position', 'thread_id', 'media_url', 
    'hashtags', 'status', 'post_url'
]


class CSVHandler:
    """Thread-safe CSV handler with backup functionality"""
    
    def __init__(self, csv_file: str = "tweets_schedule.csv"):
        self.csv_file = csv_file
        self.lock_file = f"{csv_file}.lock"
        self.backup_file = "posted_tweets_backup.csv"
        self.lock = FileLock(self.lock_file, timeout=10)
    
    def load_tweets(self) -> pd.DataFrame:
        """Load tweets from CSV file"""
        if not os.path.exists(self.csv_file):
            logger.error(f"CSV file not found: {self.csv_file}")
            raise FileNotFoundError(f"CSV file not found: {self.csv_file}")
        
        try:
            with self.lock:
                df = pd.read_csv(self.csv_file)
                
                # Check for required columns
                missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]
                if missing_columns:
                    logger.warning(f"Missing columns in CSV: {missing_columns}. Adding them...")
                    for col in missing_columns:
                        df[col] = ""
                
                # Add extra columns if they don't exist
                if 'status' not in df.columns:
                    df['status'] = 'pending'
                if 'post_url' not in df.columns:
                    df['post_url'] = ''
                
                # Fill NaN values
                df = df.fillna('')
                
                logger.info(f"Loaded {len(df)} tweets from {self.csv_file}")
                return df
                
        except Exception as e:
            logger.error(f"Error loading CSV: {e}")
            raise
    
    def save_tweets(self, df: pd.DataFrame, backup: bool = True):
        """Save tweets to CSV file with optional backup"""
        try:
            with self.lock:
                if backup and os.path.exists(self.csv_file):
                    # Create backup
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    backup_name = f"backup_{timestamp}_{self.backup_file}"
                    shutil.copy2(self.csv_file, backup_name)
                    logger.info(f"Created backup: {backup_name}")
                
                # Save to CSV
                df.to_csv(self.csv_file, index=False)
                logger.info(f"Saved {len(df)} tweets to {self.csv_file}")
                
        except Exception as e:
            logger.error(f"Error saving CSV: {e}")
            raise
    
    def update_tweet_status(self, tweet_id: str, status: str, post_url: str = ""):
        """Update status and post_url for a specific tweet"""
        try:
            df = self.load_tweets()
            
            # Find the tweet
            mask = df['tweet_id'].astype(str) == str(tweet_id)
            if not mask.any():
                logger.warning(f"Tweet ID {tweet_id} not found in CSV")
                return
            
            # Update status and URL
            df.loc[mask, 'status'] = status
            if post_url:
                df.loc[mask, 'post_url'] = post_url
            
            # Save changes
            self.save_tweets(df)
            logger.info(f"Updated tweet {tweet_id}: status={status}, url={post_url}")
            
        except Exception as e:
            logger.error(f"Error updating tweet status: {e}")
            raise
    
    def get_pending_tweets(self) -> pd.DataFrame:
        """Get all pending tweets"""
        df = self.load_tweets()
        pending = df[df['status'].str.lower().isin(['pending', ''])]
        return pending
    
    def get_posted_tweets(self) -> pd.DataFrame:
        """Get all posted tweets"""
        df = self.load_tweets()
        posted = df[df['status'].str.lower() == 'posted']
        return posted
    
    def get_failed_tweets(self) -> pd.DataFrame:
        """Get all failed tweets"""
        df = self.load_tweets()
        failed = df[df['status'].str.lower() == 'failed']
        return failed
    
    def get_tweets_by_thread(self, thread_id: str) -> pd.DataFrame:
        """Get all tweets in a specific thread"""
        df = self.load_tweets()
        thread_tweets = df[df['thread_id'].astype(str) == str(thread_id)]
        return thread_tweets.sort_values('thread_position')
    
    def get_tweet_by_id(self, tweet_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific tweet by ID"""
        df = self.load_tweets()
        mask = df['tweet_id'].astype(str) == str(tweet_id)
        if mask.any():
            return df[mask].iloc[0].to_dict()
        return None
    
    def get_recent_posted_tweets(self, hours: int = 24) -> pd.DataFrame:
        """Get tweets posted in the last N hours"""
        df = self.load_tweets()
        posted = df[df['status'].str.lower() == 'posted']
        
        # Parse scheduled_date and scheduled_time to datetime
        try:
            posted['scheduled_datetime'] = pd.to_datetime(
                posted['scheduled_date'] + ' ' + posted['scheduled_time']
            )
            cutoff = pd.Timestamp.now() - pd.Timedelta(hours=hours)
            recent = posted[posted['scheduled_datetime'] >= cutoff]
            return recent
        except Exception as e:
            logger.warning(f"Error filtering recent tweets: {e}")
            return posted
    
    def mark_as_duplicate(self, tweet_id: str):
        """Mark a tweet as duplicate"""
        self.update_tweet_status(tweet_id, "duplicate")
    
    def mark_as_skipped(self, tweet_id: str):
        """Mark a tweet as skipped"""
        self.update_tweet_status(tweet_id, "skipped")
    
    def mark_as_failed(self, tweet_id: str):
        """Mark a tweet as failed"""
        self.update_tweet_status(tweet_id, "failed")


def get_csv_handler(csv_file: str = "tweets_schedule.csv") -> CSVHandler:
    """Get CSV handler instance"""
    return CSVHandler(csv_file)
