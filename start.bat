@echo off
setlocal
cd /d "%~dp0"
title Creator Auto Studio V1.1
if not exist ".venv\Scripts\python.exe" (
  where py >nul 2>&1
  if not errorlevel 1 (
    py -3 -c "import sys; assert sys.version_info >= (3,11)" || goto :python_missing
    py -3 -m venv .venv || goto :failed
  ) else (
    python -c "import sys; assert sys.version_info >= (3,11)" 2>nul || goto :python_missing
    python -m venv .venv || goto :failed
  )
)
".venv\Scripts\python.exe" -c "import flask, waitress" >nul 2>&1
if errorlevel 1 (
  echo Installing required packages...
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto :failed
)
where ffmpeg >nul 2>&1
if errorlevel 1 echo WARNING: FFmpeg not found. Other features work; rendering is disabled.
".venv\Scripts\python.exe" -m backend.app
if errorlevel 1 goto :failed
exit /b 0
:python_missing
echo Install Python 3.11 or newer from python.org, enable Add Python to PATH, then retry.
pause
exit /b 1
:failed
echo Startup failed. See USER_GUIDE.md for troubleshooting.
pause
exit /b 1

