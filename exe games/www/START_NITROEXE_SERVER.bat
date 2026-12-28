@echo off
cd /d "%~dp0"
echo NitroEXE server starting on port 8123...
echo Keep this window open while playing.
start "" "http://127.0.0.1:8123/FNaC3_NitroEXE_Launcher.html"
py -3 -m http.server 8123 --bind 127.0.0.1
if errorlevel 1 python -m http.server 8123 --bind 127.0.0.1
pause
