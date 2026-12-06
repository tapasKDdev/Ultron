@echo off
setlocal
cd /d "%~dp0"
py -3.12 "%~dp0project30-chat.py"
if errorlevel 1 (
  echo.
  echo If Python 3.12 is not installed, install Python 3.12 and try again.
  pause
)
