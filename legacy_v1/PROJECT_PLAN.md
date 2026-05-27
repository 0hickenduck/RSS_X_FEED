# 🏗️ Project: Personal Life Automation (Vibe Coding)

## 📖 Context & Philosophy
I am building a personal automation system to handle repetitive tasks in my daily life (e.g., monitoring university announcements, checking company news, tracking artist updates on Twitter).

**Core Philosophy: "Chunking" & Reusability**
We are not building isolated scripts. We are building a library of reusable "Chunks" (modules) that can be assembled to solve different problems.
* **The Fetcher:** A module to retrieve raw data (from static HTML, dynamic JS pages, or APIs).
* **The Cleaner:** A module to strip noise (ads, navbars) and extract the core content.
* **The Analyst:** A module (often AI-driven) to judge the value of information (e.g., "Is this internship relevant to an EEIS student?").
* **The Notifier:** A module to deliver concise alerts to me.

## 🗺️ Roadmap

### ✅ Phase 1: The "Dirty" MVP (Current Focus)
**Goal:** Create a single-file script (`web_monitor.py`) to prove the concept of "Change Detection."
**Scope:**
* Monitor 3 specific static websites (UTokyo Housing, JASSO, Sony News).
* Logic: Fetch HTML -> Extract Text -> Hash Calculation (Fingerprint) -> Compare with History.
* Output: Console logs indicating "New Update" or "No Change."
* Storage: A simple local JSON file (`page_state.json`).

### ⏳ Phase 2: Modularization (The "Chunking" Process)
**Goal:** Refactor `web_monitor.py` into a reusable library structure.
**Scope:**
* Separate `fetch_page()`, `clean_text()`, and `compare_hash()` into a `utils` folder.
* Allow these functions to be imported by other future scripts.

### ⏳ Phase 3: Advanced Expansion
**Goal:** Handle complex/dynamic sources.
**Scope:**
* **Twitter/X Monitor:** Implement a "Browser Fetcher" (Playwright/Selenium) or `gallery-dl` wrapper to fetch artist images.
* **AI Integration:** Instead of simple Hash comparison, send diffs to an LLM API to summarize *what* changed.

---

## 🛠️ Tech Stack
* **Language:** Python 3.10+
* **Core Libs:** `requests` (HTTP), `beautifulsoup4` (Parsing), `hashlib` (Comparison), `json` (Storage).
* **Future Libs:** `playwright` (Dynamic fetching), `openai/anthropic` (AI Analysis).

## 📝 Change Log
* **2025-12-03:** Project initialized. Defining Phase 1 requirements.