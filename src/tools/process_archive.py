import json
import re
import os
import datetime

def process_archive_and_generate_opml(js_file_path, output_file="twitter_archive_feeds.opml"):
    """
    Parses the Twitter archive 'following.js' file and generates an OPML file.
    Uses the '+UserID' format supported by RSSHub.
    """
    
    if not os.path.exists(js_file_path):
        print(f"[!] File not found: {js_file_path}")
        return

    print(f"[*] Reading archive file: {js_file_path}")
    
    try:
        with open(js_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # The file starts with "window.YTD.following.part0 = ", which is not valid JSON.
        # We need to strip that prefix.
        json_content = re.sub(r'^window\.YTD\.following\.part0\s*=\s*', '', content)
        data = json.loads(json_content)
        
        print(f"[*] Found {len(data)} following entries.")
        
        # Generate OPML
        header = f"""<?xml version="1.0" encoding="UTF-8"?>
<opml version="1.0">
    <head>
        <title>VibeFeed Twitter Archive Subscriptions</title>
        <dateCreated>{datetime.datetime.now().strftime("%a, %d %b %Y %H:%M:%S %z")}</dateCreated>
    </head>
    <body>
        <outline text="Twitter Archive (VibeFeed)" title="Twitter Archive (VibeFeed)">"""

        footer = """
        </outline>
    </body>
</opml>"""

        body = ""
        base_url = "http://localhost:1200/twitter/media" # Using media-only route
        
        count = 0
        for entry in data:
            following = entry.get('following', {})
            account_id = following.get('accountId')
            user_link = following.get('userLink')
            
            if account_id:
                # RSSHub supports /twitter/user/+12345
                # For media only: /twitter/media/+12345
                feed_url = f"{base_url}/+{account_id}"
                
                # We don't have the username in following.js, only the ID.
                # We'll use "User [ID]" as the title for now.
                # The RSS reader will likely update the title once it fetches the feed.
                title = f"User {account_id}"
                
                body += f'\n            <outline type="rss" text="{title}" title="{title}" xmlUrl="{feed_url}" htmlUrl="{user_link}"/>'
                count += 1

        with open(output_file, "w", encoding="utf-8") as f:
            f.write(header + body + footer)
        
        print(f"[*] Successfully generated OPML file at: {output_file}")
        print(f"[*] Contains {count} feeds.")
        
    except Exception as e:
        print(f"[!] Error processing file: {e}")

if __name__ == "__main__":
    # Path to the uploaded archive file
    archive_path = r"d:\VibeCoding\twitter-2025-12-04-5af306d04833bead8d9f47a3ac9be7e54b5f3b012628254964c5487130b3a1ae (2)\data\following.js"
    process_archive_and_generate_opml(archive_path)
