@echo off
REM Run script for SharePoint App (Windows)
REM Activates virtual environment and runs the application

REM Get the directory where this script is located
cd /d "%~dp0"

REM Check if virtual environment exists
if not exist "venv" (
    echo ERROR: Virtual environment not found!
    echo Please run setup.bat first to create the virtual environment
    pause
    exit /b 1
)

REM Check if Python 3.11 is available
python3.11 --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python 3.11 is not installed or not in PATH
    pause
    exit /b 1
)

echo ==========================================
echo Starting SharePoint App
echo ==========================================
echo Using Python:
python3.11 --version
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Verify we're using the right Python
echo Virtual environment Python:
where python
echo Python version:
python --version
echo.

REM Run the application
echo Starting application...
echo.
python main.py

pause

