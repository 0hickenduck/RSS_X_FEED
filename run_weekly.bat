@echo off
chcp 65001
echo ==========================================
echo      VibeFeed Weekly Update Protocol
echo ==========================================

:: 1. Check and Start Docker Desktop
echo [1/4] Checking Docker Desktop status...
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [Info] Docker is NOT running. Starting Docker Desktop...
    start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    echo [Info] Waiting for Docker to initialize...
    goto WAIT_LOOP
) else (
    echo [Info] Docker is already running.
    goto START_RSSHUB
)

:WAIT_LOOP
timeout /t 5 >nul
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ... waiting for Docker ...
    goto WAIT_LOOP
)
echo [Success] Docker is now running!

:START_RSSHUB
:: 2. Start RSSHub Service (Pipeline B)
echo [2/4] Starting RSSHub Service...
docker start rsshub

:: 3. Run AI Scheduler (Pipeline A)
echo [3/4] Running AI Digest Scheduler...
cd /d d:\VibeCoding\RSS_X_FEED
python src/scheduler.py

:: 4. Open Results & Apps
echo [4/4] Opening Applications...

if exist "latest_report.md" (
    start latest_report.md
)

if exist "D:\Fluent.Reader.Unpacked.1.1.4.x64\Fluent Reader.exe" (
    echo [Info] Launching Fluent Reader...
    start "" "D:\Fluent.Reader.Unpacked.1.1.4.x64\Fluent Reader.exe"
) else (
    echo [Warning] Fluent Reader not found.
)

echo ==========================================
echo           Update Complete!
echo      Window will close in 10 seconds...
echo ==========================================
timeout /t 10
