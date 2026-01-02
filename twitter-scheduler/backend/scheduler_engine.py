"""
Core scheduling engine for posting tweets
"""
import time
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import difflib
import pytz
from posting_log import get_logger
from config import Config
from csv_handler import CSVHandler
from twitter_api import TwitterAPI
from thread_manager import ThreadManager

logger = get_logger()


class SchedulerEngine:
    """Core scheduling engine"""
    
    def __init__(self, config: Config, csv_handler: CSVHandler, twitter_api: TwitterAPI):
        self.config = config
        self.csv_handler = csv_handler
        self.twitter_api = twitter_api
        self.thread_manager = ThreadManager(twitter_api, csv_handler, config.thread_delay_seconds)
        
        # Rate limiting tracking
        self.tweets_posted_this_hour = 0
        self.tweets_posted_this_day = 0
        self.last_hour_reset = datetime.now()
        self.last_day_reset = datetime.now().date()
        self.last_tweet_time = None
        
        # Timezone
        try:
            self.timezone = pytz.timezone(config.timezone)
        except:
            logger.warning(f"Invalid timezone '{config.timezone}', using UTC")
            self.timezone = pytz.UTC
    
    def _reset_rate_limits_if_needed(self):
        """Reset rate limit counters if needed"""
        now = datetime.now()
        
        # Reset hourly counter
        if (now - self.last_hour_reset).total_seconds() >= 3600:
            logger.info(f"Resetting hourly counter (was {self.tweets_posted_this_hour})")
            self.tweets_posted_this_hour = 0
            self.last_hour_reset = now
        
        # Reset daily counter
        if now.date() > self.last_day_reset:
            logger.info(f"Resetting daily counter (was {self.tweets_posted_this_day})")
            self.tweets_posted_this_day = 0
            self.last_day_reset = now.date()
    
    def _check_rate_limits(self) -> bool:
        """Check if we can post a tweet without exceeding rate limits"""
        self._reset_rate_limits_if_needed()
        
        # Check hourly limit
        if self.tweets_posted_this_hour >= self.config.max_tweets_per_hour:
            logger.warning(f"Hourly rate limit reached: {self.tweets_posted_this_hour}/{self.config.max_tweets_per_hour}")
            return False
        
        # Check daily limit
        if self.tweets_posted_this_day >= self.config.max_tweets_per_day:
            logger.warning(f"Daily rate limit reached: {self.tweets_posted_this_day}/{self.config.max_tweets_per_day}")
            return False
        
        # Check minimum time between tweets
        if self.last_tweet_time:
            time_since_last = (datetime.now() - self.last_tweet_time).total_seconds() / 60
            if time_since_last < self.config.min_minutes_between_tweets:
                logger.info(f"Too soon since last tweet ({time_since_last:.1f} min)")
                return False
        
        return True
    
    def _is_similar_to_recent_tweets(self, tweet_text: str) -> bool:
        """Check if tweet is similar to recent tweets using fuzzy matching"""
        if not self.config.avoid_duplicate_tweets:
            return False
        
        hours = self.config.check_similar_recent_tweets_hours
        recent_tweets = self.csv_handler.get_recent_posted_tweets(hours)
        
        for _, recent_tweet in recent_tweets.iterrows():
            recent_text = str(recent_tweet['tweet_text'])
            similarity = difflib.SequenceMatcher(None, tweet_text.lower(), recent_text.lower()).ratio()
            
            if similarity > 0.85:  # 85% similar
                logger.warning(f"Tweet is {similarity*100:.1f}% similar to recent tweet")
                return True
        
        return False
    
    def _get_scheduled_datetime(self, date_str: str, time_str: str) -> Optional[datetime]:
        """Parse scheduled datetime from date and time strings"""
        try:
            naive_dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
            # Localize to configured timezone
            aware_dt = self.timezone.localize(naive_dt)
            return aware_dt
        except Exception as e:
            logger.error(f"Error parsing datetime '{date_str} {time_str}': {e}")
            return None
    
    def _is_time_to_post(self, scheduled_dt: datetime, tolerance_minutes: int = 2) -> bool:
        """Check if it's time to post a tweet (within tolerance)"""
        now = datetime.now(self.timezone)
        diff_minutes = (now - scheduled_dt).total_seconds() / 60
        
        # Post if within tolerance window
        return -tolerance_minutes <= diff_minutes <= tolerance_minutes
    
    def next_tweet_to_post(self) -> Optional[Dict[str, Any]]:
        """Get the next tweet that should be posted"""
        pending_tweets = self.csv_handler.get_pending_tweets()
        
        if len(pending_tweets) == 0:
            return None
        
        now = datetime.now(self.timezone)
        
        for _, tweet in pending_tweets.iterrows():
            tweet_id = str(tweet['tweet_id'])
            scheduled_date = str(tweet['scheduled_date'])
            scheduled_time = str(tweet['scheduled_time'])
            
            # Parse scheduled datetime
            scheduled_dt = self._get_scheduled_datetime(scheduled_date, scheduled_time)
            if not scheduled_dt:
                continue
            
            # Check if it's time to post
            if self._is_time_to_post(scheduled_dt):
                return tweet.to_dict()
        
        return None
    
    def post_tweet(self, tweet_data: Dict[str, Any], retry_count: int = 0, max_retries: int = 3) -> bool:
        """
        Post a single tweet with retry logic
        
        Returns:
            True if posted successfully, False otherwise
        """
        tweet_id = str(tweet_data['tweet_id'])
        tweet_text = str(tweet_data['tweet_text'])
        tweet_type = str(tweet_data.get('tweet_type', 'single')).lower()
        thread_id = str(tweet_data.get('thread_id', ''))
        media_url = str(tweet_data.get('media_url', ''))
        
        logger.info(f"Attempting to post tweet {tweet_id}: '{tweet_text[:50]}...'")
        
        # Check rate limits
        if not self._check_rate_limits():
            logger.warning(f"Rate limit check failed for tweet {tweet_id}")
            return False
        
        # Check for similar recent tweets
        if self._is_similar_to_recent_tweets(tweet_text):
            logger.warning(f"Tweet {tweet_id} is similar to recent tweets, marking as duplicate")
            self.csv_handler.mark_as_duplicate(tweet_id)
            return False
        
        # Handle thread vs single tweet
        if tweet_type == 'thread' and thread_id and thread_id.strip() != "":
            # Check if this is the first tweet in the thread
            thread_tweets = self.csv_handler.get_tweets_by_thread(thread_id)
            first_tweet = thread_tweets.iloc[0]
            
            if str(first_tweet['tweet_id']) == tweet_id:
                # Post entire thread
                logger.info(f"Posting thread {thread_id}")
                result = self.thread_manager.post_thread(thread_id, dry_run=self.config.dry_run_mode)
                
                if result['success']:
                    # Update counters for all posted tweets
                    self.tweets_posted_this_hour += result['posted_count']
                    self.tweets_posted_this_day += result['posted_count']
                    self.last_tweet_time = datetime.now()
                    return True
                else:
                    logger.error(f"Failed to post thread {thread_id}")
                    return False
            else:
                # Not the first tweet, skip (will be posted with thread)
                logger.info(f"Tweet {tweet_id} is part of thread, will be posted with thread")
                return False
        
        # Post single tweet
        media_ids = None
        temp_file = None
        
        # Handle media if present
        if media_url and media_url.strip() != "":
            try:
                temp_file = self.twitter_api.download_media(media_url)
                media_id = self.twitter_api.upload_media(temp_file)
                media_ids = [media_id]
            except Exception as e:
                logger.warning(f"Failed to upload media for tweet {tweet_id}: {e}")
                # Retry without media if this is first attempt
                if retry_count == 0:
                    logger.info("Retrying without media...")
        
        # Post the tweet
        if self.config.dry_run_mode:
            logger.info(f"[DRY RUN] Would post: '{tweet_text[:50]}...'")
            result = {
                'success': True,
                'tweet_id': f"dry_run_{tweet_id}",
                'url': f"https://twitter.com/dry_run/status/{tweet_id}",
                'error': None
            }
        else:
            result = self.twitter_api.post_tweet(text=tweet_text, media_ids=media_ids)
        
        # Clean up temp file
        if temp_file:
            self.twitter_api.cleanup_temp_file(temp_file)
        
        # Handle result
        if result['success']:
            # Update CSV
            if not self.config.dry_run_mode:
                self.csv_handler.update_tweet_status(tweet_id, 'posted', result['url'])
            
            # Update counters
            self.tweets_posted_this_hour += 1
            self.tweets_posted_this_day += 1
            self.last_tweet_time = datetime.now()
            
            logger.success(f"Tweet {tweet_id} posted successfully: {result['url']}")
            return True
        
        else:
            error = result.get('error', 'unknown')
            
            # Handle different error types
            if error == 'rate_limit':
                logger.error(f"Rate limit error for tweet {tweet_id}")
                # Wait and retry
                if retry_count < max_retries:
                    logger.info(f"Waiting 5 minutes before retry...")
                    time.sleep(300)  # 5 minutes
                    logger.log_retry_attempt(tweet_id, retry_count + 1, max_retries)
                    return self.post_tweet(tweet_data, retry_count + 1, max_retries)
            
            elif error == 'duplicate':
                logger.warning(f"Duplicate tweet detected: {tweet_id}")
                if not self.config.dry_run_mode:
                    self.csv_handler.mark_as_duplicate(tweet_id)
                return False
            
            else:
                # Generic error - retry
                if retry_count < max_retries:
                    logger.error(f"Error posting tweet {tweet_id}: {error}")
                    logger.info(f"Waiting 5 minutes before retry...")
                    time.sleep(300)  # 5 minutes
                    logger.log_retry_attempt(tweet_id, retry_count + 1, max_retries)
                    return self.post_tweet(tweet_data, retry_count + 1, max_retries)
            
            # Max retries reached
            logger.error(f"Failed to post tweet {tweet_id} after {max_retries} attempts")
            if not self.config.dry_run_mode:
                self.csv_handler.mark_as_failed(tweet_id)
            return False
    
    def check_and_post_pending_tweets(self):
        """Check for pending tweets and post if it's time"""
        logger.info("Checking for pending tweets...")
        
        # Get next tweet to post
        next_tweet = self.next_tweet_to_post()
        
        if next_tweet:
            tweet_id = next_tweet['tweet_id']
            logger.info(f"Found tweet to post: {tweet_id}")
            self.post_tweet(next_tweet)
        else:
            logger.info("No tweets ready to post at this time")
        
        # Log rate limit status
        self._reset_rate_limits_if_needed()
        logger.log_rate_limit_info(
            self.tweets_posted_this_hour,
            self.tweets_posted_this_day,
            self.config.max_tweets_per_hour,
            self.config.max_tweets_per_day
        )
