"""
Thread handling and sequencing for tweet threads
"""
import time
from typing import List, Dict, Any, Optional
import pandas as pd
from posting_log import get_logger
from twitter_api import TwitterAPI
from csv_handler import CSVHandler

logger = get_logger()


class ThreadManager:
    """Manage tweet threads and sequencing"""
    
    def __init__(self, twitter_api: TwitterAPI, csv_handler: CSVHandler, thread_delay: int = 60):
        self.twitter_api = twitter_api
        self.csv_handler = csv_handler
        self.thread_delay = thread_delay
    
    def thread_sequence_valid(self, thread_tweets: pd.DataFrame) -> bool:
        """Validate that a thread sequence is complete"""
        if len(thread_tweets) == 0:
            return False
        
        # Get positions
        positions = []
        for _, tweet in thread_tweets.iterrows():
            try:
                pos = int(tweet['thread_position'])
                positions.append(pos)
            except (ValueError, TypeError):
                logger.error(f"Invalid thread_position in tweet {tweet['tweet_id']}")
                return False
        
        # Sort positions
        positions.sort()
        
        # Check if sequence is complete (1, 2, 3, ...)
        expected = list(range(1, len(positions) + 1))
        if positions != expected:
            logger.error(f"Incomplete thread sequence. Expected {expected}, got {positions}")
            return False
        
        return True
    
    def post_thread(self, thread_id: str, dry_run: bool = False) -> Dict[str, Any]:
        """
        Post an entire thread
        
        Returns:
            Dict with keys: success, posted_count, failed_tweets, urls
        """
        logger.info(f"Starting thread posting for thread_id: {thread_id}")
        
        # Get all tweets in the thread
        thread_tweets = self.csv_handler.get_tweets_by_thread(thread_id)
        
        if len(thread_tweets) == 0:
            logger.error(f"No tweets found for thread_id: {thread_id}")
            return {
                'success': False,
                'posted_count': 0,
                'failed_tweets': [],
                'urls': []
            }
        
        # Validate sequence
        if not self.thread_sequence_valid(thread_tweets):
            logger.error(f"Thread {thread_id} has invalid sequence")
            return {
                'success': False,
                'posted_count': 0,
                'failed_tweets': [str(t) for t in thread_tweets['tweet_id']],
                'urls': []
            }
        
        # Post tweets in sequence
        in_reply_to_id = None
        posted_count = 0
        failed_tweets = []
        urls = []
        
        for idx, row in thread_tweets.iterrows():
            tweet_id = str(row['tweet_id'])
            tweet_text = str(row['tweet_text'])
            media_url = str(row.get('media_url', ''))
            thread_position = int(row['thread_position'])
            
            logger.info(f"Posting thread tweet {thread_position}/{len(thread_tweets)}: {tweet_id}")
            
            # Handle media if present
            media_ids = None
            temp_file = None
            if media_url and media_url.strip() != "":
                try:
                    temp_file = self.twitter_api.download_media(media_url)
                    media_id = self.twitter_api.upload_media(temp_file)
                    media_ids = [media_id]
                except Exception as e:
                    logger.warning(f"Failed to upload media for tweet {tweet_id}: {e}")
                    # Continue without media
            
            # Post tweet
            if dry_run:
                logger.info(f"[DRY RUN] Would post: '{tweet_text[:50]}...' (in reply to: {in_reply_to_id})")
                result = {
                    'success': True,
                    'tweet_id': f"dry_run_{tweet_id}",
                    'url': f"https://twitter.com/dry_run/status/{tweet_id}",
                    'error': None
                }
            else:
                result = self.twitter_api.post_tweet(
                    text=tweet_text,
                    media_ids=media_ids,
                    in_reply_to_id=in_reply_to_id
                )
            
            # Clean up temp file
            if temp_file:
                self.twitter_api.cleanup_temp_file(temp_file)
            
            # Handle result
            if result['success']:
                posted_count += 1
                in_reply_to_id = result['tweet_id']
                urls.append(result['url'])
                
                # Update CSV
                if not dry_run:
                    self.csv_handler.update_tweet_status(tweet_id, 'posted', result['url'])
                
                logger.success(f"Thread tweet {thread_position} posted: {result['url']}")
                
                # Wait before posting next tweet (except for last one)
                if thread_position < len(thread_tweets):
                    logger.info(f"Waiting {self.thread_delay} seconds before next tweet...")
                    time.sleep(self.thread_delay)
            else:
                failed_tweets.append(tweet_id)
                logger.error(f"Failed to post thread tweet {thread_position}: {result.get('error')}")
                
                # Update CSV
                if not dry_run:
                    if result.get('error') == 'duplicate':
                        self.csv_handler.mark_as_duplicate(tweet_id)
                    else:
                        self.csv_handler.mark_as_failed(tweet_id)
                
                # Stop thread posting on failure
                logger.error(f"Stopping thread {thread_id} due to failure")
                break
        
        # Summary
        success = len(failed_tweets) == 0
        logger.info(f"Thread {thread_id} posting complete: {posted_count}/{len(thread_tweets)} posted")
        
        return {
            'success': success,
            'posted_count': posted_count,
            'failed_tweets': failed_tweets,
            'urls': urls
        }
    
    def post_single_tweet_from_thread(self, tweet_id: str, in_reply_to_id: Optional[str] = None,
                                     dry_run: bool = False) -> Dict[str, Any]:
        """
        Post a single tweet from a thread
        
        Returns:
            Dict with keys: success, tweet_id, url, error
        """
        tweet_data = self.csv_handler.get_tweet_by_id(tweet_id)
        
        if not tweet_data:
            logger.error(f"Tweet {tweet_id} not found")
            return {
                'success': False,
                'tweet_id': None,
                'url': None,
                'error': 'tweet_not_found'
            }
        
        tweet_text = str(tweet_data['tweet_text'])
        media_url = str(tweet_data.get('media_url', ''))
        
        # Handle media if present
        media_ids = None
        temp_file = None
        if media_url and media_url.strip() != "":
            try:
                temp_file = self.twitter_api.download_media(media_url)
                media_id = self.twitter_api.upload_media(temp_file)
                media_ids = [media_id]
            except Exception as e:
                logger.warning(f"Failed to upload media for tweet {tweet_id}: {e}")
        
        # Post tweet
        if dry_run:
            logger.info(f"[DRY RUN] Would post: '{tweet_text[:50]}...' (in reply to: {in_reply_to_id})")
            result = {
                'success': True,
                'tweet_id': f"dry_run_{tweet_id}",
                'url': f"https://twitter.com/dry_run/status/{tweet_id}",
                'error': None
            }
        else:
            result = self.twitter_api.post_tweet(
                text=tweet_text,
                media_ids=media_ids,
                in_reply_to_id=in_reply_to_id
            )
        
        # Clean up temp file
        if temp_file:
            self.twitter_api.cleanup_temp_file(temp_file)
        
        return result
