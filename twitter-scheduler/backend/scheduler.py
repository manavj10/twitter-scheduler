#!/usr/bin/env python3
"""
Main scheduler entry point with CLI commands
"""
import argparse
import sys
import os
import signal
import time
import webbrowser
from datetime import datetime
from typing import Optional
from dotenv import load_dotenv
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from posting_log import get_logger
from config import Config, load_config
from csv_handler import CSVHandler
from twitter_api import create_twitter_client, InvalidCredentialsError
from scheduler_engine import SchedulerEngine
from email_service import create_email_service
from validation import run_full_validation
from dashboard import run_dashboard

logger = get_logger()

# Global state
scheduler_instance: Optional[BackgroundScheduler] = None
engine_instance: Optional[SchedulerEngine] = None
pidfile = "scheduler.pid"


class SchedulerApp:
    """Main scheduler application"""
    
    def __init__(self, config_file: str = "posting_strategy.json", 
                 csv_file: str = "tweets_schedule.csv"):
        self.config_file = config_file
        self.csv_file = csv_file
        self.config: Optional[Config] = None
        self.csv_handler: Optional[CSVHandler] = None
        self.twitter_api = None
        self.engine: Optional[SchedulerEngine] = None
        self.scheduler: Optional[BackgroundScheduler] = None
        self.email_service = None
    
    def initialize(self):
        """Initialize all components"""
        logger.info("Initializing Twitter Auto-Scheduler...")
        
        # Load environment variables
        load_dotenv()
        
        # Load configuration
        try:
            self.config = load_config(self.config_file)
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            sys.exit(1)
        
        # Initialize CSV handler
        try:
            self.csv_handler = CSVHandler(self.csv_file)
        except Exception as e:
            logger.error(f"Failed to initialize CSV handler: {e}")
            sys.exit(1)
        
        # Initialize Twitter API
        try:
            api_key = os.getenv('TWITTER_API_KEY')
            api_secret = os.getenv('TWITTER_API_SECRET')
            access_token = os.getenv('TWITTER_ACCESS_TOKEN')
            access_token_secret = os.getenv('TWITTER_ACCESS_TOKEN_SECRET')
            bearer_token = os.getenv('TWITTER_BEARER_TOKEN')
            
            if not all([api_key, api_secret, access_token, access_token_secret]):
                logger.error("Missing Twitter API credentials in .env file")
                sys.exit(1)
            
            self.twitter_api = create_twitter_client(
                api_key, api_secret, access_token, access_token_secret, bearer_token
            )
        except InvalidCredentialsError:
            logger.error("Invalid Twitter API credentials")
            sys.exit(1)
        except Exception as e:
            logger.error(f"Failed to initialize Twitter API: {e}")
            sys.exit(1)
        
        # Initialize scheduler engine
        self.engine = SchedulerEngine(self.config, self.csv_handler, self.twitter_api)
        
        # Initialize email service
        smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        smtp_port = int(os.getenv('SMTP_PORT', '587'))
        smtp_username = os.getenv('SMTP_USERNAME')
        smtp_password = os.getenv('SMTP_PASSWORD')
        email_from = os.getenv('EMAIL_FROM')
        email_to = os.getenv('EMAIL_TO')
        
        if all([smtp_server, smtp_username, smtp_password, email_from, email_to]):
            self.email_service = create_email_service(
                smtp_server, smtp_port, smtp_username, smtp_password, email_from, email_to
            )
            logger.info("Email service initialized")
        else:
            logger.warning("Email service not configured (missing SMTP settings in .env)")
        
        logger.success("Initialization complete")
    
    def start(self):
        """Start the scheduler"""
        global scheduler_instance, engine_instance
        
        # Check if already running
        if os.path.exists(pidfile):
            logger.error("Scheduler is already running (pidfile exists)")
            print("Scheduler is already running. Use 'python scheduler.py stop' to stop it first.")
            sys.exit(1)
        
        # Create pidfile
        with open(pidfile, 'w') as f:
            f.write(str(os.getpid()))
        
        logger.info("=" * 60)
        logger.info("Starting Twitter Auto-Scheduler")
        logger.info("=" * 60)
        
        # Initialize
        self.initialize()
        
        # Run validation
        logger.info("Running pre-flight validation...")
        df = self.csv_handler.load_tweets()
        validation_result = run_full_validation(df, self.config)
        print(validation_result.get_report())
        
        if not validation_result.is_valid():
            logger.error("Validation failed. Please fix the errors before starting.")
            os.remove(pidfile)
            sys.exit(1)
        
        # Check dry run mode
        if self.config.dry_run_mode:
            logger.warning("=" * 60)
            logger.warning("DRY RUN MODE ENABLED - No tweets will be actually posted")
            logger.warning("=" * 60)
        
        # Create scheduler
        self.scheduler = BackgroundScheduler()
        scheduler_instance = self.scheduler
        engine_instance = self.engine
        
        # Schedule tweet checking every 5 minutes
        self.scheduler.add_job(
            self.engine.check_and_post_pending_tweets,
            'interval',
            minutes=5,
            id='check_tweets',
            name='Check and post pending tweets'
        )
        logger.info("Scheduled: Check tweets every 5 minutes")
        
        # Schedule daily report at 8 PM EST
        if self.email_service:
            self.scheduler.add_job(
                lambda: self.email_service.send_daily_report(self.csv_handler),
                CronTrigger(hour=20, minute=0, timezone=self.config.timezone),
                id='daily_report',
                name='Send daily report'
            )
            logger.info("Scheduled: Daily report at 8 PM EST")
        
        # Start scheduler
        self.scheduler.start()
        logger.success("Scheduler started successfully!")
        
        # Print status
        self.print_status()
        
        # Keep running
        try:
            logger.info("Scheduler is running. Press Ctrl+C to stop.")
            while True:
                time.sleep(60)
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self):
        """Stop the scheduler"""
        logger.info("Stopping scheduler...")
        
        if self.scheduler and self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Scheduler stopped")
        
        # Remove pidfile
        if os.path.exists(pidfile):
            os.remove(pidfile)
            logger.info("Removed pidfile")
        
        logger.success("Scheduler stopped successfully")
        sys.exit(0)
    
    def status(self):
        """Show current status"""
        print("\n" + "=" * 60)
        print("Twitter Auto-Scheduler Status")
        print("=" * 60)
        
        # Check if running
        if os.path.exists(pidfile):
            with open(pidfile, 'r') as f:
                pid = f.read().strip()
            print(f"Status: ✅ RUNNING (PID: {pid})")
        else:
            print("Status: ⏹️  STOPPED")
        
        # Initialize to get stats
        try:
            self.initialize()
            self.print_status()
        except Exception as e:
            print(f"\nError loading stats: {e}")
    
    def print_status(self):
        """Print current status information"""
        if not self.csv_handler:
            return
        
        df = self.csv_handler.load_tweets()
        posted = len(df[df['status'].str.lower() == 'posted'])
        failed = len(df[df['status'].str.lower() == 'failed'])
        pending = len(df[df['status'].str.lower().isin(['pending', ''])])
        
        print(f"\n📊 Statistics:")
        print(f"  Total tweets: {len(df)}")
        print(f"  Posted: {posted}")
        print(f"  Failed: {failed}")
        print(f"  Pending: {pending}")
        
        if self.config:
            print(f"\n⚙️  Configuration:")
            print(f"  Timezone: {self.config.timezone}")
            print(f"  Max tweets/hour: {self.config.max_tweets_per_hour}")
            print(f"  Max tweets/day: {self.config.max_tweets_per_day}")
            print(f"  Thread delay: {self.config.thread_delay_seconds}s")
            print(f"  Dry run mode: {self.config.dry_run_mode}")
    
    def validate(self):
        """Validate CSV and configuration without starting"""
        print("\n" + "=" * 60)
        print("Running Validation")
        print("=" * 60 + "\n")
        
        self.initialize()
        
        df = self.csv_handler.load_tweets()
        validation_result = run_full_validation(df, self.config)
        
        print(validation_result.get_report())
        
        if validation_result.is_valid():
            print("\n✅ All checks passed! Ready to start scheduler.")
            sys.exit(0)
        else:
            print("\n❌ Validation failed. Please fix the errors above.")
            sys.exit(1)
    
    def test(self):
        """Run in test mode (dry run)"""
        # Temporarily enable dry run mode
        os.environ['DRY_RUN_MODE'] = 'true'
        
        print("\n" + "=" * 60)
        print("Test Mode (Dry Run)")
        print("=" * 60 + "\n")
        print("Running scheduler in test mode - no tweets will be actually posted\n")
        
        self.start()
    
    def open_dashboard(self):
        """Open dashboard in browser"""
        print("\n" + "=" * 60)
        print("Starting Dashboard")
        print("=" * 60 + "\n")
        
        # Initialize CSV handler for dashboard
        from dashboard import init_dashboard
        init_dashboard(self.csv_file)
        
        # Open browser
        webbrowser.open('http://localhost:5000/dashboard')
        
        # Run dashboard server
        try:
            run_dashboard(port=5000, csv_file=self.csv_file)
        except KeyboardInterrupt:
            print("\nDashboard stopped")
            sys.exit(0)


