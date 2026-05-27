# VibeFeed Twitter Setup Guide

Since we are using **Local RSSHub** to avoid bans and costs, here is the workflow:

## 1. Install Docker
(You need to do this manually)
- Install [Docker Desktop](https://www.docker.com/products/docker-desktop/).
- Run it.

## 2. Start RSSHub
Run this command in your terminal (PowerShell):
```powershell
docker pull diygod/rsshub
# Note: Twitter now requires an auth token.
# 1. Go to x.com, F12 -> Application -> Cookies -> auth_token.
# 2. Run with the token:
docker run -d --name rsshub -p 1200:1200 -e TWITTER_AUTH_TOKEN=your_token_here diygod/rsshub
```
Check if it works by opening: `http://localhost:1200`

## 3. Get Your Following List
Instead of building a complex crawler, we use a "Low-Code" safe method:
1. Open [Twitter Following](https://x.com/following) in Chrome/Edge.
2. Scroll down to load as many users as you want to monitor.
3. **Right Click** -> **Save As...** -> Save as `twitter_following.html` in `d:\VibeCoding\`.
4. Run the extractor:
   ```powershell
   python src/tools/twitter_extractor.py
   ```
5. It will print a list of usernames. Copy them into `src/config.py` -> `TWITTER_USERS`.

## 4. Run VibeFeed
```powershell
python src/scheduler.py
```
VibeFeed will now automatically fetch the **Media Only** RSS feeds for those users from your local RSSHub.
