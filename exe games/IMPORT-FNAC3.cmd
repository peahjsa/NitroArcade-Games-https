@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 import_fnac3.py %*
) else (
  python import_fnac3.py %*
)
pause
