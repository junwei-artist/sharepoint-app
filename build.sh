#!/bin/bash
# Build script for SharePoint App - Creates standalone executable
# Usage: ./build.sh

set -e

echo "=========================================="
echo "Building SharePoint App"
echo "=========================================="

# Check if Python 3.11 is available
if ! command -v python3.11 &> /dev/null; then
    echo "Error: Python 3.11 is required but not found."
    echo "Please install Python 3.11 and try again."
    exit 1
fi

PYTHON_CMD="python3.11"

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "Using Python: $($PYTHON_CMD --version)"
echo "Working directory: $SCRIPT_DIR"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Creating one..."
    $PYTHON_CMD -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install/upgrade build requirements
echo "Installing build requirements..."
pip install --upgrade pip
pip install -r build-requirements.txt

# Install application requirements
echo "Installing application requirements..."
pip install -r requirements.txt

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build dist __pycache__ *.spec.bak

# Build the application
echo "Building application with PyInstaller..."
pyinstaller sharepoint_app.spec --clean --noconfirm

# Check if build was successful
if [ -f "dist/SharePointApp" ] || [ -f "dist/SharePointApp.exe" ]; then
    echo ""
    echo "=========================================="
    echo "Build successful!"
    echo "=========================================="
    echo "Executable location:"
    if [ -f "dist/SharePointApp" ]; then
        echo "  dist/SharePointApp"
        ls -lh dist/SharePointApp
    fi
    if [ -f "dist/SharePointApp.exe" ]; then
        echo "  dist/SharePointApp.exe"
        ls -lh dist/SharePointApp.exe
    fi
    echo ""
    echo "You can now run the application from the dist/ directory."
else
    echo ""
    echo "=========================================="
    echo "Build failed!"
    echo "=========================================="
    echo "Please check the error messages above."
    exit 1
fi

