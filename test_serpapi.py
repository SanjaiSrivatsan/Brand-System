"""
Quick test script for SerpApi scraper
"""
from scrapers.serpapi_scraper import SerpApiScraper
import yaml
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Load configs
config = {
    'api_key': os.getenv('SERPAPI_API_KEY'),
    'location': 'Chennai, Tamil Nadu, India'
}

with open('config/brands.yaml') as f:
    brands = yaml.safe_load(f)

# Initialize scraper
scraper = SerpApiScraper(config, brands)
print("OK: SerpApi scraper initialized")

# Test search
query = "Geetham Veg Restaurant Chennai"
print(f"\nSearching for: {query}")

results = scraper._search_serpapi(query)
if results:
    print(f"OK: Search successful!")
    print(f"  - Organic results: {len(results.get('organic_results', []))}")
    print(f"  - Knowledge graph: {'Yes' if 'knowledge_graph' in results else 'No'}")
    print(f"  - Local results: {len(results.get('local_results', []))}")
    print(f"  - Related questions: {len(results.get('related_questions', []))}")
    
    # Debug: check local results structure
    if 'local_results' in results:
        print("\nLocal results structure:")
        print(f"Type: {type(results['local_results'])}")
        import json
        print(f"Keys: {results['local_results'].keys() if isinstance(results['local_results'], dict) else 'N/A'}")
        print(f"Sample: {json.dumps(results['local_results'], indent=2)[:500]}")
    
    # Parse results
    mentions = scraper._parse_results(results, query)
    print(f"\n  - Total mentions parsed: {len(mentions)}")
    
    if mentions:
        print("\nSample mentions:")
        for i, m in enumerate(mentions[:3], 1):
            print(f"  {i}. {m['title'][:60]}...")
            print(f"     URL: {m['url']}")
else:
    print("✗ Search failed")
