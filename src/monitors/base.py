from abc import ABC, abstractmethod
from typing import List, Dict, Any
import hashlib

class Monitor(ABC):
    """Abstract base class for all monitors (RSS, Scraper, API)."""

    def __init__(self, source_id: str, url: str):
        self.source_id = source_id
        self.url = url

    def fetch(self) -> List[Dict[str, Any]]:
        """
        Public method to fetch data with automatic retries.
        """
        max_retries = 3
        for attempt in range(max_retries):
            try:
                return self._fetch()
            except Exception as e:
                print(f"[!] Error fetching {self.url} (Attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(2 ** attempt) # Exponential backoff
                else:
                    print(f"[!!] Failed to fetch {self.url} after {max_retries} attempts.")
                    return []

    @abstractmethod
    def _fetch(self) -> List[Dict[str, Any]]:
        """
        Actual implementation of fetching data.
        """
        pass

    def _generate_id(self, content: str) -> str:
        """Generates a unique hash for content to track duplicates."""
        return hashlib.md5(content.encode('utf-8')).hexdigest()
