#!/bin/bash
# Setup script for SharePoint App
# Creates virtual environment with Python 3.11 and installs dependencies

set -e  # Exit on error

echo "=========================================="
echo "SharePoint App Setup"
echo "=========================================="

# Check if Python 3.11 is available
if ! command -v python3.11 &> /dev/null; then
    echo "ERROR: Python 3.11 is not installed or not in PATH"
    echo "Please install Python 3.11 first"
    echo ""
    echo "On macOS with Homebrew:"
    echo "  brew install python@3.11 python-tk@3.11"
    exit 1
fi

# Check if tkinter is available
echo "Checking for tkinter support..."
if ! python3.11 -c "import tkinter" 2>/dev/null; then
    echo ""
    echo "WARNING: tkinter is not available for Python 3.11"
    echo "This is required for the GUI application."
    echo ""
    echo "To fix this on macOS with Homebrew, run:"
    echo "  brew install python-tk@3.11"
    echo ""
    echo "Or reinstall Python with tkinter support:"
    echo "  brew reinstall python@3.11"
    echo ""
    read -p "Do you want to continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Setup cancelled. Please install tkinter support first."
        exit 1
    fi
    echo "Continuing without tkinter check..."
fi

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "Using Python: $(python3.11 --version)"
echo "Working directory: $SCRIPT_DIR"

# Remove existing venv if it exists
if [ -d "venv" ]; then
    echo "Removing existing virtual environment..."
    rm -rf venv
fi

# Create virtual environment with Python 3.11
echo "Creating virtual environment with Python 3.11..."
python3.11 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create logs directory if it doesn't exist
mkdir -p logs

# Create default config if it doesn't exist
if [ ! -f "config/settings.yaml" ]; then
    echo "Creating default configuration..."
    mkdir -p config
    # The config will be created automatically by the app on first run
fi

echo ""
echo "=========================================="
echo "Setup completed successfully!"
echo "=========================================="
echo ""
echo "To run the application:"
echo "  ./run.sh"
echo ""
echo "Or manually:"
echo "  source venv/bin/activate"
echo "  python main.py"
echo ""

