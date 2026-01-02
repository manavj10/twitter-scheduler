"""
Setup script for Twitter Auto-Scheduler
"""
import os
import sys
import subprocess
import shutil


def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")


def check_python_version():
    """Check if Python version is 3.8+"""
    print_header("Checking Python Version")
    
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Error: Python 3.8 or higher is required")
        sys.exit(1)
    
    print("✅ Python version is compatible")


def install_dependencies():
    """Install required Python packages"""
    print_header("Installing Dependencies")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("\n✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error installing dependencies: {e}")
        sys.exit(1)


def setup_env_file():
    """Create .env file from .env.example"""
    print_header("Setting Up Environment Variables")
    
    if os.path.exists('.env'):
        print("⚠️  .env file already exists")
        response = input("Do you want to overwrite it? (y/N): ").strip().lower()
        if response != 'y':
            print("Skipping .env setup")
            return
    
    if os.path.exists('.env.example'):
        shutil.copy('.env.example', '.env')
        print("✅ Created .env file from .env.example")
        print("\n⚠️  IMPORTANT: Edit .env file and add your Twitter API credentials and SMTP settings")
    else:
        print("❌ .env.example file not found")


def setup_example_files():
    """Copy example files if they don't exist"""
    print_header("Setting Up Example Files")
    
    # Copy example CSV if needed
    if not os.path.exists('tweets_schedule.csv'):
        if os.path.exists('tweets_schedule_example.csv'):
            shutil.copy('tweets_schedule_example.csv', 'tweets_schedule.csv')
            print("✅ Created tweets_schedule.csv from example")
        else:
            print("⚠️  tweets_schedule_example.csv not found")
    else:
        print("ℹ️  tweets_schedule.csv already exists")
    
    # Copy example config if needed
    if not os.path.exists('posting_strategy.json'):
        if os.path.exists('posting_strategy_example.json'):
            shutil.copy('posting_strategy_example.json', 'posting_strategy.json')
            print("✅ Created posting_strategy.json from example")
        else:
            print("⚠️  posting_strategy_example.json not found")
    else:
        print("ℹ️  posting_strategy.json already exists")


def make_scheduler_executable():
    """Make scheduler.py executable"""
    print_header("Making Scheduler Executable")
    
    try:
        os.chmod('scheduler.py', 0o755)
        print("✅ scheduler.py is now executable")
    except Exception as e:
        print(f"⚠️  Could not make scheduler.py executable: {e}")


def print_next_steps():
    """Print next steps for the user"""
    print_header("Setup Complete!")
    
    print("Next steps:")
    print("\n1. Edit .env file and add your credentials:")
    print("   - Twitter API credentials (from developer.twitter.com)")
    print("   - SMTP settings for email reports (optional)")
    
    print("\n2. Edit tweets_schedule.csv:")
    print("   - Add your tweets with scheduled dates and times")
    print("   - Update dates to future dates")
    
    print("\n3. Edit posting_strategy.json:")
    print("   - Customize posting windows, rate limits, and safety rules")
    
    print("\n4. Validate your setup:")
    print("   $ python scheduler.py validate")
    
    print("\n5. Test in dry run mode:")
    print("   $ python scheduler.py test")
    
    print("\n6. Start the scheduler:")
    print("   $ python scheduler.py start")
    
    print("\n7. Monitor with the dashboard:")
    print("   $ python scheduler.py dashboard")
    
    print("\n📚 For more information, see README.md")
    print()


def main():
    """Main setup function"""
    print("\n" + "🐦" * 20)
    print("  Twitter Auto-Scheduler Setup")
    print("🐦" * 20)
    
    # Run setup steps
    check_python_version()
    install_dependencies()
    setup_env_file()
    setup_example_files()
    make_scheduler_executable()
    print_next_steps()


if __name__ == '__main__':
    main()
