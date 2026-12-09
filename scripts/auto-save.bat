@echo off
rem Double-click: saves new Gemini images/audio from Downloads into the current episode folder.
cd /d "%~dp0.."
set PYTHONUTF8=1
python -m ytagents inbox watch
pause
