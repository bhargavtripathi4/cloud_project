@echo off
REM Cloud Storage Manager - Startup Script (Windows Batch)
REM Run this script to start both backend and frontend

setlocal enabledelayedexpansion

REM Get project root directory
set PROJECT_ROOT=%~dp0
set BACKEND_DIR=%PROJECT_ROOT%backend
set FRONTEND_DIR=%PROJECT_ROOT%frontend

echo ================================
echo 🚀 Cloud Storage Manager Startup
echo ================================
echo.

REM Check Python installation
echo ✓ Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ✗ Python not found! Please install Python 3.8+
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo   Found: %PYTHON_VERSION%

REM Setup virtual environment if needed
set VENV_PATH=%BACKEND_DIR%\.venv
if not exist "%VENV_PATH%" (
    echo.
    echo ✓ Creating virtual environment...
    cd /d "%BACKEND_DIR%"
    python -m venv .venv
    if errorlevel 1 (
        echo ✗ Failed to create virtual environment
        pause
        exit /b 1
    )
    echo   Virtual environment created
) else (
    echo.
    echo ✓ Virtual environment found
)

REM Activate virtual environment
echo.
echo ✓ Activating virtual environment...
call "%VENV_PATH%\Scripts\activate.bat"
if errorlevel 1 (
    echo ✗ Failed to activate virtual environment
    pause
    exit /b 1
)

REM Install/update dependencies
echo.
echo ✓ Installing dependencies...
cd /d "%BACKEND_DIR%"
pip install -q -r requirements.txt
if errorlevel 1 (
    echo ✗ Failed to install dependencies
    pause
    exit /b 1
)
echo   Dependencies installed

REM Check for .env file
echo.
echo ✓ Checking environment configuration...
set ENV_FILE=%BACKEND_DIR%\.env
if not exist "%ENV_FILE%" (
    echo   ⚠ .env file not found in backend\
    echo   Please add AWS credentials to backend\.env
) else (
    echo   .env file found
)

REM Start backend in new window
echo.
echo ✓ Starting Backend ^(Flask^)...
echo   Running on http://localhost:5000
cd /d "%BACKEND_DIR%"
start "Cloud Storage Backend" python app.py

REM Give backend time to start
timeout /t 2 /nobreak >nul

REM Start frontend in new window
echo.
echo ✓ Starting Frontend ^(Static Server^)...
echo   Running on http://localhost:8000
cd /d "%FRONTEND_DIR%"
start "Cloud Storage Frontend" python -m http.server 8000

REM Give frontend time to start
timeout /t 1 /nobreak >nul

REM Display summary
cls
echo ================================
echo ✓ Application Started Successfully!
echo ================================
echo.
echo 📱 Frontend:  http://localhost:8000
echo ⚙️  Backend:   http://localhost:5000
echo.
echo Steps:
echo   1. Two new windows opened ^(Backend and Frontend^)
echo   2. You can now open http://localhost:8000 in your browser
echo   3. Keep both windows open while using the application
echo   4. Close both windows to stop the servers
echo.
echo Tips:
echo   • If ports are already in use, change them in the startup windows
echo   • Check the server windows for error messages
echo   • Keep this window open
echo.

REM Try to open browser
timeout /t 2 /nobreak >nul
start http://localhost:8000

echo ✓ Opening application in browser...
pause
