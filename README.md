This is a [Next.js](https://nextjs.org) project bootstrapped with [`create-next-app`](https://nextjs.org/docs/app/api-reference/cli/create-next-app).

## 🐦 Twitter Auto-Scheduler

This project includes a complete **Python-based background agent** for automated tweet scheduling. The Twitter Auto-Scheduler posts tweets based on a CSV schedule with support for threads, rate limiting, retry logic, email reports, and a real-time web dashboard.

### Features
- ✅ Automated tweet posting at scheduled times
- ✅ Thread handling with proper sequencing
- ✅ Rate limiting with safety buffers
- ✅ Retry logic for failed tweets
- ✅ Media upload support (images/videos)
- ✅ Email reports
- ✅ Real-time web dashboard
- ✅ Comprehensive validation
- ✅ Dry run mode for testing

### Quick Start

```bash
cd twitter-scheduler/backend
python setup.py
# Edit .env with your Twitter API credentials
python scheduler.py validate
python scheduler.py start
```

### Documentation
- [Twitter Scheduler README](twitter-scheduler/README.md) - Overview
- [Backend Documentation](twitter-scheduler/backend/README.md) - Complete guide
- [Quick Start Guide](twitter-scheduler/backend/QUICKSTART.md) - Get started in 5 minutes
- [Usage Examples](twitter-scheduler/backend/EXAMPLES.md) - Real-world examples
- [Implementation Summary](TWITTER_SCHEDULER_IMPLEMENTATION.md) - Technical details

### CLI Commands
```bash
python scheduler.py start      # Start the scheduler
python scheduler.py stop       # Stop gracefully
python scheduler.py status     # Show status
python scheduler.py validate   # Validate setup
python scheduler.py test       # Dry run mode
python scheduler.py dashboard  # Open web dashboard
```

---

## Next.js Application

## Getting Started

First, run the development server:

```bash
npm run dev
# or
yarn dev
# or
pnpm dev
# or
bun dev
```

Open [http://localhost:3000](http://localhost:3000) with your browser to see the result.

You can start editing the page by modifying `app/page.tsx`. The page auto-updates as you edit the file.

This project uses [`next/font`](https://nextjs.org/docs/app/building-your-application/optimizing/fonts) to automatically optimize and load [Geist](https://vercel.com/font), a new font family for Vercel.

## Learn More

To learn more about Next.js, take a look at the following resources:

- [Next.js Documentation](https://nextjs.org/docs) - learn about Next.js features and API.
- [Learn Next.js](https://nextjs.org/learn) - an interactive Next.js tutorial.

You can check out [the Next.js GitHub repository](https://github.com/vercel/next.js) - your feedback and contributions are welcome!

## Deploy on Vercel

The easiest way to deploy your Next.js app is to use the [Vercel Platform](https://vercel.com/new?utm_medium=default-template&filter=next.js&utm_source=create-next-app&utm_campaign=create-next-app-readme) from the creators of Next.js.

Check out our [Next.js deployment documentation](https://nextjs.org/docs/app/building-your-application/deploying) for more details.
