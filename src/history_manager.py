import json
import os
import time
from typing import Set, Dict, Union

class HistoryManager:
    def __init__(self, file_path: str = "history.json", retention_days: int = 90):
        self.file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), file_path)
        self.retention_days = retention_days
        # self.history is now a Dict[url, timestamp]
        self.history: Dict[str, float] = self._load_history()
        self._cleanup_old_records()

    def _load_history(self) -> Dict[str, float]:
        if not os.path.exists(self.file_path):
            return {}
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                
            # Compatibility handling for legacy format (List/Set of strings)
            if isinstance(data, list):
                current_time = time.time()
                # Treat existing legacy records as "new" to avoid immediate deletion, 
                # or set to very old if we wanted to clear them. 
                # Let's set them to now to be safe.
                return {url: current_time for url in data}
            elif isinstance(data, dict):
                return data
            else:
                return {}
        except Exception as e:
            print(f"[!] Error loading history: {e}")
            return {}

    def save_history(self):
        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(self.history, f, indent=2)
        except Exception as e:
            print(f"[!] Error saving history: {e}")

    def is_visited(self, url: str) -> bool:
        return url in self.history

    def add(self, url: str):
        self.history[url] = time.time()
        self.save_history()

    def _cleanup_old_records(self):
        """Removes records older than retention_days"""
        if not self.history:
            return
            
        current_time = time.time()
        retention_seconds = self.retention_days * 24 * 3600
        initial_count = len(self.history)
        
        # Filter keep only records within retention period
        self.history = {
            url: timestamp 
            for url, timestamp in self.history.items() 
            if (current_time - timestamp) < retention_seconds
        }
        
        removed_count = initial_count - len(self.history)
        if removed_count > 0:
            print(f"[*] History cleanup: Removed {removed_count} old records.")
            self.save_history()

