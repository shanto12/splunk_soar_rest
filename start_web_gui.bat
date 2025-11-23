@echo off
echo ======================================================================
echo SOAR AI Diagnostics Web GUI - Startup Script
echo ======================================================================
echo.

REM Check if .env exists
if not exist .env (
    echo [WARNING] .env file not found!
    echo.
    echo Creating .env from .env.example...
    copy .env.example .env
    echo.
    echo Please edit .env and add your credentials:
    echo   - SOAR_URL
    echo   - SOAR_TOKEN
    echo   - AI API keys
    echo.
    echo Then run this script again.
    pause
    exit /b
)

echo [OK] .env file found
echo.
echo Starting web server...
echo.
echo Once started, open your browser to: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo ======================================================================
echo.

python web_server.py
