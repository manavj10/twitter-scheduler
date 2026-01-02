# Quick Start Guide

Get your Twitter Auto-Scheduler running in 5 minutes!

## 1. Install (2 minutes)

```bash
cd twitter-scheduler/backend
python setup.py
```

This installs all dependencies and creates example files.

## 2. Configure (2 minutes)

### Add Twitter API Credentials

Edit `.env` file:

```bash
nano .env
```

Add your Twitter API credentials:
- Get them from https://developer.twitter.com
- You need **Elevated Access** to post tweets

```env
TWITTER_API_KEY=your_key_here
TWITTER_API_SECRET=your_secret_here
TWITTER_ACCESS_TOKEN=your_token_here
TWITTER_ACCESS_TOKEN_SECRET=your_token_secret_here
TWITTER_BEARER_TOKEN=your_bearer_token_here
```

### Update Tweet Schedule

Edit `tweets_schedule.csv`:

```bash
nano tweets_schedule.csv
```

- Update `scheduled_date` to future dates (e.g., tomorrow's date)
- Update `scheduled_time` to desired times
- Modify `tweet_text` with your content

**Example:**
```csv
tweet_id,tweet_text,scheduled_date,scheduled_time,tweet_type,...
1,"Hello Twitter! 👋",2024-01-20,10:00,single,...
```

## 3. Validate (30 seconds)

Test your configuration:

```bash
python scheduler.py validate
```

This checks:
- ✅ Twitter credentials are valid
- ✅ CSV format is correct
- ✅ Tweet texts are under 280 characters
- ✅ Dates and times are valid
- ✅ Configuration is valid

## 4. Test Run (30 seconds)

Do a dry run (simulates posting without actually tweeting):

```bash
python scheduler.py test
```

Press Ctrl+C to stop after observing the output.

## 5. Go Live! (Done!)

Start the scheduler:

```bash
python scheduler.py start
```

The scheduler will:
- ✅ Check for pending tweets every 5 minutes
- ✅ Post tweets at their scheduled times
- ✅ Handle threads automatically
- ✅ Respect rate limits
- ✅ Log everything to `posting_log.txt`
- ✅ Send daily email reports (if configured)

## Monitoring

### Check Status

```bash
python scheduler.py status
```

### View Dashboard

```bash
python scheduler.py dashboard
```

Opens web interface at http://localhost:5000

### View Logs

```bash
tail -f posting_log.txt
```

## Stopping

```bash
python scheduler.py stop
```

## Common Commands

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

## Troubleshooting

### "Invalid credentials"
- Double-check credentials in `.env`
- Ensure you have Elevated Access on Twitter Developer Portal

### "CSV file not found"
- Make sure `tweets_schedule.csv` exists
- Copy from example: `cp tweets_schedule_example.csv tweets_schedule.csv`

### Tweets not posting
- Check `posting_log.txt` for errors
- Ensure scheduled times are in the future
- Run `python scheduler.py validate`

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Configure email reports (optional)
- Customize `posting_strategy.json` for your needs
- Schedule more tweets!

## Support

- Check logs: `posting_log.txt`
- Validate setup: `python scheduler.py validate`
- Review [README.md](README.md) for detailed help

---

**You're all set! Happy tweeting! 🐦🚀**
