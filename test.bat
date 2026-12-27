@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run start.bat first to install the virtual environment.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m compileall -q backend tests || exit /b 1
".venv\Scripts\python.exe" -m unittest discover -s tests -v
set result=%errorlevel%
echo Test exit code: %result%
pause
exit /b %result%

