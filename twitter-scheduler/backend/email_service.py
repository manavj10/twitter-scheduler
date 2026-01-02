"""
Email service for daily reports
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from typing import Optional
from posting_log import get_logger
from csv_handler import CSVHandler

logger = get_logger()


class EmailService:
    """Email service for sending daily reports"""
    
    def __init__(self, smtp_server: str, smtp_port: int, username: str, 
                 password: str, from_email: str, to_email: str):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.from_email = from_email
        self.to_email = to_email
    
    def send_email(self, subject: str, body: str, html: bool = False) -> bool:
        """Send an email"""
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.from_email
            msg['To'] = self.to_email
            
            if html:
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            # Connect to SMTP server
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)
            
            logger.success(f"Email sent successfully to {self.to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
    
    def send_daily_report(self, csv_handler: CSVHandler, dashboard_url: str = "http://localhost:5000/dashboard") -> bool:
        """Send daily summary report"""
        logger.info("Generating daily report...")
        
        try:
            df = csv_handler.load_tweets()
            
            # Count tweets by status
            posted = df[df['status'].str.lower() == 'posted']
            failed = df[df['status'].str.lower() == 'failed']
            pending = df[df['status'].str.lower().isin(['pending', ''])]
            
            # Get tomorrow's tweets
            tomorrow = (datetime.now() + timedelta(days=1)).date()
            tomorrow_tweets = pending[pending['scheduled_date'] == str(tomorrow)]
            
            # Get today's posted tweets
            today = datetime.now().date()
            today_posted = posted[posted['scheduled_date'] == str(today)]
            
            # Build report
            report_lines = []
            report_lines.append(f"=== Twitter Auto-Scheduler Daily Report ===")
            report_lines.append(f"Date: {datetime.now().strftime('%Y-%m-%d')}")
            report_lines.append("")
            report_lines.append(f"✅ SUCCESSFULLY POSTED: {len(today_posted)} tweets")
            report_lines.append(f"❌ FAILED: {len(failed)} tweets")
            report_lines.append(f"⏳ PENDING: {len(pending)} tweets")
            report_lines.append("")
            
            # Top performing tweets
            if len(today_posted) > 0:
                report_lines.append("📊 Today's Posted Tweets:")
                for idx, tweet in today_posted.head(10).iterrows():
                    text = str(tweet['tweet_text'])[:50]
                    url = tweet.get('post_url', 'N/A')
                    report_lines.append(f"  • {text}... - {url}")
                report_lines.append("")
            
            # Failed tweets
            if len(failed) > 0:
                report_lines.append("⚠️ Failed Tweets Requiring Attention:")
                for idx, tweet in failed.iterrows():
                    text = str(tweet['tweet_text'])[:50]
                    tweet_id = tweet['tweet_id']
                    report_lines.append(f"  • Tweet {tweet_id}: {text}...")
                report_lines.append("")
            
            # Tomorrow's schedule
            report_lines.append(f"📅 Tomorrow's Schedule: {len(tomorrow_tweets)} tweets")
            if len(tomorrow_tweets) > 0:
                for idx, tweet in tomorrow_tweets.head(5).iterrows():
                    time = tweet['scheduled_time']
                    text = str(tweet['tweet_text'])[:50]
                    report_lines.append(f"  • {time} - {text}...")
                if len(tomorrow_tweets) > 5:
                    report_lines.append(f"  ... and {len(tomorrow_tweets) - 5} more")
            report_lines.append("")
            
            # Dashboard link
            report_lines.append(f"🔗 View Dashboard: {dashboard_url}")
            report_lines.append("")
            report_lines.append("---")
            report_lines.append("This is an automated report from Twitter Auto-Scheduler")
            
            body = "\n".join(report_lines)
            
            # Send email
            subject = f"Twitter Auto-Scheduler Daily Report - {datetime.now().strftime('%Y-%m-%d')}"
            return self.send_email(subject, body)
            
        except Exception as e:
            logger.error(f"Failed to generate daily report: {e}")
            return False
    
    def send_alert(self, subject: str, message: str) -> bool:
        """Send an alert email"""
        logger.warning(f"Sending alert: {subject}")
        return self.send_email(f"🚨 ALERT: {subject}", message)


def create_email_service(smtp_server: str, smtp_port: int, username: str,
                        password: str, from_email: str, to_email: str) -> EmailService:
    """Create email service instance"""
    return EmailService(smtp_server, smtp_port, username, password, from_email, to_email)
