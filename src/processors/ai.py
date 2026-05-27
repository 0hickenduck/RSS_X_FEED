import os
import google.generativeai as genai
from typing import List, Dict, Any
from dotenv import load_dotenv
from src import config

class AISummarizer:
    def __init__(self):
        load_dotenv()
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            print("[!] Warning: GOOGLE_API_KEY not found in environment variables.")
            self.model = None
        else:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-flash-latest')

    def summarize(self, items: List[Dict[str, Any]]) -> str:
        """
        Summarizes a list of items into a digest.
        """
        if not self.model:
            return "AI Summarization skipped (No API Key)."
        
        if not items:
            return "No items to summarize."

        # Limit to top 10 items to save tokens
        items = items[:10]
        print(f"[*] Sending {len(items)} items to AI for summarization...")
        
        # Prepare prompt
        prompt = config.AI_PROMPT + "\n\n"
        
        for i, item in enumerate(items, 1):
            prompt += f"Item {i}:\n"
            prompt += f"Title: {item.get('title')}\n"
            prompt += f"Source URL: {item.get('url')}\n"
            # Truncate content to avoid token limits (simple approach)
            content = item.get('content', '')[:200] 
            prompt += f"Content: {content}\n"
            prompt += "---\n"

        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"[!] AI Error: {e}")
            return f"Error generating summary: {e}"
