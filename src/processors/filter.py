from typing import List, Dict, Any

class FilterProcessor:
    def __init__(self, keywords: List[str]):
        self.keywords = [k.lower() for k in keywords]

    def filter(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filters items based on keywords.
        Returns only items that contain at least one keyword in title or content.
        """
        filtered_items = []
        print(f"[*] Filtering {len(items)} items with keywords: {self.keywords}")
        
        for item in items:
            text_to_search = (item.get('title', '') + " " + item.get('content', '')).lower()
            
            matches = [k for k in self.keywords if k in text_to_search]
            
            if matches:
                # Add metadata about what matched
                item['matched_keywords'] = matches
                filtered_items.append(item)
        
        print(f"[*] Retained {len(filtered_items)} items.")
        return filtered_items
