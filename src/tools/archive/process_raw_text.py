import re
import datetime

def generate_opml_from_raw_text(input_file="raw_twitter_list.txt", output_file="twitter_manual_feeds.opml"):
    """
    Parses raw text containing Twitter handles (starting with @) and generates an OPML file.
    """
    
    try:
        with open(input_file, "r", encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        print(f"[!] Input file not found: {input_file}")
        return

    # Regex to find handles starting with @
    # Handles can contain alphanumeric characters and underscores.
    # We ignore handles that look like email addresses (containing .)
    # We also ignore common false positives if any.
    
    # Pattern: @ followed by 1-15 alphanumeric/underscore characters
    # But sometimes people put @username in their bio.
    # The list format seems to be:
    # Name
    # @handle
    # Bio...
    
    # So we should look for lines that start with @ or contain @handle
    
    usernames = set()
    
    # Simple regex for handles
    matches = re.findall(r'@([a-zA-Z0-9_]{1,15})', content)
    
    for handle in matches:
        # Filter out likely non-username matches (e.g. email parts if regex was too loose, though [a-zA-Z0-9_] excludes dots)
        # Also filter out specific keywords if they appear as handles (unlikely with this regex)
        if handle.lower() not in ['gmail', 'yahoo', 'hotmail', 'outlook']:
            usernames.add(handle)

    print(f"[*] Found {len(usernames)} unique usernames.")
    
    # Generate OPML
    header = f"""<?xml version="1.0" encoding="UTF-8"?>
<opml version="1.0">
    <head>
        <title>VibeFeed Twitter Manual Subscriptions</title>
        <dateCreated>{datetime.datetime.now().strftime("%a, %d %b %Y %H:%M:%S %z")}</dateCreated>
    </head>
    <body>
        <outline text="Twitter Media (VibeFeed)" title="Twitter Media (VibeFeed)">"""

    footer = """
        </outline>
    </body>
</opml>"""

    body = ""
    base_url = "http://localhost:1200/twitter/media"
    
    for user in sorted(usernames):
        feed_url = f"{base_url}/{user}"
        body += f'\n            <outline type="rss" text="{user}" title="{user}" xmlUrl="{feed_url}" htmlUrl="https://twitter.com/{user}"/>'

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(header + body + footer)
    
    print(f"[*] Successfully generated OPML file at: {output_file}")

if __name__ == "__main__":
    generate_opml_from_raw_text(r"d:\VibeCoding\raw_twitter_list.txt")
