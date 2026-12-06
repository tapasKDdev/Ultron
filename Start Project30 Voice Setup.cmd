@echo off
setlocal
cd /d "%~dp0"
python "%~dp0project30-orb.py" --install-speech
if errorlevel 1 (
  echo.
  echo Python 3.12 or later is required.
  pause
)
