#!/bin/bash
# Setup script for SharePoint App (macOS .command file)
# Double-click this file in Finder to run setup

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Change to the script directory in the current Terminal
cd "$SCRIPT_DIR"

# Check if tkinter is available before running setup
if ! python3.11 -c "import tkinter" 2>/dev/null; then
    echo ""
    echo "=========================================="
    echo "tkinter Not Found"
    echo "=========================================="
    echo ""
    echo "tkinter is required for the GUI application."
    echo "On macOS with Homebrew, install it with:"
    echo ""
    echo "  brew install python-tk@3.11"
    echo ""
    echo "Or reinstall Python with tkinter:"
    echo "  brew reinstall python@3.11"
    echo ""
    read -p "Press Enter to close this window..."
    exit 1
fi

# Run the setup script
bash setup.sh

# Keep terminal open to see results
echo ""
echo "=========================================="
echo "Setup completed!"
echo "=========================================="
echo ""
echo "You can now double-click 'run.command' to start the application."
echo ""
read -p "Press Enter to close this window..."

