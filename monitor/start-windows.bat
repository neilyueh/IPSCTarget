@echo off
rem Windows: double-click to open the IPSC monitor page at http://localhost:8765/
rem (same as start.command on the Mac). Needs Python 3 from https://www.python.org/
cd /d "%~dp0"
set PORT=8765
set URL=http://localhost:%PORT%/index.html
set PY=
where py >nul 2>nul && set PY=py -3
if not defined PY (where python >nul 2>nul && set PY=python)
if not defined PY (
  echo Python 3 is not installed. Install it from https://www.python.org/downloads/
  echo and tick "Add python.exe to PATH" during setup, then run this file again.
  pause
  exit /b 1
)
netstat -an | findstr /c:":%PORT% " | findstr /c:"LISTENING" >nul
if errorlevel 1 (
  start "IPSC monitor server - keep this window open" /min %PY% serve.py %PORT%
  timeout /t 2 /nobreak >nul
)
reg query "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe" >nul 2>nul
if errorlevel 1 (
  start "" msedge "%URL%"
) else (
  start "" chrome "%URL%"
)
