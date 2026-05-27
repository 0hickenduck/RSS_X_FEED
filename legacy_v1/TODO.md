# 🤖 Agent Task List: Web Monitor MVP

## Context
We are building a Python automation tool to monitor websites for changes.
We want a "Fire and Forget" solution: write, run, and self-repair.

## 🟢 Current Phase: Phase 1 (Content-Aware MVP)
Goal: working `web_monitor.py` that captures main text, hashes, logs updates, and retains snippets for future AI use.

- [x] **Step 1: Environment Setup**
    - requests / beautifulsoup4 installed; script now auto-installs if missing.

- [x] **Step 2: Core Logic (`web_monitor.py`)**
    - Targets: UTokyo Housing, JASSO News, Sony News.
    - KEYWORDS list added (application, dormitory, internship, release).
    - Cleaner removes script/style/nav/footer; stores content snippet in state.
    - State: url, fingerprint, last_changed, content_snippet.
    - Update logs note keyword hits vs no-match.

- [x] **Step 3: Auto-Debug & Verify**
    - Fetch retries added; Sony may still 403 and is skipped gracefully.

- [x] **Step 4: Report**
    - Status shared; Sony skip acceptable for now.

## Next actions / backlog
- Sony: accepted to skip on 403; optionally tweak headers/alt source later.
- Scheduling: set weekly Wednesday run (Windows Task Scheduler -> `python d:\\VibeCoding\\web_monitor.py`).
- Phase 2: implement LLM summarization in ai_summarize.py.
- Keyword filtering now available via keyword_filter.py (uses latest_updates.json + keywords.txt).
