# Twitter Auto-Scheduler

A complete automated tweet scheduling system with a Python background agent and web dashboard.

## 🎯 Overview

This project provides a fully automated solution for scheduling and posting tweets based on a CSV schedule. It includes:

- **Python Background Agent** - Automatically posts tweets at scheduled times
- **Thread Support** - Handles multi-tweet threads with proper sequencing
- **Rate Limiting** - Respects Twitter API limits with safety buffers
- **Retry Logic** - Automatically retries failed posts
- **Email Reports** - Daily summary emails
- **Web Dashboard** - Real-time monitoring interface
- **Duplicate Detection** - Avoids posting similar content
- **Media Support** - Upload images and videos

## 🚀 Quick Start

### 1. Navigate to Backend

```bash
cd twitter-scheduler/backend
```

### 2. Install & Configure

```bash
# Run setup script
python setup.py

# Edit .env with your Twitter API credentials
nano .env

# Update tweet schedule with future dates
nano tweets_schedule.csv
```

### 3. Validate & Start

```bash
# Validate your setup
python scheduler.py validate

# Test in dry run mode
python scheduler.py test

# Start the scheduler
python scheduler.py start
```

### 4. Monitor

```bash
# Open web dashboard
python scheduler.py dashboard

# Check status
python scheduler.py status

# View logs
tail -f posting_log.txt
```

## 📁 Project Structure

```
twitter-scheduler/
├── backend/                    # Python background agent
│   ├── scheduler.py           # Main CLI entry point
│   ├── config.py              # Configuration management
│   ├── csv_handler.py         # CSV operations
│   ├── twitter_api.py         # Twitter API wrapper
│   ├── scheduler_engine.py    # Scheduling logic
│   ├── thread_manager.py      # Thread handling
│   ├── validation.py          # Validation logic
│   ├── email_service.py       # Email reports
│   ├── posting_log.py         # Logging system
│   ├── dashboard.py           # Web dashboard
│   ├── setup.py               # Installation script
│   ├── requirements.txt       # Dependencies
│   ├── README.md              # Full documentation
│   ├── QUICKSTART.md          # Quick start guide
│   └── .env.example           # Environment template
└── README.md                  # This file
```

## 📖 Documentation

- **[Backend README](backend/README.md)** - Complete documentation
- **[Quick Start Guide](backend/QUICKSTART.md)** - Get started in 5 minutes
- **[Example CSV](backend/tweets_schedule_example.csv)** - Sample tweet schedule
- **[Example Config](backend/posting_strategy_example.json)** - Sample configuration

## ✨ Features

### Core Features
- ✅ Automated tweet posting at scheduled times
- ✅ Thread handling with sequential posting
- ✅ Rate limit enforcement with safety buffer
- ✅ Retry logic (3 attempts with delays)
- ✅ Comprehensive error handling
- ✅ Thread-safe CSV operations
- ✅ Graceful shutdown

### Advanced Features
- ✅ Fuzzy duplicate detection
- ✅ Media upload (images/videos)
- ✅ Daily email reports
- ✅ Real-time web dashboard
- ✅ Dry run mode for testing
- ✅ CSV validation
- ✅ Configuration validation
- ✅ Automatic backups

## 🛠️ Requirements

- **Python 3.8+**
- **Twitter API Credentials** (Elevated Access required)
- **SMTP Credentials** (optional, for email reports)

## 📋 Commands

```bash
# Start scheduler
python scheduler.py start

# Stop scheduler
python scheduler.py stop

# Check status
python scheduler.py status

# Validate setup
python scheduler.py validate

# Test mode (dry run)
python scheduler.py test

# Open dashboard
python scheduler.py dashboard
```

## 🔧 Configuration

### Environment Variables (.env)

```env
# Twitter API (Required)
TWITTER_API_KEY=your_key
TWITTER_API_SECRET=your_secret
TWITTER_ACCESS_TOKEN=your_token
TWITTER_ACCESS_TOKEN_SECRET=your_token_secret
TWITTER_BEARER_TOKEN=your_bearer_token

# Email (Optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
EMAIL_FROM=your_email@gmail.com
EMAIL_TO=recipient@example.com
```

### CSV Format

Your `tweets_schedule.csv` should have these columns:

- `tweet_id` - Unique identifier
- `tweet_text` - Tweet content (max 280 chars)
- `scheduled_date` - Date (YYYY-MM-DD)
- `scheduled_time` - Time (HH:MM)
- `tweet_type` - "single" or "thread"
- `thread_position` - Position in thread (1, 2, 3...)
- `thread_id` - Thread identifier
- `media_url` - URL to media file (optional)
- `hashtags` - Comma-separated hashtags
- `status` - "pending", "posted", "failed", etc.
- `post_url` - Filled after posting

### Configuration File (posting_strategy.json)

Customize:
- Timezone
- Posting windows (weekday/weekend)
- Thread delay
- Rate limits
- Target hashtags
- Safety rules

See [posting_strategy_example.json](backend/posting_strategy_example.json) for full example.

## 📊 Dashboard

Access the web dashboard at `http://localhost:5000` to view:

- Real-time statistics
- Next scheduled tweet with countdown
- Recent activity
- Failed tweets
- Rate limit status
- Auto-refresh every 60 seconds

## 📧 Email Reports

Daily reports (8 PM EST) include:

- ✅ Successfully posted tweets count
- ❌ Failed tweets with reasons
- ⏳ Pending tweets for tomorrow
- 📊 Top performing tweets with URLs
- 🔗 Dashboard link

## 🔒 Security

- Never commit `.env` file to version control
- Keep Twitter API credentials secure
- Use App Passwords for Gmail (not regular password)
- Regularly rotate API keys
- Monitor Developer Portal for unusual activity

## 🐛 Troubleshooting

### Common Issues

**Invalid credentials**
- Verify credentials in `.env`
- Ensure Elevated Access on Twitter Developer Portal

**Tweets not posting**
- Check `posting_log.txt` for errors
- Verify scheduled times are in future
- Run `python scheduler.py validate`

**Dashboard won't load**
- Check port 5000 is available
- Verify CSV file exists
- Check browser console for errors

### Getting Help

1. Check `posting_log.txt` for detailed errors
2. Run `python scheduler.py validate`
3. Review [backend/README.md](backend/README.md)
4. Check Twitter API status

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions welcome! Please ensure:
- Code follows existing style
- All features are tested
- Documentation is updated
- Commit messages are clear

## 🙏 Credits

Built with:
- [Tweepy](https://www.tweepy.org/) - Twitter API wrapper
- [Flask](https://flask.palletsprojects.com/) - Web framework
- [APScheduler](https://apscheduler.readthedocs.io/) - Background scheduling
- [Pandas](https://pandas.pydata.org/) - Data manipulation

---

**Ready to automate your Twitter presence? Get started now! 🐦🚀**

For detailed documentation, see [backend/README.md](backend/README.md)
