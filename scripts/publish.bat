@echo off
chcp 65001 >nul
REM Double-click to approve + publish an episode. Usage: publish.bat <channel> <episode> <privacy> "<video path>"
cd /d "%~dp0\.."
git pull
if "%~1"=="" (
  set /p CH=Channel (example old-india): 
  set /p EP=Episode (example ep03-...): 
  set /p PR=Privacy (public/private/unlisted): 
  set /p VID=Full path of the video file: 
) else (
  set CH=%~1& set EP=%~2& set PR=%~3& set VID=%~4
)
echo.
echo Channel: %CH%   Episode: %EP%   Privacy: %PR%
echo Video:   %VID%
set /p OK=Have you watched the full video and want to post it? (Y/N): 
if /I not "%OK%"=="Y" ( echo Cancelled. & pause & exit /b )
python -m ytagents approve %CH% %EP% --by "%USERNAME%"
python -m ytagents publish %CH% %EP% --privacy %PR% --video "%VID%"
pause
