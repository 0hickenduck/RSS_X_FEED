"""
AI summarization step (configurable provider/model/prompt).
Usage:
  1) Run web_monitor.py
  2) Run keyword_filter.py
  3) Run ai_summarize.py to summarize filtered updates

Configure via env or constants below:
- AI_PROVIDER: "openai" or "gemini"
- OPENAI_API_KEY / OPENAI_MODEL
- GEMINI_API_KEY / GEMINI_MODEL
- SUMMARY_PROMPT: prompt template used for summarization
"""

from __future__ import annotations

import json
import os
from typing import List, Dict, Any, Optional

import requests

FILTERED_UPDATES_FILE = "filtered_updates.json"
PROVIDER = os.getenv("AI_PROVIDER", "gemini")  # default to gemini per request
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
SUMMARY_PROMPT = os.getenv(
    "SUMMARY_PROMPT",
    (
        "You are a concise update summarizer. Produce brief bullet points for each item. "
        "Include dates, actions (apply/register), matched keywords, and key requirements. "
        "Keep it short and clear."
    ),
)


def load_filtered_updates() -> List[Dict[str, Any]]:
    if not os.path.exists(FILTERED_UPDATES_FILE):
        print(f"[INFO] No filtered updates found: {FILTERED_UPDATES_FILE}")
        return []
    with open(FILTERED_UPDATES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def build_messages(updates: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    content_blocks = []
    for upd in updates:
        block = (
            f"Site: {upd.get('name')}\n"
            f"URL: {upd.get('url')}\n"
            f"Time: {upd.get('time')}\n"
            f"Keywords: {upd.get('matched_keywords')}\n"
            f"Matched Lines:\n"
            f"{os.linesep.join(upd.get('matched_lines', []))}\n"
            f"Snippet:\n{upd.get('content_snippet', '')}\n"
        )
        content_blocks.append(block)
    full_content = "\n\n".join(content_blocks)
    return [
        {"role": "system", "content": SUMMARY_PROMPT},
        {"role": "user", "content": full_content},
    ]


def call_openai(messages: List[Dict[str, str]], model: str) -> Optional[str]:
    if not OPENAI_API_KEY:
        print("[WARN] OPENAI_API_KEY not set; skipping OpenAI call.")
        return None
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {"model": model, "messages": messages, "temperature": 0.2}
    resp = requests.post(url, headers=headers, json=payload, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


def call_gemini(messages: List[Dict[str, str]], model: str) -> Optional[str]:
    if not GEMINI_API_KEY:
        print("[WARN] GEMINI_API_KEY not set; skipping Gemini call.")
        return None
    # Flatten messages into a single prompt string
    user_parts = [m["content"] for m in messages if m["role"] == "user"]
    prompt = "\n\n".join(user_parts)
    sys_parts = [m["content"] for m in messages if m["role"] == "system"]
    system_prompt = "\n".join(sys_parts)
    url = f"https://generativelanguage.googleapis.com/v1/models/{model}:generateContent?key={GEMINI_API_KEY}"
    body = {
        "contents": [{"parts": [{"text": f"{system_prompt}\n\n{prompt}"}]}],
        "safetySettings": [],
    }
    resp = requests.post(url, json=body, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    candidates = data.get("candidates") or []
    if not candidates:
        return None
    parts = candidates[0].get("content", {}).get("parts") or []
    return "".join(p.get("text", "") for p in parts)


def summarize_with_ai(updates: List[Dict[str, Any]]) -> None:
    if not updates:
        print("[INFO] Nothing to summarize.")
        return
    messages = build_messages(updates)
    try:
        if PROVIDER.lower() == "openai":
            result = call_openai(messages, OPENAI_MODEL)
        elif PROVIDER.lower() == "gemini":
            result = call_gemini(messages, GEMINI_MODEL)
        else:
            print(f"[WARN] Unsupported provider '{PROVIDER}'.")
            return
    except Exception as exc:  # noqa: BLE001
        print(f"[ERROR] AI call failed: {exc}")
        return

    if result:
        print("=== AI Summary ===")
        print(result)
    else:
        print("[INFO] No summary produced.")


def main() -> None:
    updates = load_filtered_updates()
    summarize_with_ai(updates)


if __name__ == "__main__":
    main()
