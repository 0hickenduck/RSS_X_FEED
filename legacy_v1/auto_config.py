# pip install requests beautifulsoup4
"""
auto_config.py
Purpose: Fetch HTML, skeletonize DOM, ask an LLM for a news/announcement link CSS selector,
then verify by extracting a few links.
Comments in English; runtime logs in Simplified Chinese.
"""

from __future__ import annotations

import argparse
import os
import textwrap
from typing import List, Optional

import requests
from bs4 import BeautifulSoup, NavigableString, Tag


# Fetch HTML with simple headers and timeout
def fetch_html(url: str, timeout: int = 20) -> str:
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36 vibe-auto-config",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.8",
    }
    try:
        resp = requests.get(url, headers=headers, timeout=timeout)
        resp.raise_for_status()
        return resp.text
    except Exception as exc:  # noqa: BLE001
        print(f"[ERROR] 获取页面失败: {exc}")
        return ""


# Build a compact DOM skeleton: keep tag name, id/class, short text; remove noisy tags.
def skeletonize_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "svg", "path", "head", "footer"]):
        tag.decompose()

    def describe(node, depth: int = 0) -> str:
        indent = "  " * depth
        if isinstance(node, Tag):
            parts: List[str] = []
            attr_bits: List[str] = []
            if node.get("id"):
                attr_bits.append(f"#{node.get('id')}")
            classes = node.get("class")
            if classes:
                attr_bits.append("." + ".".join(classes))
            attr_str = "".join(attr_bits)
            parts.append(f"{indent}<{node.name}{attr_str}>")
            text_content = node.get_text(strip=True)
            if text_content:
                snippet = text_content[:20] + ("…" if len(text_content) > 20 else "")
                parts.append(f"{indent}  text: {snippet}")
            for child in node.children:
                if isinstance(child, NavigableString):
                    txt = str(child).strip()
                    if not txt:
                        continue
                    snippet = txt[:20] + ("…" if len(txt) > 20 else "")
                    parts.append(f"{indent}  text: {snippet}")
                else:
                    parts.append(describe(child, depth + 1))
            return "\n".join(parts)
        return ""

    root = soup.body if soup.body else soup
    return describe(root)


# Ask LLM for CSS selector; returns selector string or empty.
def ask_ai_for_selector(skeleton: str, provider: str = "gemini", model: str = "gemini-2.5-flash") -> str:
    prompt = textwrap.dedent(
        f"""
        You are a concise DOM analyst. Given a skeletonized HTML structure,
        identify the CSS selector that targets the main news/announcement links.
        Return ONLY the selector string, nothing else.

        Skeleton:
        {skeleton}
        """
    ).strip()

    if provider.lower() == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            print("[WARN] OPENAI_API_KEY 未设置，无法调用 AI。")
            return ""
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": "Return only a CSS selector string."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.0,
        }
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        url = "https://api.openai.com/v1/chat/completions"
        try:
            resp = requests.post(url, json=payload, headers=headers, timeout=60)
            resp.raise_for_status()
            data = resp.json()
            selector = data["choices"][0]["message"]["content"].strip()
            selector = selector.split("\n")[0].strip()
            print(f"[INFO] AI 返回的选择器: {selector}")
            return selector
        except Exception as exc:  # noqa: BLE001
            print(f"[ERROR] AI 调用失败: {exc}")
            return ""

    # Gemini path
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("[WARN] GEMINI_API_KEY 未设置，无法调用 AI。")
        return ""
    body = {
        "contents": [
            {
                "parts": [
                    {
                        "text": (
                            "Return ONLY a CSS selector string for the main news/announcement links. "
                            "If unsure, guess the most likely selector.\n\n"
                            f"{prompt}"
                        )
                    }
                ]
            }
        ]
    }
    url = f"https://generativelanguage.googleapis.com/v1/models/{model}:generateContent?key={api_key}"
    try:
        resp = requests.post(url, json=body, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        candidates = data.get("candidates") or []
        if not candidates:
            print("[WARN] AI 无返回结果。")
            return ""
        parts = candidates[0].get("content", {}).get("parts") or []
        selector = "".join(p.get("text", "") for p in parts).strip()
        selector = selector.split("\n")[0].strip()
        print(f"[INFO] AI 返回的选择器: {selector}")
        return selector
    except Exception as exc:  # noqa: BLE001
        print(f"[ERROR] AI 调用失败: {exc}")
        return ""


# Verify selector by extracting first few links.
def verify_selector(url: str, selector: str, sample_size: int = 3) -> None:
    if not selector:
        print("[WARN] 未提供有效选择器，无法验证。")
        return
    html = fetch_html(url)
    if not html:
        print("[WARN] 无法获取页面，验证终止。")
        return
    soup = BeautifulSoup(html, "html.parser")
    elements = soup.select(selector)
    if not elements:
        print(f"[WARN] 选择器未匹配到元素: {selector}")
        return
    print(f"[INFO] 使用选择器匹配到 {len(elements)} 个元素，展示前 {sample_size} 个链接:")
    count = 0
    for el in elements:
        href = el.get("href", "").strip()
        text_snip = el.get_text(strip=True)[:40]
        print(f"  - href: {href} | text: {text_snip}")
        count += 1
        if count >= sample_size:
            break


def main() -> None:
    parser = argparse.ArgumentParser(description="Auto-config: find CSS selector for list/news links.")
    parser.add_argument("url", help="Target list page URL")
    parser.add_argument("--provider", default="gemini", choices=["gemini", "openai"], help="LLM provider (default: gemini)")
    parser.add_argument("--model", default="gemini-2.5-flash", help="Model name (default: gemini-2.5-flash)")
    args = parser.parse_args()

    print(f"[INFO] 开始处理: {args.url}")
    html = fetch_html(args.url)
    if not html:
        print("[ERROR] 无法获取页面，退出。")
        return

    skeleton = skeletonize_html(html)
    selector = ask_ai_for_selector(skeleton, provider=args.provider, model=args.model)
    verify_selector(args.url, selector)


if __name__ == "__main__":
    main()
