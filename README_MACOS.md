# macOS Quick Start Guide

## Double-Click to Run (Easiest Method)

### First Time Setup

1. **Double-click `setup.command`** in Finder
   - This will open Terminal and run the setup
   - Creates virtual environment with Python 3.11
   - Installs all dependencies
   - Terminal window will stay open so you can see the progress

2. Wait for setup to complete (you'll see "Setup completed!" message)

### Running the Application

1. **Double-click `run.command`** in Finder
   - This will open Terminal and start the GUI application
   - The SharePoint Server Control Panel window will open
   - Terminal will show server logs

## Alternative: Using Terminal

If you prefer using Terminal directly:

```bash
# Setup (first time only)
./setup.sh

# Run the application
./run.sh
```

## Troubleshooting

### "Permission Denied" Error

If you get a permission error when double-clicking:

1. Right-click the `.command` file
2. Select "Open With" → "Terminal"
3. Or run in Terminal: `chmod +x setup.command run.command`

### "Virtual environment not found" Error

Make sure you've run `setup.command` first before running `run.command`.

### Python 3.11 Not Found

Install Python 3.11 using Homebrew:
```bash
brew install python@3.11
```

Or download from [python.org](https://www.python.org/downloads/)

## Notes

- `.command` files are macOS-specific and can be double-clicked in Finder
- They will open Terminal automatically when double-clicked
- The Terminal window will stay open to show output
- For `run.command`, the GUI window will open separately from Terminal

