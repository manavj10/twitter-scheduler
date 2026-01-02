# Usage Examples

Real-world examples of using the Twitter Auto-Scheduler.

## Example 1: Simple Daily Tweets

Schedule tweets throughout the day:

**tweets_schedule.csv:**
```csv
tweet_id,tweet_text,scheduled_date,scheduled_time,tweet_type,thread_position,thread_id,media_url,hashtags,status,post_url
1,"Good morning! ☀️ Starting the day with some coding.",2024-01-15,09:00,single,,,,"#DevLife",pending,
2,"Lunch break thoughts: Always write tests for your code!",2024-01-15,12:30,single,,,,"#TDD",pending,
3,"End of day wrap-up: Shipped 3 features today! 🚀",2024-01-15,17:00,single,,,,"#ProductivityWin",pending,
```

## Example 2: Tweet Thread

Post a multi-tweet thread:

**tweets_schedule.csv:**
```csv
tweet_id,tweet_text,scheduled_date,scheduled_time,tweet_type,thread_position,thread_id,media_url,hashtags,status,post_url
10,"5 tips for better code reviews (thread) 🧵",2024-01-16,10:00,thread,1,thread_tips,,,pending,
11,"1/ Be kind and constructive. Remember there's a human behind the code.",2024-01-16,10:00,thread,2,thread_tips,,,pending,
12,"2/ Focus on the code, not the coder. Use 'we' instead of 'you'.",2024-01-16,10:00,thread,3,thread_tips,,,pending,
13,"3/ Explain why, not just what. Help others learn from your feedback.",2024-01-16,10:00,thread,4,thread_tips,,,pending,
14,"4/ Ask questions instead of making demands. 'What do you think about...'",2024-01-16,10:00,thread,5,thread_tips,,,pending,
15,"5/ Praise good work! Don't just point out issues. Celebrate wins. 🎉",2024-01-16,10:00,thread,6,thread_tips,,,pending,
```

**Notes:**
- All tweets in thread have same `scheduled_time`
- `thread_position` increments: 1, 2, 3, 4, 5, 6
- Same `thread_id` for all tweets in thread
- Scheduler will post with 60-second delays between each

## Example 3: Tweets with Media

Post tweets with images:

**tweets_schedule.csv:**
```csv
tweet_id,tweet_text,scheduled_date,scheduled_time,tweet_type,thread_position,thread_id,media_url,hashtags,status,post_url
20,"Check out our new dashboard design! 🎨",2024-01-17,14:00,single,,,,https://example.com/images/dashboard.png,"#UIDesign",pending,
21,"Here's the before and after comparison:",2024-01-17,14:30,single,,,,https://example.com/images/comparison.png,,pending,
```

**Supported media:**
- Images: JPG, PNG, GIF
- Videos: MP4
- Max size: Images 5MB, Videos 512MB

## Example 4: Weekly Content Calendar

Spread content throughout the week:

**tweets_schedule.csv:**
```csv
tweet_id,tweet_text,scheduled_date,scheduled_time,tweet_type,thread_position,thread_id,media_url,hashtags,status,post_url
30,"#MotivationMonday: Start where you are. Use what you have. Do what you can.",2024-01-15,09:00,single,,,,"#MondayMotivation",pending,
31,"#TipTuesday: Use git bisect to find the commit that introduced a bug.",2024-01-16,10:00,single,,,,"#DevTips",pending,
32,"#WednesdayWisdom: Code is read much more often than it is written.",2024-01-17,11:00,single,,,,"#CleanCode",pending,
33,"#ThrowbackThursday: Remember Internet Explorer? Me neither. 😅",2024-01-18,12:00,single,,,,"#WebDev",pending,
34,"#FeatureFriday: Just shipped a new API endpoint for user authentication!",2024-01-19,14:00,single,,,,"#DevLog",pending,
```

## Example 5: Product Launch Thread

Announce a product launch with a detailed thread:

**tweets_schedule.csv:**
```csv
tweet_id,tweet_text,scheduled_date,scheduled_time,tweet_type,thread_position,thread_id,media_url,hashtags,status,post_url
40,"🚀 BIG NEWS! After 6 months of work, we're launching ProductX today! (thread)",2024-01-20,10:00,thread,1,launch,https://example.com/product-hero.png,"#ProductLaunch",pending,
41,"What is ProductX? It's an AI-powered tool that helps developers write better code.",2024-01-20,10:00,thread,2,launch,,,pending,
42,"Key features: ✅ Real-time suggestions ✅ Multiple language support ✅ Team collaboration",2024-01-20,10:00,thread,3,launch,https://example.com/features.png,,pending,
43,"We've been in beta for 3 months with 500+ users. Here's what they're saying:",2024-01-20,10:00,thread,4,launch,,,pending,
44,"'ProductX saved me 10 hours this week!' - @developer1",2024-01-20,10:00,thread,5,launch,,,pending,
45,"Try it free for 14 days: https://productx.com Special launch discount: Use code LAUNCH50",2024-01-20,10:00,thread,6,launch,,,pending,
46,"Huge thanks to our beta users and everyone who believed in us. This is just the beginning! 🙏",2024-01-20,10:00,thread,7,launch,,,pending,
```

## Example 6: Different Time Zones

**posting_strategy.json:**
```json
{
  "timezone": "America/Los_Angeles",
  "posting_windows": {
    "weekday": [
      {"start": "06:00", "end": "09:00"},
      {"start": "12:00", "end": "13:00"},
      {"start": "17:00", "end": "20:00"}
    ],
    "weekend": [
      {"start": "08:00", "end": "12:00"},
      {"start": "15:00", "end": "19:00"}
    ]
  }
}
```

