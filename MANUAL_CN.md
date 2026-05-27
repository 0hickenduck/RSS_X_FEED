# VibeFeed 系统使用手册 (System Manual)

## 1. 系统架构 (System Architecture)

VibeFeed 现在采用 **双管道 (Dual Pipeline)** 架构，满足不同的信息消费需求：

### 管道 A: 智能摘要 (AI Digest Pipeline)
*   **目标**: 获取高价值、低频更新的信息（如奖学金、截止日期、重要新闻）。
*   **流程**: 抓取 -> 关键词过滤 -> AI 总结 -> 生成周报 (`latest_report.md`)。
*   **适用源**: 学校官网、播客 RSS、官方公告。
*   **核心脚本**: `src/scheduler.py`

### 管道 B: 媒体流 (Media Consumption Pipeline)
*   **目标**: 沉浸式浏览图片、视频内容（如 Twitter 画师、摄影师）。
*   **流程**: Twitter List -> RSSHub -> 本地 RSS 阅读器。
*   **核心策略**: 使用 **Twitter List** 而非单独订阅。这能极大降低请求频率，避免被 Twitter 封锁。
*   **维护**: 详见 `MAINTENANCE.md`。

---

## 2. 核心组件与使用 (Components & Usage)

### A. 配置文件 (`src/config.py`)
这是系统的控制中心。
*   **RSS_FEEDS**: 用于管道 A 的 RSS 源列表。
*   **STATIC_SITES**: 用于管道 A 的静态网站列表（智能爬虫）。
*   **TWITTER_USERS**: 用于管道 B 的 Twitter 用户名列表。
*   **KEYWORDS**: 管道 A 的过滤关键词。

### B. 管道 A: 运行智能报告
手动触发一次完整抓取和分析：
```bash
python src/scheduler.py
```
*   结果保存在 `latest_report.md`。
*   历史记录保存在 `history.json`（避免重复抓取）。

### C. 管道 B: Twitter 订阅维护
我们不再推荐使用 `generate_opml.py` 生成大量单独订阅。
请参考 `MAINTENANCE.md` 中的说明，维护你的 Twitter List (`VibeFeed`) 和 RSSHub Token。

### D. 基础设施 (Infrastructure)
*   **RSSHub (Docker)**: 必须在后台运行。
    *   启动/更新命令请参考 `MAINTENANCE.md`。

---

## 3. 调度器与未来规划 (Scheduler & Roadmap)

### 当前调度 (Current Scheduler)
目前 `src/scheduler.py` 是一个简单的脚本，每次运行执行一次完整循环。
*   **自动化**: 推荐使用 Windows 任务计划程序 (Task Scheduler) 来定时运行它（例如每天晚上 8 点）。

### 未来规划: 图形化调度器 (GUI Scheduler Concept)
我们计划开发一个图形化界面，实现“拖拽式”任务分配：

*   **界面概念**:
    *   左侧是 **任务池** (Task Pool): 显示所有监控源 (RSS, Twitter, 官网)。
    *   右侧是 **时间轴** (Timeline): 分为 "Daily", "Weekly", "Real-time"。
*   **交互方式**:
    *   将 "UTokyo Housing" 拖到 "Weekly" -> 每周五检查一次。
    *   将 "Scholarship News" 拖到 "Daily" -> 每天早上检查。
*   **实现技术**: 可能会使用 Electron 或简单的 Web UI (React) + Python 后端。

---

## 4. 文件结构说明 (File Structure)

*   `src/`
    *   `config.py`: **[关键]** 用户配置文件。
    *   `scheduler.py`: **[关键]** 管道 A 的主程序。
    *   `monitors/`: 各种抓取器 (RSS, Crawler)。
    *   `processors/`: 数据处理 (AI 总结, 过滤)。
    *   `tools/`: 辅助工具 (Twitter 提取, OPML 生成)。
    *   `history.json`: 数据库，记录已读内容。
*   `legacy_v1/`: 存档的旧文件和计划书。
