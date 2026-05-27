import requests
from bs4 import BeautifulSoup
import time
import os

class TwitterFollowerScraper:
    """
    A simple tool to scrape your following list from an HTML file.
    Since scraping Twitter directly is hard, the easiest way is:
    1. Open your 'Following' page in Chrome.
    2. Scroll down to load everyone.
    3. Right click -> Save As -> 'twitter_following.html'.
    4. Run this script to extract usernames.
    """
    def __init__(self, html_path: str):
        self.html_path = html_path

    def extract_users(self):
        if not os.path.exists(self.html_path):
            print(f"[!] File not found: {self.html_path}")
            return []

        with open(self.html_path, 'r', encoding='utf-8') as f:
            soup = BeautifulSoup(f, 'html.parser')

        users = set()
        # Look for links that look like user profiles (e.g., href="/username")
        # This selector depends on Twitter's current obfuscated class names, 
        # but usually the 'href' is stable.
        for link in soup.find_all('a', href=True):
            href = link['href']
            # Simple heuristic: Usernames start with / and have no other slashes (usually)
            # And exclude standard pages like /home, /explore
            if href.startswith('/') and href.count('/') == 1:
                username = href[1:]
                if username not in ['home', 'explore', 'notifications', 'messages', 'bookmarks', 'profile']:
                    users.add(username)
        
        print(f"[*] Extracted {len(users)} unique usernames.")
        return list(users)

if __name__ == "__main__":
    # Example usage
    scraper = TwitterFollowerScraper("twitter_following.html")
    users = scraper.extract_users()
    print(users[:10]) # Print first 10
