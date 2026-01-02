"""
Twitter Auto-Scheduler Backend

A Python-based background agent for automated tweet posting.
"""

__version__ = "1.0.0"
__author__ = "Twitter Auto-Scheduler Team"

from .config import Config, load_config
from .csv_handler import CSVHandler, get_csv_handler
from .twitter_api import TwitterAPI, create_twitter_client
from .scheduler_engine import SchedulerEngine
from .thread_manager import ThreadManager
from .validation import validate_tweets, validate_config, run_full_validation
from .email_service import EmailService, create_email_service
from .posting_log import Logger, get_logger

__all__ = [
    'Config',
    'load_config',
    'CSVHandler',
    'get_csv_handler',
    'TwitterAPI',
    'create_twitter_client',
    'SchedulerEngine',
    'ThreadManager',
    'validate_tweets',
    'validate_config',
    'run_full_validation',
    'EmailService',
    'create_email_service',
    'Logger',
    'get_logger',
]
