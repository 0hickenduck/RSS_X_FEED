import json
import re
import os
import time
import requests
import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

def resolve_username(session, user_id):
    """
    Resolves a Twitter User ID to a Username by following the intent URL redirect.
    """
    url = f"https://twitter.com/intent/user?user_id={user_id}"
    try:
        # We don't need to actually load the page content, just the headers to see the redirect location.
        # However, Twitter might require a full request or specific headers to trigger the redirect properly.
        # Let's try a HEAD request first, or a GET with allow_redirects=True.
        # Note: Twitter often uses JS redirects or requires cookies. 
        # A simple requests.get might land on a login page or an intermediate page.
        # But let's try the most basic approach first.
        
        # Actually, without a session cookie, this might just go to login.
        # But RSSHub works by scraping, maybe we can use RSSHub's info?
        # RSSHub has a route /twitter/user/:id which we know fails.
        
        # Let's try a different approach:
        # We can use the 'guest' token flow or just try to request.
        # Given the constraints and the user's environment, let's try to use the user's AUTH_TOKEN if possible?
        # But passing auth token to this script is risky/complex.
        
        # Alternative: Use a public instance or just try the request.
        # If this fails, we might need the user to export their following list using a browser extension instead.
        
        # Let's try to just hit the URL and see if the final URL changes.
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        r = session.get(url, headers=headers, allow_redirects=True, timeout=10)
        
        # Check if we got redirected to a profile
        # URL format: https://twitter.com/username
        final_url = r.url
        if "twitter.com/intent/user" not in final_url and "twitter.com/login" not in final_url:
            # Extract username
            parts = final_url.split('/')
            if len(parts) > 3:
                username = parts[-1].split('?')[0]
                return user_id, username
        
        return user_id, None
    except Exception as e:
        print(f"[!] Error resolving {user_id}: {e}")
        return user_id, None

def convert_archive_to_username_opml(js_file_path, output_file="twitter_username_feeds.opml"):
    if not os.path.exists(js_file_path):
        print(f"[!] File not found: {js_file_path}")
        return

    print(f"[*] Reading archive file: {js_file_path}")
    
    with open(js_file_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    json_content = re.sub(r'^window\.YTD\.following\.part0\s*=\s*', '', content)
    data = json.loads(json_content)
    
    print(f"[*] Found {len(data)} entries. Starting resolution (this may take time)...")
    
    resolved_map = {}
    session = requests.Session()
    
    # We'll use a thread pool to speed this up, but keep it conservative to avoid bans
    # Actually, without cookies, Twitter might just block us.
    # Let's try a small batch first.
    
    # IMPORTANT: Since we are running in a cloud/server environment (or local agent), 
    # we might not have the cookies. 
    # Let's try to use the RSSHub instance itself to resolve? 
    # No, RSSHub is failing on ID.
    
    # Let's try to use the 'guest' token trick if possible, or just standard requests.
    # If standard requests fail, we will report back.
    
    count = 0
    success_count = 0
    
    # Prepare OPML content
    body = ""
    base_url = "http://localhost:1200/twitter/media"
    
    # For this attempt, we will try to resolve the first 5 to see if it works.
    # If it works, we do all.
    
    # Wait, the user has a `following.js` which implies they have a data export.
    # Does the data export NOT contain the username?
    # Usually `following.js` in the GDPR archive DOES contain `accountId` and `userLink`.
    # It seems Twitter removed the explicit username field in recent exports.
    
    print("[*] Attempting to resolve usernames...")
    
    # We will try to resolve ALL of them.
    # To avoid rate limits, we'll do it sequentially with a small delay if needed, 
    # or parallel if we feel lucky.
    
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = []
        for entry in data:
            following = entry.get('following', {})
            account_id = following.get('accountId')
            if account_id:
                futures.append(executor.submit(resolve_username, session, account_id))
        
        for future in as_completed(futures):
            uid, username = future.result()
            count += 1
            if username:
                success_count += 1
                print(f"[+] Resolved {uid} -> {username}")
                
                feed_url = f"{base_url}/{username}"
                body += f'\n            <outline type="rss" text="{username}" title="{username}" xmlUrl="{feed_url}" htmlUrl="https://twitter.com/{username}"/>'
            else:
                print(f"[-] Failed to resolve {uid}")
                # Fallback to ID just in case? No, ID is broken.
                # We skip or mark as failed.

    print(f"[*] Resolution complete. Success: {success_count}/{len(data)}")
    
    if success_count == 0:
        print("[!] Failed to resolve any usernames. Twitter might be blocking anonymous redirects.")
        return

    header = f"""<?xml version="1.0" encoding="UTF-8"?>
<opml version="1.0">
    <head>
        <title>VibeFeed Twitter Username Subscriptions</title>
        <dateCreated>{datetime.datetime.now().strftime("%a, %d %b %Y %H:%M:%S %z")}</dateCreated>
    </head>
    <body>
        <outline text="Twitter Media (VibeFeed)" title="Twitter Media (VibeFeed)">"""

    footer = """
        </outline>
    </body>
</opml>"""

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(header + body + footer)
    
    print(f"[*] Successfully generated OPML file at: {output_file}")

if __name__ == "__main__":
    archive_path = r"d:\VibeCoding\twitter-2025-12-04-5af306d04833bead8d9f47a3ac9be7e54b5f3b012628254964c5487130b3a1ae (2)\data\following.js"
    convert_archive_to_username_opml(archive_path)
