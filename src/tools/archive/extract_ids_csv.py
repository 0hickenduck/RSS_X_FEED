import json
import re
import os

def extract_ids_to_csv(js_file_path, output_file="twitter_ids.csv"):
    """
    Extracts User IDs from following.js and saves them as a comma-separated string.
    """
    if not os.path.exists(js_file_path):
        print(f"[!] File not found: {js_file_path}")
        return

    try:
        with open(js_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Remove the window.YTD... assignment to get valid JSON
        json_content = re.sub(r'^window\.YTD\.following\.part0\s*=\s*', '', content)
        data = json.loads(json_content)
        
        ids = []
        for entry in data:
            following = entry.get('following', {})
            account_id = following.get('accountId')
            if account_id:
                ids.append(account_id)
                
        # Generate comma-separated string
        csv_string = ",".join(ids)
        
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(csv_string)
            
        print(f"[*] Successfully extracted {len(ids)} User IDs.")
        print(f"[*] Saved to: {output_file}")
        print("-" * 20)
        print(csv_string)

    except Exception as e:
        print(f"[!] Error processing file: {e}")

if __name__ == "__main__":
    archive_path = r"d:\VibeCoding\twitter-2025-12-04-5af306d04833bead8d9f47a3ac9be7e54b5f3b012628254964c5487130b3a1ae (2)\data\following.js"
    extract_ids_to_csv(archive_path)
