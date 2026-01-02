"""
Simple Flask dashboard for monitoring the scheduler
"""
from flask import Flask, render_template_string, jsonify
from datetime import datetime
import os
from csv_handler import CSVHandler
from posting_log import get_logger

app = Flask(__name__)
logger = get_logger()

# Global CSV handler
csv_handler = None


def init_dashboard(csv_file: str = "tweets_schedule.csv"):
    """Initialize dashboard with CSV handler"""
    global csv_handler
    csv_handler = CSVHandler(csv_file)


DASHBOARD_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Twitter Auto-Scheduler Dashboard</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #f5f5f5;
            padding: 20px;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        .header {
            background: linear-gradient(135deg, #1DA1F2 0%, #0d8bd9 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .header h1 { font-size: 28px; margin-bottom: 10px; }
        .header p { opacity: 0.9; }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .stat-card h3 { color: #666; font-size: 14px; margin-bottom: 10px; }
        .stat-card .value { font-size: 32px; font-weight: bold; color: #1DA1F2; }
        .stat-card .label { color: #999; font-size: 12px; margin-top: 5px; }
        .section {
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }
        .section h2 { 
            font-size: 20px; 
            margin-bottom: 15px; 
            color: #333;
            border-bottom: 2px solid #1DA1F2;
            padding-bottom: 10px;
        }
        .tweet-item {
            padding: 15px;
            border-left: 4px solid #1DA1F2;
            background: #f9f9f9;
            margin-bottom: 10px;
            border-radius: 5px;
        }
        .tweet-item .time { color: #666; font-size: 12px; margin-bottom: 5px; }
        .tweet-item .text { color: #333; margin-bottom: 5px; }
        .tweet-item .url { font-size: 12px; }
        .tweet-item .url a { color: #1DA1F2; text-decoration: none; }
        .tweet-item .url a:hover { text-decoration: underline; }
        .status-badge {
            display: inline-block;
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 11px;
            font-weight: bold;
            text-transform: uppercase;
        }
        .status-posted { background: #4CAF50; color: white; }
        .status-pending { background: #FFC107; color: white; }
        .status-failed { background: #F44336; color: white; }
        .refresh-info {
            text-align: center;
            color: #999;
            font-size: 12px;
            margin-top: 20px;
        }
        .next-tweet {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
        }
        .next-tweet h2 { color: white; margin-bottom: 10px; }
        .countdown { font-size: 24px; font-weight: bold; margin-top: 10px; }
        .error { color: #F44336; font-weight: bold; }
        .loading { text-align: center; padding: 40px; color: #999; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🐦 Twitter Auto-Scheduler Dashboard</h1>
            <p>Real-time monitoring and analytics</p>
        </div>
        
        <div id="content">
            <div class="loading">Loading...</div>
        </div>
        
        <div class="refresh-info">
            Auto-refreshing every 60 seconds • Last updated: <span id="last-update">-</span>
        </div>
    </div>
    
    <script>
        async function fetchStatus() {
            try {
                const response = await fetch('/api/status');
                const data = await response.json();
                updateDashboard(data);
                document.getElementById('last-update').textContent = new Date().toLocaleTimeString();
            } catch (error) {
                document.getElementById('content').innerHTML = '<div class="error">Failed to load data</div>';
            }
        }
        
        function updateDashboard(data) {
            const html = `
                <div class="stats">
                    <div class="stat-card">
                        <h3>Total Tweets</h3>
                        <div class="value">${data.total_tweets}</div>
                        <div class="label">in schedule</div>
                    </div>
                    <div class="stat-card">
                        <h3>Posted Today</h3>
                        <div class="value">${data.posted_today}</div>
                        <div class="label">successfully posted</div>
                    </div>
                    <div class="stat-card">
                        <h3>Pending</h3>
                        <div class="value">${data.pending_count}</div>
                        <div class="label">waiting to post</div>
                    </div>
                    <div class="stat-card">
                        <h3>Success Rate</h3>
                        <div class="value">${data.success_rate}%</div>
                        <div class="label">overall</div>
                    </div>
                </div>
                
                ${data.next_tweet ? `
                <div class="next-tweet">
                    <h2>⏰ Next Tweet</h2>
                    <div class="text">${data.next_tweet.text}</div>
                    <div class="countdown">Scheduled: ${data.next_tweet.scheduled_time}</div>
                </div>
                ` : ''}
                
                <div class="section">
                    <h2>📊 Recent Activity</h2>
                    ${data.recent_posts.map(tweet => `
                        <div class="tweet-item">
                            <div class="time">${tweet.time}</div>
                            <div class="text">${tweet.text}</div>
                            <div class="url"><a href="${tweet.url}" target="_blank">${tweet.url}</a></div>
                        </div>
                    `).join('') || '<p>No recent activity</p>'}
                </div>
                
                ${data.failed_tweets.length > 0 ? `
                <div class="section">
                    <h2>❌ Failed Tweets</h2>
                    ${data.failed_tweets.map(tweet => `
                        <div class="tweet-item" style="border-left-color: #F44336;">
                            <div class="text">${tweet.text}</div>
                            <div class="time">Tweet ID: ${tweet.tweet_id}</div>
                        </div>
                    `).join('')}
                </div>
                ` : ''}
                
                <div class="section">
                    <h2>📈 Rate Limit Status</h2>
                    <p>This feature requires API integration</p>
                </div>
            `;
            
            document.getElementById('content').innerHTML = html;
        }
        
        // Initial load
        fetchStatus();
        
        // Auto-refresh every 60 seconds
        setInterval(fetchStatus, 60000);
    </script>
</body>
</html>
"""


@app.route('/')
@app.route('/dashboard')
def dashboard():
    """Render the dashboard"""
    return render_template_string(DASHBOARD_HTML)


@app.route('/api/status')
def api_status():
    """API endpoint for status data"""
    try:
        if not csv_handler:
            return jsonify({'error': 'CSV handler not initialized'}), 500
        
        df = csv_handler.load_tweets()
        
        # Calculate statistics
        total_tweets = len(df)
        posted = df[df['status'].str.lower() == 'posted']
        failed = df[df['status'].str.lower() == 'failed']
        pending = df[df['status'].str.lower().isin(['pending', ''])]
        
        # Today's posts
        today = datetime.now().date()
        today_posted = posted[posted['scheduled_date'] == str(today)]
        
        # Success rate
        total_attempted = len(posted) + len(failed)
        success_rate = int((len(posted) / total_attempted * 100) if total_attempted > 0 else 0)
        
        # Recent posts
        recent_posts = []
        for _, tweet in posted.tail(10).iterrows():
            recent_posts.append({
                'text': str(tweet['tweet_text'])[:100] + '...' if len(str(tweet['tweet_text'])) > 100 else str(tweet['tweet_text']),
                'url': tweet.get('post_url', '#'),
                'time': f"{tweet['scheduled_date']} {tweet['scheduled_time']}"
            })
        
        # Failed tweets
        failed_tweets = []
        for _, tweet in failed.iterrows():
            failed_tweets.append({
                'tweet_id': str(tweet['tweet_id']),
                'text': str(tweet['tweet_text'])[:100] + '...' if len(str(tweet['tweet_text'])) > 100 else str(tweet['tweet_text'])
            })
        
        # Next tweet
        next_tweet = None
        if len(pending) > 0:
            next_pending = pending.iloc[0]
            next_tweet = {
                'text': str(next_pending['tweet_text'])[:100] + '...' if len(str(next_pending['tweet_text'])) > 100 else str(next_pending['tweet_text']),
                'scheduled_time': f"{next_pending['scheduled_date']} {next_pending['scheduled_time']}"
            }
        
        return jsonify({
            'total_tweets': total_tweets,
            'posted_today': len(today_posted),
            'pending_count': len(pending),
            'failed_count': len(failed),
            'success_rate': success_rate,
            'recent_posts': recent_posts,
            'failed_tweets': failed_tweets,
            'next_tweet': next_tweet
        })
        
    except Exception as e:
        logger.error(f"Error in API status endpoint: {e}")
        return jsonify({'error': str(e)}), 500


def run_dashboard(host: str = '0.0.0.0', port: int = 5000, csv_file: str = "tweets_schedule.csv"):
    """Run the dashboard server"""
    init_dashboard(csv_file)
    logger.info(f"Starting dashboard on http://{host}:{port}")
    app.run(host=host, port=port, debug=False)


if __name__ == '__main__':
    run_dashboard()
