@echo off
REM Windows batch script to start the ML API service

echo Starting ML API Service...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and add it to your PATH
    pause
    exit /b 1
)

REM Check if model exists
if not exist "roberta_smart_moderator" (
    echo WARNING: Model directory not found!
    echo Please run 'python clasification.py' first to train and save the model.
    echo.
    set /p continue="Continue anyway? (y/n): "
    if /i not "%continue%"=="y" exit /b 1
)

REM Set environment variables
set MODEL_PATH=roberta_smart_moderator
set PORT=5000
set HOST=0.0.0.0

REM Check if port is available (optional check)
netstat -an | findstr ":%PORT%" >nul
if not errorlevel 1 (
    echo WARNING: Port %PORT% is already in use!
    echo Please stop the service using that port or change the PORT variable.
    pause
)

echo Starting service on http://%HOST%:%PORT%
echo Press Ctrl+C to stop the service
echo.

python ml_api.py

pause

