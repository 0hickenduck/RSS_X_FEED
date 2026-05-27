import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from .base import Monitor
from datetime import datetime

class StaticSiteMonitor(Monitor):
    def _fetch(self) -> List[Dict[str, Any]]:
        print(f"[*] Scraping static site: {self.url}")
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        try:
            response = requests.get(self.url, headers=headers, timeout=10)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"[!] Error fetching {self.url}: {e}")
            return []

        soup = BeautifulSoup(response.text, 'html.parser')
        
        # NOTE: This is a generic scraper. For specific sites, we might need 
        # specific selectors. For now, we'll try to grab the main body text 
        # or specific article tags if possible.
        
        # Strategy: Look for common article containers or just dump body text
        # For the MVP, let's treat the whole page as one "item" if it's a static page,
        # OR try to find list items if it's a news feed.
        
        # Let's assume we are looking for a "Change" in the whole page text for now,
        # but to fit the Monitor interface, we return one item representing the page state.
        
        # Better approach for MVP: Extract title and main text.
        title = soup.title.string if soup.title else "No Title"
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
            
        text = soup.get_text(separator='\n', strip=True)
        
        # We return the whole page as one item. 
        # In a real scraper, we would parse list items (e.g., <li> or <article>).
        # But since this is a generic base, let's return the page content.
        
        item = {
            "source_id": self.source_id,
            "title": title,
            "url": self.url,
            "content": text[:5000], # Limit content size for now
            "date": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "id": self._generate_id(text) # ID changes if content changes
        }
        
        print(f"[*] Scraped page. Content length: {len(text)}")
        return [item]
