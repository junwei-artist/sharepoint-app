#!/bin/bash
# Run script for SharePoint App (macOS .command file)
# Double-click this file in Finder to run the application

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    osascript -e 'display dialog "Virtual environment not found!\n\nPlease double-click setup.command first to create the virtual environment." buttons {"OK"} default button "OK" with icon stop'
    exit 1
fi

# Check if Python 3.11 is available
if ! command -v python3.11 &> /dev/null; then
    osascript -e 'display dialog "Python 3.11 is not installed or not in PATH.\n\nPlease install Python 3.11 first." buttons {"OK"} default button "OK" with icon stop'
    exit 1
fi

# Check if tkinter is available
if ! python3.11 -c "import tkinter" 2>/dev/null; then
    osascript -e 'display dialog "tkinter is not available for Python 3.11.\n\nThis is required for the GUI.\n\nTo fix: Run fix_tkinter.sh or:\nbrew install python-tk@3.11\n\nSee FIX_TKINTER.md for details." buttons {"OK"} default button "OK" with icon stop'
    exit 1
fi

echo "=========================================="
echo "Starting SharePoint App"
echo "=========================================="
echo "Using Python: $(python3.11 --version)"
echo ""

# Activate virtual environment
source venv/bin/activate

# Verify we're using the right Python
echo "Virtual environment Python: $(which python)"
echo "Python version: $(python --version)"
echo ""

# Run the application
echo "Starting application..."
echo ""
python main.py

