#!/bin/bash
# Quick fix script for tkinter issue on macOS

echo "=========================================="
echo "Fixing tkinter for Python 3.11"
echo "=========================================="
echo ""

# Check if Homebrew is installed
if ! command -v brew &> /dev/null; then
    echo "ERROR: Homebrew is not installed"
    echo "Please install Homebrew first: https://brew.sh"
    exit 1
fi

# Check if Python 3.11 is installed
if ! command -v python3.11 &> /dev/null; then
    echo "ERROR: Python 3.11 is not installed"
    echo "Please install Python 3.11 first:"
    echo "  brew install python@3.11"
    exit 1
fi

echo "Installing python-tk@3.11..."
brew install python-tk@3.11

echo ""
echo "Verifying tkinter installation..."
if python3.11 -c "import tkinter; print('✓ tkinter is working!')" 2>/dev/null; then
    echo ""
    echo "=========================================="
    echo "Success! tkinter is now available"
    echo "=========================================="
    echo ""
    echo "You can now run setup.command or run.command"
else
    echo ""
    echo "=========================================="
    echo "Warning: tkinter may still not be working"
    echo "=========================================="
    echo ""
    echo "Try reinstalling Python:"
    echo "  brew reinstall python@3.11"
    echo ""
    echo "Or check FIX_TKINTER.md for more solutions"
fi

