import json
import re
import os
import time
import requests
import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

# Configuration
# We need the user's auth_token here. 
# Since we can't easily read it from the Docker env without parsing, 
# I will ask the user to provide it or try to read it from the .env file if it exists, 
# or just hardcode the one they provided earlier (d3dd082862acf0588086ec6558fa093733e230d5).
AUTH_TOKEN = os.getenv("TWITTER_AUTH_TOKEN", "")
CT0 = "" # CSRF Token, often needed for POST, but maybe not for GET? 
# Actually, for GraphQL, we usually need X-Csrf-Token (ct0) and cookie.
# But for simple ID lookups, sometimes just the auth_token cookie is enough if we hit the right endpoint.
# Let's try the 'UserByRestId' endpoint which is standard for web.

def get_headers(auth_token, ct0=""):
    return {
        "authorization": "Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA", # Standard Web Bearer
        "x-twitter-active-user": "yes",
        "x-twitter-auth-type": "OAuth2Session",
        "x-csrf-token": ct0,
        "cookie": f"auth_token={auth_token}; ct0={ct0}",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

def resolve_user_by_id(session, user_id):
    """
    Resolves a Twitter User ID to a Username using the GraphQL API.
    """
    # This is a known GraphQL endpoint for fetching user data by ID
    # We might need to fetch the queryId first, but let's try a known one or a REST endpoint if available.
    # Actually, the screen_name lookup is easier via the legacy 1.1 API if it still works with session auth.
    # Endpoint: https://api.twitter.com/1.1/users/show.json?user_id=12345
    
    url = f"https://api.twitter.com/1.1/users/show.json?user_id={user_id}"
    
    try:
        r = session.get(url)
        
        if r.status_code == 200:
            data = r.json()
            return user_id, data.get('screen_name')
        elif r.status_code == 429:
            print(f"[!] Rate limit hit for {user_id}. Sleeping...")
            time.sleep(5)
            return resolve_user_by_id(session, user_id) # Retry once
        else:
            print(f"[!] Error {r.status_code} for {user_id}: {r.text}")
            return user_id, None
            
    except Exception as e:
        print(f"[!] Exception resolving {user_id}: {e}")
        return user_id, None

def convert_archive_to_username_opml(js_file_path, output_file="twitter_username_feeds_v2.opml"):
    if not os.path.exists(js_file_path):
        print(f"[!] File not found: {js_file_path}")
        return

    print(f"[*] Reading archive file: {js_file_path}")
    
    with open(js_file_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    json_content = re.sub(r'^window\.YTD\.following\.part0\s*=\s*', '', content)
    data = json.loads(json_content)
    
    print(f"[*] Found {len(data)} entries. Starting API resolution...")
    
    session = requests.Session()
    session.headers.update(get_headers(AUTH_TOKEN))
    
    # Verify auth first
    verify_url = "https://api.twitter.com/1.1/account/verify_credentials.json"
    r = session.get(verify_url)
    if r.status_code != 200:
        print(f"[!] Auth check failed: {r.status_code} {r.text}")
        print("[!] Please update the AUTH_TOKEN in the script if it has changed.")
        # We'll try anyway, maybe some endpoints are open? Unlikely.
        # return 
    else:
        print(f"[*] Authenticated as: {r.json().get('screen_name')}")

    success_count = 0
    body = ""
    base_url = "http://localhost:1200/twitter/media"
    
    # Sequential processing to be safe with rate limits
    # 143 users is small enough.
    
    for i, entry in enumerate(data):
        following = entry.get('following', {})
        account_id = following.get('accountId')
        
        if account_id:
            uid, username = resolve_user_by_id(session, account_id)
            
            if username:
                success_count += 1
                print(f"[{i+1}/{len(data)}] Resolved {uid} -> {username}")
                
                feed_url = f"{base_url}/{username}"
                body += f'\n            <outline type="rss" text="{username}" title="{username}" xmlUrl="{feed_url}" htmlUrl="https://twitter.com/{username}"/>'
            else:
                print(f"[{i+1}/{len(data)}] Failed to resolve {uid}")
            
            # Sleep a bit to avoid hitting rate limits (900 requests / 15 min usually, but let's be safe)
            time.sleep(1) 

    print(f"[*] Resolution complete. Success: {success_count}/{len(data)}")
    
    if success_count == 0:
        print("[!] Failed to resolve any usernames.")
        return

    header = f"""<?xml version="1.0" encoding="UTF-8"?>
<opml version="1.0">
    <head>
        <title>VibeFeed Twitter Username Subscriptions (Verified)</title>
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
