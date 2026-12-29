@echo off
title Your Local Shop - Launch
echo ===================================================
echo     YOUR LOCAL SHOP - SYSTEM LAUNCH
echo ===================================================
echo.

if not exist shop.db (
    echo [1/2] Database file 'shop.db' not found. Initializing...
    python database_setup.py
    if %errorlevel% neq 0 (
        echo [ERROR] Database initialization failed! Please check python installation.
        pause
        exit /b %errorlevel%
    )
    echo.
) else (
    echo Database 'shop.db' already exists. Skipping initialization.
    echo.
)

echo Launching Flask development server...
echo Access the site at http://127.0.0.1:5000/
echo Press Ctrl+C in this window to stop the server.
echo.
python app.py

pause