**tweets_schedule.csv:**
```csv
tweet_id,tweet_text,scheduled_date,scheduled_time,tweet_type,thread_position,thread_id,media_url,hashtags,status,post_url
50,"Good morning from San Francisco! 🌉",2024-01-15,07:00,single,,,,"#SanFrancisco",pending,
51,"West coast best coast! 😎",2024-01-15,12:30,single,,,,,pending,
```

## Example 7: Content Repurposing

Share blog posts as threads:

**tweets_schedule.csv:**
```csv
tweet_id,tweet_text,scheduled_date,scheduled_time,tweet_type,thread_position,thread_id,media_url,hashtags,status,post_url
60,"New blog post: 10 JavaScript Tips Every Developer Should Know 📝 (Summary thread)",2024-01-21,14:00,thread,1,blog_js,,,pending,
61,"1. Use const and let instead of var. Block scoping prevents bugs.",2024-01-21,14:00,thread,2,blog_js,,,pending,
62,"2. Destructuring makes code cleaner: const { name, age } = user;",2024-01-21,14:00,thread,3,blog_js,,,pending,
63,"3. Spread operator is your friend: const newArray = [...oldArray, newItem];",2024-01-21,14:00,thread,4,blog_js,,,pending,
64,"Read the full post with code examples: https://blog.example.com/js-tips #JavaScript",2024-01-21,14:00,thread,5,blog_js,,,pending,
```

## Example 8: Dry Run Testing

Test your schedule without posting:

**posting_strategy.json:**
```json
{
  "timezone": "America/New_York",
  "safety_rules": {
    "avoid_duplicate_tweets": true,
    "check_similar_recent_tweets_hours": 24,
    "dry_run_mode": true
  }
}
```

**Command:**
```bash
python scheduler.py test
```

**Output:**
```
[2024-01-15 10:00:00] INFO: Scheduler started
[2024-01-15 10:00:05] WARNING: DRY RUN MODE ENABLED - No tweets will be posted
[2024-01-15 10:00:10] INFO: [DRY RUN] Would post: 'Good morning! ☀️...'
```

## Example 9: Rate Limiting

Configure conservative rate limits:

**posting_strategy.json:**
```json
{
  "rate_limits": {
    "max_tweets_per_hour": 10,
    "max_tweets_per_day": 50,
    "min_minutes_between_tweets": 5
  }
}
```

This ensures:
- Max 10 tweets per hour
- Max 50 tweets per day
- At least 5 minutes between tweets
- 20% safety buffer applied automatically

## Example 10: Email Reports

Configure daily reports:

**.env:**
```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
EMAIL_FROM=your_email@gmail.com
EMAIL_TO=your_email@gmail.com
```

**posting_strategy.json:**
```json
{
  "timezone": "America/New_York"
}
```

You'll receive daily reports at 8 PM EST with:
- Tweets posted today
- Failed tweets
- Tomorrow's schedule

## Tips & Best Practices

### 1. Schedule in Advance
```bash
# Create a full week schedule at once
# Dates: Mon-Fri
# Times: 9am, 12pm, 5pm
```

### 2. Test Threads First
```bash
# Always test thread sequences in dry run mode
python scheduler.py test
```

### 3. Monitor Regularly
```bash
# Check dashboard daily
python scheduler.py dashboard

# Review logs
tail -f posting_log.txt
```

### 4. Backup Your CSV
```bash
# Automatic backups created, but keep your own too
cp tweets_schedule.csv tweets_schedule_backup_$(date +%Y%m%d).csv
```

### 5. Validate Before Going Live
```bash
# Always validate first
python scheduler.py validate

# Check for:
# - Future dates
# - Valid times
# - Tweet length
# - Thread sequences
```

## Common Patterns

### Pattern 1: Morning-Noon-Evening Posts
```
09:00 - Morning inspiration
12:00 - Tip or tutorial
17:00 - Progress update or question
```

### Pattern 2: Weekly Theme Days
```
Monday - Motivation
Tuesday - Tips
Wednesday - Wisdom
Thursday - Throwback
Friday - Feature showcase
```

### Pattern 3: Content Mix
```
60% - Original thoughts/tips
20% - Threads/tutorials
20% - Engagement (questions/polls)
```

## Troubleshooting Examples

### Issue: Tweet Too Long

**Error in log:**
```
ERROR: Tweet 1: Text too long (285 chars, max 280)
```

**Solution:**
```csv
# Before
1,"This is a really long tweet that exceeds 280 characters and will fail to post...",2024-01-15,10:00,...

# After
1,"This is a shorter tweet that fits! More details in thread 👇",2024-01-15,10:00,thread,1,details,...
2,"Here are the additional details...",2024-01-15,10:00,thread,2,details,...
```

### Issue: Past Date

**Error in log:**
```
WARNING: Tweet 5: Scheduled time is in the past
```

**Solution:**
Update dates to future:
```csv
# Change
scheduled_date,scheduled_time
2024-01-10,10:00

# To
scheduled_date,scheduled_time
2024-01-25,10:00
```

### Issue: Incomplete Thread

**Error in log:**
```
ERROR: Thread thread_1: Incomplete sequence. Expected [1, 2, 3, 4], got [1, 2, 4]
```

**Solution:**
Add missing tweet:
```csv
# Add position 3
15,"Missing tweet",2024-01-15,10:00,thread,3,thread_1,,,pending,
```

---

**Need more examples? Check out the [README](README.md) or [QUICKSTART](QUICKSTART.md) guides!**
