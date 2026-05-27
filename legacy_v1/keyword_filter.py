# pip install requests beautifulsoup4
"""
Keyword filtering step:
- Reads latest_updates.json produced by web_monitor.py
- Reads keywords from keywords.txt (one per line) if present; falls back to defaults.
- Filters updates where any keyword appears in the full content; captures matching lines.
- Writes filtered_updates.json for downstream AI summarization.
"""

from __future__ import annotations

import json
import os
from typing import List, Dict

KEYWORDS_FILE = "keywords.txt"  # one keyword per line
LATEST_UPDATES_FILE = "latest_updates.json"
FILTERED_UPDATES_FILE = "filtered_updates.json"
DEFAULT_KEYWORDS = ["application", "dormitory", "internship", "release"]


def load_keywords() -> List[str]:
    if not os.path.exists(KEYWORDS_FILE):
        return DEFAULT_KEYWORDS
    with open(KEYWORDS_FILE, "r", encoding="utf-8") as f:
        kws = [line.strip() for line in f if line.strip()]
    return kws or DEFAULT_KEYWORDS


def load_updates() -> List[Dict[str, str]]:
    if not os.path.exists(LATEST_UPDATES_FILE):
        print(f"[INFO] No updates file found: {LATEST_UPDATES_FILE}")
        return []
    with open(LATEST_UPDATES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def keyword_matches(text: str, keywords: List[str]) -> List[str]:
    lowered = text.lower()
    return [kw for kw in keywords if kw.lower() in lowered]


def extract_matched_lines(text: str, keywords: List[str]) -> List[str]:
    """Return lines that contain at least one keyword (case-insensitive)."""
    lines = []
    lowered_keywords = [k.lower() for k in keywords]
    for line in text.splitlines():
        l = line.strip()
        if not l:
            continue
        low = l.lower()
        if any(k in low for k in lowered_keywords):
            lines.append(l)
    return lines


def filter_updates() -> List[Dict[str, str]]:
    keywords = load_keywords()
    updates = load_updates()
    filtered = []

    for upd in updates:
        content = upd.get("content_full", "") or upd.get("content_snippet", "")
        matches = keyword_matches(content, keywords)
        if matches:
            matched_lines = extract_matched_lines(content, keywords)
            print(f"[MATCH] {upd.get('name')} -> {matches}")
            upd["matched_keywords"] = matches
            upd["matched_lines"] = matched_lines
            filtered.append(upd)
        else:
            print(f"[NO MATCH] {upd.get('name')} (kept out)")

    with open(FILTERED_UPDATES_FILE, "w", encoding="utf-8") as f:
        json.dump(filtered, f, ensure_ascii=False, indent=2)
    print(f"[SUMMARY] {len(filtered)} update(s) matched keywords.")
    return filtered


def main() -> None:
    filter_updates()


if __name__ == "__main__":
    main()
