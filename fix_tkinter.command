#!/bin/bash
# Quick fix for tkinter issue on macOS
# Double-click this file in Finder to fix tkinter

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Run the fix script
bash fix_tkinter.sh

echo ""
read -p "Press Enter to close this window..."

