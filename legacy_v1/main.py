# pip install requests beautifulsoup4
"""
Vibe Automation Phase 2 entry point.
- Loads config for monitor archetypes.
- Dispatches to simple or list monitors.
- Saves combined state to JSON.
Logs are in Simplified Chinese; comments are in English.
"""

from __future__ import annotations

import json
import os
from typing import Dict, List

from monitors import run_list_monitor, run_simple_monitor

STATE_FILE = "monitor_state.json"

# Config: add more entries as needed.
CONFIG = [
    {
        "name": "UTokyo Housing Office",
        "type": "simple",
        "url": "https://www.u-tokyo.ac.jp/adm/housing-office/en/housing/shukusha/index.html",
    },
    {
        "name": "JASSO News (EN)",
        "type": "list",
        "url": "https://www.jasso.go.jp/en/news/index.html",
        "link_selector": ".news_list a",  # example selector; adjust as needed
    },
]


# State helpers -------------------------------------------------------------

def load_state() -> Dict[str, dict]:
    if not os.path.exists(STATE_FILE):
        return {}
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:  # noqa: BLE001
        print(f"[WARN] 读取状态文件失败: {exc}")
        return {}


def save_state(state: Dict[str, dict]) -> None:
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    except Exception as exc:  # noqa: BLE001
        print(f"[WARN] 写入状态文件失败: {exc}")


# Main runner ---------------------------------------------------------------

def main() -> None:
    state = load_state()
    all_updates: List[dict] = []

    for cfg in CONFIG:
        name = cfg.get("name", "未知任务")
        mtype = cfg.get("type", "simple")
        url = cfg.get("url", "")
        print(f"[INFO] 开始检查: {name} ({mtype})")

        current_state = state.get(name, {})

        if mtype == "simple":
            new_state, updates = run_simple_monitor(name, url, current_state)
        elif mtype == "list":
            selector = cfg.get("link_selector", "a")
            new_state, updates = run_list_monitor(name, url, selector, current_state)
        else:
            print(f"[WARN] 未知类型，跳过: {mtype}")
            continue

        state[name] = new_state
        all_updates.extend(updates)

    save_state(state)

    if all_updates:
        print(f"[SUMMARY] 本次有 {len(all_updates)} 条更新。")
    else:
        print("[SUMMARY] 本次未检测到更新。")


if __name__ == "__main__":
    main()
