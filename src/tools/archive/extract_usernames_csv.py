import re

def extract_usernames_to_csv(input_file="twitter_manual_feeds.opml", output_file="twitter_usernames_csv.txt"):
    """
    Extracts usernames from the OPML file and saves them as a comma-separated string.
    """
    try:
        with open(input_file, "r", encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        print(f"[!] Input file not found: {input_file}")
        return

    # Regex to extract the 'text' attribute which contains the username in our generated OPML
    # <outline type="rss" text="username" ...
    usernames = re.findall(r'text="([^"]+)"', content)
    
    # Filter out the main title "Twitter Media (VibeFeed)"
    filtered_usernames = [u for u in usernames if u != "Twitter Media (VibeFeed)"]
    
    # Join with commas
    csv_string = ",".join(filtered_usernames)
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(csv_string)
        
    print(f"[*] Successfully extracted {len(filtered_usernames)} usernames.")
    print(f"[*] Saved to: {output_file}")
    print("-" * 20)
    print(csv_string) # Print to console for easy copying

if __name__ == "__main__":
    extract_usernames_to_csv(r"d:\VibeCoding\twitter_manual_feeds.opml")
