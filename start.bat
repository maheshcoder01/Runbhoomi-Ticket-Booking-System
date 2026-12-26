@echo off
title Runbhoomi Ticket Booking System
cd /d "%~dp0"

echo ========================================================
echo        Runbhoomi Ticket Booking System - Launcher
echo ========================================================
echo.

:: 1. Check if Python is installed
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not added to PATH.
    echo Please install Python 3 from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

python --version
echo.

:: 2. Install requirements from requirements.txt if Flask is not installed
python -c "import flask" >nul 2>nul
if %errorlevel% neq 0 (
    echo [INFO] Flask is not installed. Installing requirements...
    python -m pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to install packages from requirements.txt.
        pause
        exit /b 1
    )
    echo [OK] Requirements installed successfully.
    echo.
) else (
    echo [OK] Flask is already installed.
    echo.
)

:: 3. Open browser automatically after 2 seconds (gives Flask time to start)
echo [INFO] Starting Flask server at http://127.0.0.1:5000 ...
echo [INFO] Close this window or press Ctrl+C to stop the server.
echo.
start "" cmd /c "timeout /t 2 /nobreak >nul & start http://127.0.0.1:5000"

:: 4. Start the Flask server (runs in this window so you can see all logs)
python app.py

:: 5. Keep the window open after server stops or crashes
echo.
echo [INFO] Server stopped.
pause
