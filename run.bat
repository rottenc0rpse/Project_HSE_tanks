@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo [1/2] Creating venv and installing requirements...
    py -3.13 -m venv .venv 2>nul || python -m venv .venv
    .venv\Scripts\pip.exe install -r requirements.txt
)
echo [2/2] Starting Tanks...
.venv\Scripts\python.exe main.py %*
if errorlevel 1 (
    echo Error launching game!
    pause
)
