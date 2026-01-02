"""
Twitter API wrapper using tweepy
"""
import tweepy
import requests
import os
import tempfile
from typing import Optional, Dict, Any, List
from posting_log import get_logger

logger = get_logger()


class TwitterAPIError(Exception):
    """Base exception for Twitter API errors"""
    pass


class RateLimitError(TwitterAPIError):
    """Rate limit exceeded"""
    pass


class DuplicateTweetError(TwitterAPIError):
    """Duplicate tweet detected"""
    pass


class MediaUploadError(TwitterAPIError):
    """Media upload failed"""
    pass


class InvalidCredentialsError(TwitterAPIError):
    """Invalid API credentials"""
    pass


class NetworkError(TwitterAPIError):
    """Network error"""
    pass


class TwitterAPI:
    """Twitter API client wrapper"""
    
    def __init__(self, api_key: str, api_secret: str, access_token: str, 
                 access_token_secret: str, bearer_token: Optional[str] = None):
        """Initialize Twitter API client"""
        self.api_key = api_key
        self.api_secret = api_secret
        self.access_token = access_token
        self.access_token_secret = access_token_secret
        self.bearer_token = bearer_token
        
        try:
            # Initialize tweepy client (API v2)
            self.client = tweepy.Client(
                bearer_token=bearer_token,
                consumer_key=api_key,
                consumer_secret=api_secret,
                access_token=access_token,
                access_token_secret=access_token_secret,
                wait_on_rate_limit=False
            )
            
            # Initialize API v1.1 for media upload
            auth = tweepy.OAuth1UserHandler(api_key, api_secret, access_token, access_token_secret)
            self.api_v1 = tweepy.API(auth)
            
            # Verify credentials
            self._verify_credentials()
            logger.success("Twitter API client initialized successfully")
            
        except tweepy.Unauthorized as e:
            logger.error(f"Invalid Twitter credentials: {e}")
            raise InvalidCredentialsError("Invalid Twitter API credentials") from e
        except Exception as e:
            logger.error(f"Failed to initialize Twitter API: {e}")
            raise
    
    def _verify_credentials(self):
        """Verify API credentials"""
        try:
            self.api_v1.verify_credentials()
            logger.info("Twitter credentials verified")
        except tweepy.Unauthorized:
            raise InvalidCredentialsError("Invalid Twitter API credentials")
        except Exception as e:
            logger.warning(f"Could not verify credentials: {e}")
    
    def download_media(self, media_url: str) -> str:
        """Download media file and return local path"""
        try:
            logger.info(f"Downloading media from {media_url}")
            response = requests.get(media_url, timeout=30)
            response.raise_for_status()
            
            # Determine file extension
            content_type = response.headers.get('content-type', '')
            ext = '.jpg'
            if 'png' in content_type:
                ext = '.png'
            elif 'gif' in content_type:
                ext = '.gif'
            elif 'video' in content_type or 'mp4' in content_type:
                ext = '.mp4'
            
            # Save to temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp_file:
                tmp_file.write(response.content)
                tmp_path = tmp_file.name
            
            logger.success(f"Media downloaded to {tmp_path}")
            return tmp_path
            
        except requests.RequestException as e:
            logger.error(f"Failed to download media: {e}")
            raise NetworkError(f"Failed to download media: {e}") from e
    
    def upload_media(self, file_path: str) -> str:
        """Upload media to Twitter and return media_id"""
        try:
            logger.info(f"Uploading media: {file_path}")
            media = self.api_v1.media_upload(file_path)
            media_id = media.media_id_string
            logger.success(f"Media uploaded successfully: {media_id}")
            return media_id
            
        except tweepy.TweepyException as e:
            logger.error(f"Failed to upload media: {e}")
            raise MediaUploadError(f"Failed to upload media: {e}") from e
        except Exception as e:
            logger.error(f"Unexpected error uploading media: {e}")
            raise MediaUploadError(f"Unexpected error uploading media: {e}") from e
    
    def post_tweet(self, text: str, media_ids: Optional[List[str]] = None, 
                   in_reply_to_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Post a tweet and return tweet_id and URL
        
        Returns:
            Dict with keys: success, tweet_id, url, error
        """
        try:
            logger.info(f"Posting tweet: '{text[:50]}...'")
            
            # Prepare parameters
            kwargs = {'text': text}
            if media_ids:
                kwargs['media_ids'] = media_ids
            if in_reply_to_id:
                kwargs['in_reply_to_tweet_id'] = in_reply_to_id
            
            # Post tweet
            response = self.client.create_tweet(**kwargs)
            
            tweet_id = response.data['id']
            tweet_url = f"https://twitter.com/i/web/status/{tweet_id}"
            
            logger.success(f"Tweet posted successfully: {tweet_url}")
            
            return {
                'success': True,
                'tweet_id': tweet_id,
                'url': tweet_url,
                'error': None
            }
            
        except tweepy.TooManyRequests as e:
            logger.error("Rate limit exceeded")
            return {
                'success': False,
                'tweet_id': None,
                'url': None,
                'error': 'rate_limit'
            }
        
        except tweepy.Forbidden as e:
            error_msg = str(e)
            if 'duplicate' in error_msg.lower():
                logger.warning("Duplicate tweet detected")
                return {
                    'success': False,
                    'tweet_id': None,
                    'url': None,
                    'error': 'duplicate'
                }
            else:
                logger.error(f"Forbidden error: {e}")
                return {
                    'success': False,
                    'tweet_id': None,
                    'url': None,
                    'error': f'forbidden: {e}'
                }
        
        except tweepy.Unauthorized as e:
            logger.error(f"Unauthorized: {e}")
            raise InvalidCredentialsError("Invalid credentials") from e
        
        except tweepy.TweepyException as e:
            logger.error(f"Twitter API error: {e}")
            return {
                'success': False,
                'tweet_id': None,
                'url': None,
                'error': f'twitter_api_error: {e}'
            }
        
        except Exception as e:
            logger.error(f"Unexpected error posting tweet: {e}")
            return {
                'success': False,
                'tweet_id': None,
                'url': None,
                'error': f'unexpected_error: {e}'
            }
    
    def handle_rate_limits(self) -> Dict[str, Any]:
        """Check rate limit status"""
        try:
            # Get rate limit status from API v1.1
            rate_limit_status = self.api_v1.rate_limit_status()
            
            # Extract relevant limits
            tweet_limits = rate_limit_status.get('resources', {}).get('statuses', {}).get('/statuses/update', {})
            
            return {
                'remaining': tweet_limits.get('remaining', 0),
                'limit': tweet_limits.get('limit', 0),
                'reset': tweet_limits.get('reset', 0)
            }
        except Exception as e:
            logger.warning(f"Could not fetch rate limit status: {e}")
            return {
                'remaining': 0,
                'limit': 0,
                'reset': 0
            }
    
    def cleanup_temp_file(self, file_path: str):
        """Clean up temporary file"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Cleaned up temp file: {file_path}")
        except Exception as e:
            logger.warning(f"Could not clean up temp file: {e}")


def create_twitter_client(api_key: str, api_secret: str, access_token: str,
                         access_token_secret: str, bearer_token: Optional[str] = None) -> TwitterAPI:
    """Create and return Twitter API client"""
    return TwitterAPI(api_key, api_secret, access_token, access_token_secret, bearer_token)
