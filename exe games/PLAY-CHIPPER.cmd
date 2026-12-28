@echo off
setlocal
title NitroEXE - Chipper and Sons
if not exist "%~dp0chipper-player\start.py" goto extract
py -3 -I -c "import sys;sys.exit(sys.version_info[:2] < (3,8))" >nul 2>&1
if not errorlevel 1 goto runpy
python -I -c "import sys;sys.exit(sys.version_info[:2] < (3,8))" >nul 2>&1
if not errorlevel 1 goto runpython
echo Python 3.8 or newer could not start. Use the same Python installation as NitroEXE.
goto failed
:extract
echo Choose Extract All on the ZIP first. Keep PLAY-CHIPPER.cmd beside the chipper-player folder.
goto failed
:runpy
py -3 -I -B "%~dp0chipper-player\start.py" "%~1"
goto finished
:runpython
python -I -B "%~dp0chipper-player\start.py" "%~1"
:finished
if not errorlevel 1 exit /b 0
:failed
echo.
pause
exit /b 1
