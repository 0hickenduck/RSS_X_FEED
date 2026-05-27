# pip install requests beautifulsoup4
"""
Monitor archetypes library:
- Simple monitor: fetch single page, clean text, hash compare.
- List monitor: fetch list page, find new links via selector, drill into new links.
"""

from __future__ import annotations

import hashlib
import time
from datetime import datetime
from typing import Dict, List, Tuple
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


# Shared helpers ------------------------------------------------------------

def fetch_page(url: str, retries: int = 2, delay: float = 2.0) -> str:
    """Fetch URL with simple retries; return empty string on failure."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36 vibe-monitor",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.8",
    }
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(url, headers=headers, timeout=20)
            resp.raise_for_status()
            return resp.text
        except Exception as exc:  # noqa: BLE001
            last_error = str(exc)
            print(f"[WARN] 获取失败 {attempt}/{retries}: {url} -> {exc}")
            if attempt < retries:
                time.sleep(delay)
    print(f"[ERROR] 获取失败: {url} -> {last_error}")
    return ""


def extract_main_text(html: str) -> str:
    """Strip script/style/nav/footer and return clean text."""
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()
    body = soup.body if soup.body else soup
    text = body.get_text(separator="\n", strip=True)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return "\n".join(lines)


def calculate_fingerprint(text: str) -> str:
    """Return SHA-256 hex digest of text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# Archetype: Simple Monitor -------------------------------------------------

def run_simple_monitor(name: str, url: str, state: Dict[str, str]) -> Tuple[Dict[str, str], List[Dict[str, str]]]:
    """
    Fetch single page, compare hash, return updated state and updates list.
    Updates list contains entries when content changed.
    """
    updates: List[Dict[str, str]] = []
    html = fetch_page(url)
    if not html:
        print(f"[跳过] {name} 无法获取内容")
        return state, updates

    text = extract_main_text(html)
    new_fp = calculate_fingerprint(text)
    old_fp = state.get("fingerprint")

    if new_fp != old_fp:
        now = datetime.now().isoformat(timespec="seconds")
        state = {
            "url": url,
            "fingerprint": new_fp,
            "last_changed": now,
        }
        print(f"[UPDATE] {name} 有更新！({now})")
        updates.append({"name": name, "url": url, "time": now})
    else:
        print(f"[OK] {name} 无变化")

    return state, updates


# Archetype: List Monitor ---------------------------------------------------

def run_list_monitor(
    name: str,
    url: str,
    link_selector: str,
    state: Dict[str, object],
) -> Tuple[Dict[str, object], List[Dict[str, str]]]:
    """
    Fetch list page, find new links by selector, drill into new links for text.
    State keeps track of seen_links; returns updates for newly discovered links.
    """
    updates: List[Dict[str, str]] = []
    seen_links: List[str] = state.get("seen_links", []) if isinstance(state, dict) else []

    html = fetch_page(url)
    if not html:
        print(f"[跳过] {name} 列表页获取失败")
        return state, updates

    soup = BeautifulSoup(html, "html.parser")
    anchors = soup.select(link_selector) if link_selector else []
    found_urls: List[str] = []
    for a in anchors:
        href = a.get("href")
        if not href:
            continue
        abs_url = urljoin(url, href)
        found_urls.append(abs_url)

    if not found_urls:
        print(f"[WARN] {name} 未找到匹配的链接（选择器: {link_selector}）")

    new_links = [u for u in found_urls if u not in seen_links]
    if not new_links:
        print(f"[OK] {name} 无新增链接")
    else:
        print(f"[INFO] {name} 发现 {len(new_links)} 个新链接")

    for link in new_links:
        item_html = fetch_page(link)
        if not item_html:
            print(f"[跳过] {name} 子链接无法获取: {link}")
            continue
        item_text = extract_main_text(item_html)
        snippet = item_text[:800]
        updates.append(
            {
                "name": name,
                "parent_url": url,
                "item_url": link,
                "time": datetime.now().isoformat(timespec="seconds"),
                "content_snippet": snippet,
            }
        )

    updated_seen = list(dict.fromkeys(seen_links + new_links))
    new_state = {
        "url": url,
        "seen_links": updated_seen,
        "last_checked": datetime.now().isoformat(timespec="seconds"),
    }
    return new_state, updates
