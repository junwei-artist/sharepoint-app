# Setup and Run Instructions

## Quick Start

### 1. Setup (First Time Only)

Run the setup script to create a virtual environment with Python 3.11 and install all dependencies:

```bash
./setup.sh
```

This script will:
- Check for Python 3.11
- Create a virtual environment (`venv/`)
- Install all required dependencies from `requirements.txt`
- Create necessary directories (`logs/`)

### 2. Run the Application

After setup, run the application:

```bash
./run.sh
```

This script will:
- Activate the virtual environment
- Verify Python 3.11 is being used
- Launch the GUI control panel

## Manual Setup (Alternative)

If you prefer to set up manually:

```bash
# Create virtual environment with Python 3.11
python3.11 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate     # On Windows

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

## Requirements

- Python 3.11 or higher
- pip (Python package manager)

## Troubleshooting

### Python 3.11 Not Found

If you get an error that Python 3.11 is not found:

1. **macOS**: Install via Homebrew:
   ```bash
   brew install python@3.11
   ```

2. **Linux**: Install via package manager:
   ```bash
   # Ubuntu/Debian
   sudo apt-get install python3.11 python3.11-venv
   
   # Fedora
   sudo dnf install python3.11
   ```

3. **Windows**: Download from [python.org](https://www.python.org/downloads/)

### Virtual Environment Issues

If the virtual environment is corrupted, remove it and run setup again:

```bash
rm -rf venv
./setup.sh
```

### Permission Denied

If you get "Permission denied" when running scripts:

```bash
chmod +x setup.sh run.sh
```

## Notes

- The virtual environment is created in the `venv/` directory
- All dependencies are installed in the virtual environment
- The application uses Python 3.11 specifically as requested
- Logs are written to `logs/server.log`

