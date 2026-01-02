#!/usr/bin/env python3
"""
Basic tests for the Twitter Auto-Scheduler
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    
    try:
        from posting_log import get_logger
        print("  ✅ posting_log")
        
        from config import Config
        print("  ✅ config")
        
        from csv_handler import CSVHandler
        print("  ✅ csv_handler")
        
        from validation import ValidationResult, validate_date_format, validate_time_format
        print("  ✅ validation")
        
        from twitter_api import TwitterAPI
        print("  ✅ twitter_api")
        
        from thread_manager import ThreadManager
        print("  ✅ thread_manager")
        
        from scheduler_engine import SchedulerEngine
        print("  ✅ scheduler_engine")
        
        from email_service import EmailService
        print("  ✅ email_service")
        
        from dashboard import app
        print("  ✅ dashboard")
        
        print("\n✅ All imports successful!\n")
        return True
        
    except Exception as e:
        print(f"\n❌ Import failed: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def test_validation_functions():
    """Test validation functions"""
    print("Testing validation functions...")
    
    try:
        from validation import validate_date_format, validate_time_format, validate_tweet_text_length
        
        # Test date validation
        assert validate_date_format("2024-01-15") == True
        assert validate_date_format("2024-13-01") == False
        assert validate_date_format("invalid") == False
        print("  ✅ Date validation")
        
        # Test time validation
        assert validate_time_format("14:30") == True
        assert validate_time_format("25:00") == False
        assert validate_time_format("invalid") == False
        print("  ✅ Time validation")
        
        # Test tweet length validation
        is_valid, length = validate_tweet_text_length("Hello world!")
        assert is_valid == True
        assert length == 12
        
        long_text = "a" * 300
        is_valid, length = validate_tweet_text_length(long_text)
        assert is_valid == False
        assert length == 300
        print("  ✅ Tweet length validation")
        
        print("\n✅ All validation tests passed!\n")
        return True
        
    except Exception as e:
        print(f"\n❌ Validation test failed: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def test_logger():
    """Test logging functionality"""
    print("Testing logger...")
    
    try:
        from posting_log import get_logger
        import tempfile
        import os
        
        # Create temp log file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.log') as f:
            log_file = f.name
        
        logger = get_logger(log_file)
        
        # Test different log levels
        logger.info("Test info message")
        logger.success("Test success message")
        logger.warning("Test warning message")
        logger.error("Test error message")
        
        # Check file was created and has content
        assert os.path.exists(log_file)
        with open(log_file, 'r') as f:
            content = f.read()
            assert "INFO" in content
            assert "SUCCESS" in content
            assert "WARNING" in content
            assert "ERROR" in content
        
        # Clean up
        os.remove(log_file)
        
        print("  ✅ Logger working correctly")
        print("\n✅ Logger test passed!\n")
        return True
        
    except Exception as e:
        print(f"\n❌ Logger test failed: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def test_csv_handler():
    """Test CSV handler"""
    print("Testing CSV handler...")
    
    try:
        from csv_handler import CSVHandler
        import tempfile
        import pandas as pd
        import os
        
        # Create temp CSV file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as f:
            csv_file = f.name
            f.write("tweet_id,tweet_text,scheduled_date,scheduled_time,tweet_type,thread_position,thread_id,media_url,hashtags,status,post_url\n")
            f.write('1,"Test tweet",2024-01-15,10:00,single,,,,"#test",pending,\n')
        
        handler = CSVHandler(csv_file)
        
        # Test loading
        df = handler.load_tweets()
        assert len(df) == 1
        assert df.iloc[0]['tweet_id'] == 1
        print("  ✅ CSV loading")
        
        # Test getting pending tweets
        pending = handler.get_pending_tweets()
        assert len(pending) == 1
        print("  ✅ Get pending tweets")
        
        # Test updating status
        handler.update_tweet_status('1', 'posted', 'https://twitter.com/test/status/123')
        df = handler.load_tweets()
        assert df.iloc[0]['status'] == 'posted'
        assert df.iloc[0]['post_url'] == 'https://twitter.com/test/status/123'
        print("  ✅ Update tweet status")
        
        # Clean up
        os.remove(csv_file)
        lock_file = csv_file + '.lock'
        if os.path.exists(lock_file):
            os.remove(lock_file)
        
        print("\n✅ CSV handler test passed!\n")
        return True
        
    except Exception as e:
        print(f"\n❌ CSV handler test failed: {e}\n")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("Twitter Auto-Scheduler Basic Tests")
    print("=" * 60 + "\n")
    
    tests = [
        ("Imports", test_imports),
        ("Validation Functions", test_validation_functions),
        ("Logger", test_logger),
        ("CSV Handler", test_csv_handler),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ {name} test crashed: {e}")
            failed += 1
    
    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60 + "\n")
    
    return failed == 0


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
