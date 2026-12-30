@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (py -3 app.py) else (python app.py)
if errorlevel 1 echo Python 3.8 or newer is required: https://www.python.org/downloads/
pause
