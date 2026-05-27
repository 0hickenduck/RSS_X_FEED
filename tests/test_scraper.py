import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.monitors.scraper import StaticSiteMonitor

def test_scraper():
    url = "https://example.com"
    monitor = StaticSiteMonitor(source_id="example_com", url=url)
    
    print(f"Testing Scraper on: {url}")
    items = monitor.fetch()
    
    assert len(items) > 0, "Failed to scrape page"
    
    item = items[0]
    print("\n✅ Scraped Item Sample:")
    print(f"Title: {item['title']}")
    print(f"Content Preview: {item['content'][:100]}...")
    
    assert "Example Domain" in item['title']
    assert len(item['content']) > 0
    
    print("\n✅ Static Site Monitor Test Passed!")

if __name__ == "__main__":
    test_scraper()