def signal_handler(signum, frame):
    """Handle shutdown signals"""
    global scheduler_instance
    logger.info("Received shutdown signal")
    if scheduler_instance and scheduler_instance.running:
        scheduler_instance.shutdown()
    if os.path.exists(pidfile):
        os.remove(pidfile)
    sys.exit(0)


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Twitter Auto-Scheduler - Automated tweet posting from CSV',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Commands:
  start      Start the scheduler agent
  stop       Stop the scheduler gracefully
  status     Show current status and statistics
  validate   Validate CSV and configuration without posting
  test       Run in dry run mode (simulate posting)
  dashboard  Open web dashboard for monitoring

Examples:
  python scheduler.py start
  python scheduler.py status
  python scheduler.py validate
  python scheduler.py dashboard
        """
    )
    
    parser.add_argument(
        'command',
        choices=['start', 'stop', 'status', 'validate', 'test', 'dashboard'],
        help='Command to execute'
    )
    
    parser.add_argument(
        '--config',
        default='posting_strategy.json',
        help='Path to configuration file (default: posting_strategy.json)'
    )
    
    parser.add_argument(
        '--csv',
        default='tweets_schedule.csv',
        help='Path to CSV file (default: tweets_schedule.csv)'
    )
    
    args = parser.parse_args()
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Create app instance
    app = SchedulerApp(config_file=args.config, csv_file=args.csv)
    
    # Execute command
    if args.command == 'start':
        app.start()
    elif args.command == 'stop':
        if os.path.exists(pidfile):
            with open(pidfile, 'r') as f:
                pid = int(f.read().strip())
            try:
                os.kill(pid, signal.SIGTERM)
                print("Scheduler stopped successfully")
            except ProcessLookupError:
                print("Scheduler is not running")
                os.remove(pidfile)
        else:
            print("Scheduler is not running")
    elif args.command == 'status':
        app.status()
    elif args.command == 'validate':
        app.validate()
    elif args.command == 'test':
        app.test()
    elif args.command == 'dashboard':
        app.open_dashboard()


if __name__ == '__main__':
    main()
