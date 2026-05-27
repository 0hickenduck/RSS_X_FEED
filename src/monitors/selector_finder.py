import os
import json
import google.generativeai as genai
from bs4 import BeautifulSoup
from dotenv import load_dotenv

class SelectorFinder:
    def __init__(self):
        load_dotenv()
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-flash-latest')
        else:
            self.model = None
        
        self.selectors_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site_selectors.json")
        self.selectors = self._load_selectors()

    def _load_selectors(self) -> dict:
        if not os.path.exists(self.selectors_path):
            return {}
        try:
            with open(self.selectors_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}

    def _save_selectors(self):
        with open(self.selectors_path, "w", encoding="utf-8") as f:
            json.dump(self.selectors, f, indent=2)

    def get_selector(self, domain_id: str, html_content: str) -> str:
        """
        Returns the CSS selector for news links.
        If cached, returns cached value.
        If not, asks AI to find it.
        """
        if domain_id in self.selectors:
            return self.selectors[domain_id]

        if not self.model:
            print("[!] No API Key. Cannot find selector.")
            return "a" # Default fallback

        print(f"[*] Asking AI to find news selector for {domain_id}...")
        
        # Simplify HTML to save tokens (remove scripts, styles, comments)
        soup = BeautifulSoup(html_content, 'html.parser')
        for script in soup(["script", "style", "svg", "footer", "nav"]):
            script.decompose()
        
        # Get body text structure (limit length)
        clean_html = str(soup.body)[:15000] 

        prompt = f"""
        Analyze this HTML snippet from a website.
        Your goal is to identify the CSS Selector that targets the LINKS (<a> tags) to the main news articles or updates.
        
        Rules:
        1. Look for lists, news containers, or 'update' sections.
        2. Return ONLY the CSS selector string (e.g., "div.news-list > ul > li > a").
        3. Do NOT return markdown or explanations. Just the string.
        
        HTML Snippet:
        {clean_html}
        """

        try:
            response = self.model.generate_content(prompt)
            selector = response.text.strip().replace('`', '')
            print(f"[*] AI identified selector: {selector}")
            
            self.selectors[domain_id] = selector
            self._save_selectors()
            return selector
        except Exception as e:
            print(f"[!] AI Error finding selector: {e}")
            return "a" # Fallback
