import datetime

def generate_test_opml(output_file="twitter_test_ids.opml"):
    """
    Generates a small OPML file with 2 ID-based feeds for testing.
    """
    header = f"""<?xml version="1.0" encoding="UTF-8"?>
<opml version="1.0">
    <head>
        <title>VibeFeed Test IDs</title>
        <dateCreated>{datetime.datetime.now().strftime("%a, %d %b %Y %H:%M:%S %z")}</dateCreated>
    </head>
    <body>
        <outline text="Twitter Test IDs" title="Twitter Test IDs">"""

    footer = """
        </outline>
    </body>
</opml>"""

    # Two IDs from your list:
    # 1500738655052496901
    # 3364753574
    test_ids = ["1500738655052496901", "3364753574"]
    
    body = ""
    base_url = "http://localhost:1200/twitter/media"
    
    for uid in test_ids:
        feed_url = f"{base_url}/+{uid}"
        title = f"Test User {uid}"
        body += f'\n            <outline type="rss" text="{title}" title="{title}" xmlUrl="{feed_url}" htmlUrl="https://twitter.com/intent/user?user_id={uid}"/>'

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(header + body + footer)
    
    print(f"[*] Successfully generated TEST OPML file at: {output_file}")

if __name__ == "__main__":
    generate_test_opml()
