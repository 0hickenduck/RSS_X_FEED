import datetime

def generate_opml(users, output_file="twitter_feeds.opml"):
    """
    Generates an OPML file for the given list of Twitter users.
    """
    header = f"""<?xml version="1.0" encoding="UTF-8"?>
<opml version="1.0">
    <head>
        <title>VibeFeed Twitter Subscriptions</title>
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
    
    for user in users:
        # Clean username just in case
        user = user.strip().replace("https://x.com/", "").replace("/", "")
        feed_url = f"{base_url}/{user}"
        # We use the username as the title
        body += f'\n            <outline type="rss" text="{user}" title="{user}" xmlUrl="{feed_url}" htmlUrl="https://x.com/{user}"/>'

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(header + body + footer)
    
    print(f"[*] Successfully generated OPML file at: {output_file}")
    print(f"[*] Contains {len(users)} feeds.")

if __name__ == "__main__":
    # Import config to get current users
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from config import TWITTER_USERS
    
    # Generate
    generate_opml(TWITTER_USERS)
