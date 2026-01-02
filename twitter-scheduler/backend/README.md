# Twitter Auto-Scheduler Backend

A Python-based background agent that automatically posts tweets based on a CSV schedule. Features include thread handling, rate limiting, duplicate detection, retry logic, email reports, and a real-time dashboard.

## Features

- ✅ **Automated Tweet Posting** - Posts tweets at scheduled times (±2 min tolerance)
- 🧵 **Thread Support** - Handles tweet threads with configurable delays
- 🔒 **Rate Limiting** - Respects Twitter API limits with 20% safety buffer
- 🔄 **Retry Logic** - Automatically retries failed tweets (3 attempts with 5-min delays)
- 📧 **Email Reports** - Daily summary reports at 8 PM EST
- 📊 **Real-time Dashboard** - Web-based monitoring interface
- 🔍 **Duplicate Detection** - Fuzzy matching to avoid similar tweets
- 📝 **Comprehensive Logging** - All operations logged to `posting_log.txt`
- 🎯 **CSV Validation** - Pre-flight checks for dates, times, URLs, and content
- 🌐 **Media Support** - Upload images and videos with tweets
- 🧪 **Dry Run Mode** - Test without actually posting tweets

## Prerequisites

- **Python 3.8 or higher**
- **Twitter API credentials** (API key, API secret, access token, access token secret)
  - Get them from [developer.twitter.com](https://developer.twitter.com)
  - You need **Elevated Access** for posting tweets
- **SMTP credentials** (optional, for email reports)

## Installation

### Quick Setup

1. Clone or navigate to the backend directory:
   ```bash
   cd twitter-scheduler/backend
   ```

2. Run the setup script:
   ```bash
   python setup.py
   ```

   This will:
   - Check Python version
   - Install all dependencies
   - Create `.env` file from template
   - Copy example files

### Manual Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Create `.env` file:
   ```bash
   cp .env.example .env
   ```

3. Edit `.env` and add your credentials:
   ```bash
   nano .env
   ```

4. Copy example files:
   ```bash
   cp tweets_schedule_example.csv tweets_schedule.csv
   cp posting_strategy_example.json posting_strategy.json
   ```

## Configuration

### 1. Environment Variables (.env)

Edit `.env` file with your credentials:

```env
# Twitter API Credentials (Required)
TWITTER_API_KEY=your_api_key_here
TWITTER_API_SECRET=your_api_secret_here
TWITTER_ACCESS_TOKEN=your_access_token_here
TWITTER_ACCESS_TOKEN_SECRET=your_access_token_secret_here
TWITTER_BEARER_TOKEN=your_bearer_token_here

# Email Configuration (Optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password_here
EMAIL_FROM=your_email@gmail.com
EMAIL_TO=recipient@example.com
```

**Note for Gmail:** 
- Use an [App Password](https://support.google.com/accounts/answer/185833) instead of your regular password
- Enable 2-factor authentication first

### 2. CSV File (tweets_schedule.csv)

Format your tweets in CSV with these columns:

| Column | Description | Example |
|--------|-------------|---------|
| `tweet_id` | Unique identifier | `1` |
| `tweet_text` | Tweet content (max 280 chars) | `Hello world! #TechTwitter` |
| `scheduled_date` | Date in YYYY-MM-DD | `2024-01-15` |
| `scheduled_time` | Time in HH:MM (24h) | `14:30` |
| `tweet_type` | `single` or `thread` | `single` |
| `thread_position` | Position in thread (1, 2, 3...) | `1` |
| `thread_id` | Thread identifier | `thread_1` |
| `media_url` | URL to image/video (optional) | `https://example.com/image.jpg` |
| `hashtags` | Comma-separated hashtags | `#Tech,#AI` |
| `status` | Leave empty or `pending` | `pending` |
| `post_url` | Auto-filled after posting | `` |

**Example CSV:**
```csv
tweet_id,tweet_text,scheduled_date,scheduled_time,tweet_type,thread_position,thread_id,media_url,hashtags,status,post_url
1,"Just shipped a new feature! 🚀",2024-01-15,09:30,single,,,,"#TechTwitter",pending,
2,"Here's a thread 🧵",2024-01-15,14:00,thread,1,thread_1,,,pending,
3,"First point in thread...",2024-01-15,14:00,thread,2,thread_1,,,pending,
```

### 3. Configuration File (posting_strategy.json)

Customize posting behavior:

```json
{
  "timezone": "America/New_York",
  "posting_windows": {
    "weekday": [
      {"start": "09:00", "end": "12:00"},
      {"start": "14:00", "end": "18:00"}
    ],
    "weekend": [
      {"start": "10:00", "end": "20:00"}
    ]
  },
  "thread_delay_seconds": 60,
  "rate_limits": {
    "max_tweets_per_hour": 50,
    "max_tweets_per_day": 500,
    "min_minutes_between_tweets": 1
  },
  "target_communities": {
    "hashtags": ["#TechTwitter", "#DevCommunity"],
    "max_hashtags_per_tweet": 3
  },
  "safety_rules": {
    "avoid_duplicate_tweets": true,
    "check_similar_recent_tweets_hours": 24,
    "dry_run_mode": false
  }
}
```

## Usage

The scheduler provides several CLI commands:

### Start the Scheduler

```bash
python scheduler.py start
```

This will:
- Validate configuration and CSV
- Start checking for pending tweets every 5 minutes
- Post tweets at their scheduled times
- Send daily reports at 8 PM EST
- Run until you stop it

### Stop the Scheduler

```bash
python scheduler.py stop
```

Gracefully stops the scheduler and saves state.

### Check Status

```bash
python scheduler.py status
```

Shows:
- Whether scheduler is running
- Number of posted/failed/pending tweets
- Configuration summary

### Validate Files

```bash
python scheduler.py validate
```

Runs validation checks without posting:
- Date/time formats
- Tweet text length (max 280 chars)
- Media URLs accessibility
- Thread sequence completeness
- Duplicate detection
- Configuration validity

### Test Mode (Dry Run)

```bash
python scheduler.py test
```

Simulates posting without actually sending tweets to Twitter. Great for testing your setup.

### Open Dashboard

```bash
python scheduler.py dashboard
```

Launches web dashboard at `http://localhost:5000` showing:
- Real-time statistics
- Next scheduled tweet with countdown
- Recent activity
- Failed tweets
- Rate limit status
- Auto-refreshes every 60 seconds

## How It Works

### Scheduling Logic

1. **Polling**: Checks CSV every 5 minutes for pending tweets
2. **Time Matching**: Posts tweets when current time matches scheduled time (±2 min tolerance)
3. **Rate Limiting**: Enforces max tweets/hour and tweets/day with 20% safety buffer
4. **Duplicate Detection**: Uses fuzzy matching to avoid posting similar content

### Thread Handling

For tweet threads:
1. Detects first tweet in thread (thread_position = 1)
2. Posts tweets in sequence
3. Waits `thread_delay_seconds` between each tweet
4. Sets `in_reply_to_id` to create thread chain
5. Updates all tweet URLs in CSV after posting

### Error Handling

- **Rate Limit**: Waits and retries after 5 minutes
- **Duplicate Tweet**: Marks as duplicate, skips
- **Media Upload Error**: Retries without media, then skips
- **Network Error**: Retries up to 3 times with 5-min delays
- **Invalid Credentials**: Stops immediately, logs error

### Email Reports

Daily reports (8 PM EST) include:
- ✅ Successfully posted tweets count
- ❌ Failed tweets with reasons
- ⏳ Pending tweets for tomorrow
- 📊 Top performing tweets with URLs
- 🔗 Link to dashboard

## File Structure

```
backend/
├── scheduler.py              # Main CLI entry point
├── config.py                 # Configuration loading
├── csv_handler.py           # CSV operations with locking
├── twitter_api.py           # Twitter API wrapper
├── scheduler_engine.py      # Scheduling logic
├── thread_manager.py        # Thread handling
├── validation.py            # CSV and config validation
├── email_service.py         # Email reports
├── posting_log.py           # Logging system
├── dashboard.py             # Web dashboard
├── setup.py                 # Installation script
├── requirements.txt         # Python dependencies
├── .env                     # Your credentials (not committed)
├── .env.example             # Template for .env
├── tweets_schedule.csv      # Your tweet schedule
├── posting_strategy.json    # Your configuration
├── posting_log.txt          # Auto-generated log file
└── README.md                # This file
```

## Logging

All operations are logged to `posting_log.txt`:

```
[2024-01-15 09:30:15] INFO: Scheduler started
[2024-01-15 09:30:20] SUCCESS: Posted tweet_id 1: https://twitter.com/...
[2024-01-15 09:35:00] WARNING: Rate limit approaching: 45/50 tweets this hour
[2024-01-15 10:00:00] ERROR: Failed to post tweet_id 5 - network error
[2024-01-15 10:05:00] RETRY: Retrying tweet_id 5 (attempt 1/3)
```

Logs include:
- Timestamp
- Level (INFO, SUCCESS, WARNING, ERROR)
- Detailed messages
- Tweet IDs and URLs

## Troubleshooting

### "Invalid credentials" error

- Double-check your Twitter API credentials in `.env`
- Ensure you have **Elevated Access** on Twitter Developer Portal
- Regenerate tokens if needed

### "CSV file not found"

- Make sure `tweets_schedule.csv` exists in the backend directory
- Or specify a different path: `python scheduler.py start --csv /path/to/file.csv`

### Tweets not posting

- Check `posting_log.txt` for errors
- Verify scheduled times are in the future
- Ensure rate limits aren't exceeded
- Check if dry_run_mode is enabled in config

### Media upload fails

- Verify media URL is publicly accessible
- Check file size (Twitter limits: images 5MB, videos 512MB)
- Ensure URL returns 200 status code

### Email reports not sending

- Verify SMTP credentials in `.env`
- For Gmail, use App Password (not regular password)
- Check firewall/network allows SMTP connections

### Dashboard won't load

- Check if port 5000 is available
- Verify `tweets_schedule.csv` exists and is readable
- Check browser console for errors

## Best Practices

1. **Test First**: Always run `validate` and `test` before going live
2. **Start Small**: Test with a few tweets before scheduling hundreds
3. **Monitor Logs**: Regularly check `posting_log.txt` for issues
4. **Backup CSV**: Keep backups of your CSV (auto-backups are created)
5. **Respect Limits**: Don't set rate limits higher than Twitter allows
6. **Review Posts**: Check dashboard regularly to ensure tweets posted correctly
7. **Update Dates**: Keep scheduled dates in the future
8. **Thread Carefully**: Ensure thread sequences are complete before posting

## Security Notes

- **Never commit `.env` file** to version control
- Keep your Twitter API credentials secure
- Use App Passwords for email (not your main password)
- Regularly rotate API keys and tokens
- Monitor unusual activity in Twitter Developer Portal

## Rate Limits

Twitter API limits (as of 2024):
- **Free tier**: Very limited, not recommended
- **Basic tier**: Limited posting capabilities
- **Elevated tier**: ~300 tweets per 3 hours

This scheduler applies a **20% safety buffer** to your configured limits to avoid hitting Twitter's hard limits.

## Support

For issues or questions:
1. Check `posting_log.txt` for error details
2. Run validation: `python scheduler.py validate`
3. Review this README carefully
4. Check Twitter API status: [status.twitterapi.com](https://status.twitterapi.com)

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Please ensure:
- Code follows existing style
- All features are tested
- Documentation is updated
- Commit messages are clear

---

**Happy Tweeting! 🐦**
