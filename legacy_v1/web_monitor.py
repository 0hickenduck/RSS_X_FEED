# pip install requests beautifulsoup4
"""
Content-aware web page monitor MVP:
- Fetch target pages, clean visible text, hash, compare with last run.
- Store snippets for later AI summarization; detect keyword hits on updates.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from typing import Dict, List, Optional


# Ensure required dependencies are present; attempt auto-install if missing.
def ensure_dependencies() -> None:
    missing = []
    for module_name in ("requests", "bs4"):
        try:
            importlib.import_module(module_name)
        except ImportError:
            missing.append(module_name)
    if not missing:
        return
    print(f"[INFO] Missing dependencies: {missing}, attempting to install...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", *missing])
    except Exception as exc:  # noqa: BLE001
        print(f"[WARN] Auto-install failed: {exc}")


ensure_dependencies()

import requests  # noqa: E402
from bs4 import BeautifulSoup  # noqa: E402


# Monitoring targets; extend this list to add more pages.
MONITORED_PAGES = [
    {
        "name": "UTokyo Housing Office",
        "url": "https://www.u-tokyo.ac.jp/adm/housing-office/en/housing/shukusha/index.html",
        "type": "html_simple",
    },
    {
        "name": "JASSO News (EN)",
        "url": "https://www.jasso.go.jp/en/news/index.html",
        "type": "html_simple",
    },
    {
        "name": "Sony News Releases",
        "url": "https://www.sony.com/en/SonyInfo/News/Press/",
        "type": "html_simple",
    },
]

KEYWORDS = ["application", "dormitory", "internship", "release"]
STATE_FILE = "page_state.json"
LATEST_UPDATES_FILE = "latest_updates.json"
SNIPPET_LIMIT = 800  # characters to store for later AI use
CONTENT_LIMIT = 5000  # characters to store full content for downstream filtering/AI


# Load saved fingerprints and snippets; return empty dict if missing or unreadable.
def load_state() -> Dict[str, dict]:
    if not os.path.exists(STATE_FILE):
        return {}
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:  # noqa: BLE001
        print(f"[WARN] Failed to read state file: {exc}")
        return {}


# Persist current fingerprints, snippets, and timestamps.
def save_state(state: Dict[str, dict]) -> None:
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    except Exception as exc:  # noqa: BLE001
        print(f"[WARN] Failed to write state file: {exc}")


# Fetch page HTML with simple retries; return empty string on failure so the loop can continue.
def fetch_page(url: str, retries: int = 2, delay: float = 2.0) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36 simple-web-monitor",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.8",
    }
    last_error: Optional[str] = None
    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(url, headers=headers, timeout=20)
            resp.raise_for_status()
            return resp.text
        except Exception as exc:  # noqa: BLE001
            last_error = str(exc)
            print(f"[WARN] Fetch attempt {attempt}/{retries} failed for {url}: {exc}")
            if attempt < retries:
                time.sleep(delay)
    print(f"[ERROR] Fetch failed for {url}: {last_error}")
    return ""


# Extract visible main text: remove scripts/styles/nav/footer to reduce noise.
def extract_main_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()
    body = soup.body if soup.body else soup
    text = body.get_text(separator="\n", strip=True)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)


# Hash text content with SHA-256 for quick comparison between runs.
def calculate_fingerprint(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# Find first matched keyword (case-insensitive); return keyword or None.
def find_keyword(text: str) -> Optional[str]:
    lowered = text.lower()
    for kw in KEYWORDS:
        if kw.lower() in lowered:
            return kw
    return None


# Main loop: load state, check each page, detect updates, and save new state.
def check_pages() -> List[Dict[str, str]]:
    state = load_state()
    updates: List[Dict[str, str]] = []

    for page in MONITORED_PAGES:
        name = page.get("name", "Unknown Page")
        url = page.get("url", "")
        page_type = page.get("type", "html_simple")

        if page_type != "html_simple":
            print(f"[SKIP] Unsupported type: {page_type} -> {name}")
            continue

        print(f"[INFO] Checking: {name}")
        html = fetch_page(url)
        if not html:
            print(f"[SKIP] No content for {name}, moving on.")
            continue

        text = extract_main_text(html)
        snippet = text[:SNIPPET_LIMIT]
        content_for_ai = text[:CONTENT_LIMIT]
        new_fp = calculate_fingerprint(text)
        old_fp = state.get(name, {}).get("fingerprint")

        if new_fp != old_fp:
            now = datetime.now().isoformat(timespec="seconds")
            matched_kw = find_keyword(text)
            state[name] = {
                "url": url,
                "fingerprint": new_fp,
                "last_changed": now,
                "content_snippet": snippet,
            }
            if matched_kw:
                print(f"[UPDATE] {name} found keyword: {matched_kw} ({now}) -> {url}")
            else:
                print(f"[UPDATE] {name} (No keywords matched) ({now}) -> {url}")
            updates.append(
                {
                    "name": name,
                    "url": url,
                    "time": now,
                    "keyword": matched_kw or "",
                    "content_snippet": snippet,
                    "content_full": content_for_ai,
                }
            )
        else:
            print(f"[NO CHANGE] {name}")

    save_state(state)
    return updates


# Entry point: run checks and summarize results.
def main() -> None:
    updates = check_pages()
    try:
        with open(LATEST_UPDATES_FILE, "w", encoding="utf-8") as f:
            json.dump(updates, f, ensure_ascii=False, indent=2)
    except Exception as exc:  # noqa: BLE001
        print(f"[WARN] Failed to write latest updates file: {exc}")

    if updates:
        print(f"[SUMMARY] {len(updates)} page(s) updated this run.")
    else:
        print("[SUMMARY] No updates detected this run.")


# Placeholder for Phase 2 AI summarization hook.
def summarize_with_ai(text: str) -> str:
    """TODO: Phase 2 - send text to LLM and return summary."""
    return text


if __name__ == "__main__":
    main()
