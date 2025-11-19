#!/bin/bash
# Build script for SharePoint App - macOS double-click version
# Usage: Double-click this file or run: ./build.command

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Open Terminal and run the build script
osascript -e "tell application \"Terminal\" to do script \"cd '$SCRIPT_DIR' && bash build.sh && echo '' && echo 'Press Enter to close this window...' && read\""

