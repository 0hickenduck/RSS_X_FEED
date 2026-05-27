import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from .base import Monitor
from ..history_manager import HistoryManager
from .selector_finder import SelectorFinder
from datetime import datetime
import time

class SmartCrawler(Monitor):
    def __init__(self, source_id: str, url: str):
        super().__init__(source_id, url)
        self.history = HistoryManager()
        self.finder = SelectorFinder()

    def _fetch(self) -> List[Dict[str, Any]]:
        print(f"[*] Crawling: {self.url}")
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        try:
            response = requests.get(self.url, headers=headers, timeout=10)
            response.raise_for_status()
        except Exception as e:
            print(f"[!] Error fetching homepage: {e}")
            return []

        # 1. Get Selector (AI or Cache)
        selector = self.finder.get_selector(self.source_id, response.text)
        
        # 2. Extract Links
        soup = BeautifulSoup(response.text, 'html.parser')
        links = soup.select(selector)
        
        new_items = []
        count = 0
        max_depth_fetches = 5 # Limit to top 5 new items per run to save time
        
        print(f"[*] Found {len(links)} potential links using selector: '{selector}'")

        for link in links:
            if count >= max_depth_fetches:
                break
                
            href = link.get('href')
            if not href:
                continue
                
            # Normalize URL
            if href.startswith('/'):
                # Handle relative URLs
                from urllib.parse import urljoin
                full_url = urljoin(self.url, href)
            elif href.startswith('http'):
                full_url = href
            else:
                continue
                
            # 3. Check History
            if self.history.is_visited(full_url):
                continue
            
            # 4. Fetch Detail Page
            print(f"    [+] Fetching new article: {full_url}")
            try:
                article_resp = requests.get(full_url, headers=headers, timeout=10)
                article_soup = BeautifulSoup(article_resp.text, 'html.parser')
                
                # Cleanup
                for script in article_soup(["script", "style", "nav", "footer"]):
                    script.decompose()
                
                content = article_soup.get_text(separator='\n', strip=True)
                title = article_soup.title.string if article_soup.title else link.get_text(strip=True)
                
                item = {
                    "source_id": self.source_id,
                    "title": title,
                    "url": full_url,
                    "content": content[:5000], # Limit content
                    "date": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    "id": self._generate_id(full_url)
                }
                new_items.append(item)
                self.history.add(full_url) # Mark as visited
                count += 1
                
                # Be polite
                time.sleep(1)
                
            except Exception as e:
                print(f"    [!] Failed to fetch article: {e}")
        
        return new_items
