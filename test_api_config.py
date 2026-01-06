"""
Quick API Configuration Test Script
Tests Reddit and Google CSE APIs
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_reddit_api():
    """Test Reddit API configuration"""
    print("\n" + "="*60)
    print("Testing Reddit API...")
    print("="*60)
    
    client_id = os.getenv('REDDIT_CLIENT_ID', '')
    client_secret = os.getenv('REDDIT_CLIENT_SECRET', '')
    user_agent = os.getenv('REDDIT_USER_AGENT', '')
    
    if not client_id or client_id == 'your_client_id_here':
        print("[ERROR] REDDIT_CLIENT_ID not configured")
        print("   Setup: https://www.reddit.com/prefs/apps")
        return False
    
    if not client_secret or client_secret == 'your_client_secret_here':
        print("[ERROR] REDDIT_CLIENT_SECRET not configured")
        return False
    
    try:
        import praw
        reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent
        )
        
        # Test API call
        subreddit = reddit.subreddit('test')
        subreddit.id  # This will fail if auth is wrong
        
        print(f"[OK] Reddit API configured correctly!")
        print(f"   User Agent: {user_agent}")
        return True
        
    except ImportError:
        print("[ERROR] praw library not installed")
        print("   Install: pip install praw")
        return False
    except Exception as e:
        print(f"[ERROR] Reddit API error: {str(e)}")
        print("   Check your CLIENT_ID and CLIENT_SECRET")
        return False


def test_google_cse():
    """Test Google Custom Search API"""
    print("\n" + "="*60)
    print("Testing Google Custom Search API...")
    print("="*60)
    
    api_key = os.getenv('GOOGLE_CSE_API_KEY', '')
    cse_id = os.getenv('GOOGLE_CSE_ID', '')
    
    if not api_key:
        print("[ERROR] GOOGLE_CSE_API_KEY not configured")
        print("   Setup: https://console.cloud.google.com/apis/credentials")
        return False
    
    if not cse_id:
        print("[ERROR] GOOGLE_CSE_ID not configured")
        print("   Create: https://programmablesearchengine.google.com/")
        return False
    
    try:
        import requests
        
        url = "https://www.googleapis.com/customsearch/v1"
        params = {
            'key': api_key,
            'cx': cse_id,
            'q': 'test',
            'num': 1
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            search_info = data.get('searchInformation', {})
            total_results = search_info.get('totalResults', 0)
            
            print(f"[OK] Google Custom Search API working!")
            print(f"   CSE ID: {cse_id[:20]}...")
            print(f"   Test search found: {total_results} results")
            return True
        elif response.status_code == 429:
            print("[WARNING] Daily quota exceeded (100 searches/day)")
            print("   Resets at midnight PST")
            return True  # API is configured, just rate limited
        else:
            print(f"[ERROR] API error: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"[ERROR] Error testing Google CSE: {str(e)}")
        return False


def main():
    print("\n" + "="*60)
    print("Brand Intelligence System - API Configuration Test")
    print("="*60)
    
    results = {
        'reddit': test_reddit_api(),
        'google_cse': test_google_cse()
    }
    
    print("\n" + "="*60)
    print("Summary")
    print("="*60)
    
    for api, status in results.items():
        icon = "[OK]" if status else "[ERROR]"
        print(f"{icon} {api.upper()}: {'Configured' if status else 'Not Configured'}")
    
    if all(results.values()):
        print("\n[SUCCESS] All APIs configured! Ready to run:")
        print("   python run_dual_pipeline.py --free-only")
    else:
        print("\n[WARNING] Some APIs need setup. Check .env.example for required credentials")
    
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
