@echo off
REM Setup script for SharePoint App (Windows)
REM Creates virtual environment with Python 3.11 and installs dependencies

echo ==========================================
echo SharePoint App Setup
echo ==========================================

REM Check if Python 3.11 is available
python3.11 --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python 3.11 is not installed or not in PATH
    echo Please install Python 3.11 first
    exit /b 1
)

echo Using Python:
python3.11 --version

REM Get the directory where this script is located
cd /d "%~dp0"

REM Remove existing venv if it exists
if exist "venv" (
    echo Removing existing virtual environment...
    rmdir /s /q venv
)

REM Create virtual environment with Python 3.11
echo Creating virtual environment with Python 3.11...
python3.11 -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Create logs directory if it doesn't exist
if not exist "logs" mkdir logs

REM Create config directory if it doesn't exist
if not exist "config" mkdir config

echo.
echo ==========================================
echo Setup completed successfully!
echo ==========================================
echo.
echo To run the application:
echo   run.bat
echo.
echo Or manually:
echo   venv\Scripts\activate.bat
echo   python main.py
echo.

pause

