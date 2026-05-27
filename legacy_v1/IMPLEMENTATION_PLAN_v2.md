# VibeFeed Implementation Plan - Phase 3 (Intelligent Deep Crawling)

**Goal**: Build a "Smart Crawler" that uses AI to understand site structure and only fetches *new* content from detail pages.

## User Review Required
> [!IMPORTANT]
> **AI Cost**: Analyzing raw HTML with AI to find selectors consumes tokens. We will do this **once per site** (or on demand), not every run.
> **History Tracking**: We will store a list of `visited_urls` in `history.json` to ensure we never process the same article twice.

## Proposed Changes

### 1. Intelligent Configuration (The "Manager" Logic)
#### [NEW] `src/monitors/selector_finder.py`
- **Function**: `find_news_selector(html_content) -> str`
- **Logic**:
    - Sends a truncated version of the HTML (body/main) to Gemini.
    - Prompt: "Identify the CSS selector that targets the list of news articles/updates. Return ONLY the selector."
    - Saves the result to `src/site_selectors.json`.

### 2. The Smart Crawler (The "Worker" Logic)
#### [NEW] `src/monitors/crawler.py`
- **Class**: `SmartCrawler(Monitor)`
- **Logic**:
    1. **Load Config**: Check `site_selectors.json` for the current URL. If missing, call `selector_finder`.
    2. **Fetch Homepage**: Get HTML.
    3. **Extract Links**: Use the selector to find `<a>` tags.
    4. **Filter**:
        - Remove duplicates.
        - **Check History**: If URL is in `history.json`, SKIP.
    5. **Fetch Details**: For each *new* link, fetch the page content.
    6. **Update History**: Add new URLs to `history.json`.
    7. **Return**: List of items (Title, URL, Full Content).

### 3. State Management
#### [NEW] `src/history_manager.py`
- Simple JSON wrapper to load/save `visited_urls`.

### 4. Integration
#### [MODIFY] `src/config.py`
- Update `STATIC_SITES` to use `SmartCrawler`.

## Verification Plan
- **Test 1 (Config)**: Run `python src/monitors/selector_finder.py` on UTokyo Housing. Check if it finds the correct list selector.
- **Test 2 (Crawl)**: Run `python src/scheduler.py`.
    - First run: Should fetch top 5 news items and save to history.
    - Second run: Should fetch 0 items (because they are in history).
