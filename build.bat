@echo off
REM Build script for SharePoint App - Creates standalone executable
REM Usage: build.bat

echo ==========================================
echo Building SharePoint App
echo ==========================================

REM Check if Python 3.11 is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is required but not found.
    echo Please install Python 3.11 and try again.
    pause
    exit /b 1
)

REM Get the directory where this script is located
cd /d "%~dp0"

echo Using Python:
python --version
echo Working directory: %CD%

REM Check if virtual environment exists
if not exist "venv" (
    echo Virtual environment not found. Creating one...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/upgrade build requirements
echo Installing build requirements...
python -m pip install --upgrade pip
pip install -r build-requirements.txt

REM Install application requirements
echo Installing application requirements...
pip install -r requirements.txt

REM Clean previous builds
echo Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist __pycache__ rmdir /s /q __pycache__
if exist *.spec.bak del /q *.spec.bak

REM Build the application
echo Building application with PyInstaller...
pyinstaller sharepoint_app.spec --clean --noconfirm

REM Check if build was successful
if exist "dist\SharePointApp.exe" (
    echo.
    echo ==========================================
    echo Build successful!
    echo ==========================================
    echo Executable location: dist\SharePointApp.exe
    dir dist\SharePointApp.exe
    echo.
    echo You can now run the application from the dist\ directory.
) else (
    echo.
    echo ==========================================
    echo Build failed!
    echo ==========================================
    echo Please check the error messages above.
    pause
    exit /b 1
)

pause

