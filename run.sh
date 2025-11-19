#!/bin/bash
# Run script for SharePoint App
# Activates virtual environment and runs the application

set -e  # Exit on error

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "ERROR: Virtual environment not found!"
    echo "Please run ./setup.sh first to create the virtual environment"
    exit 1
fi

# Check if Python 3.11 is available
if ! command -v python3.11 &> /dev/null; then
    echo "ERROR: Python 3.11 is not installed or not in PATH"
    exit 1
fi

echo "=========================================="
echo "Starting SharePoint App"
echo "=========================================="
echo "Using Python: $(python3.11 --version)"
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Verify we're using the right Python
echo "Virtual environment Python: $(which python)"
echo "Python version: $(python --version)"
echo ""

# Run the application
echo "Starting application..."
echo ""
python main.py

