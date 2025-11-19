# Fixing tkinter Issue on macOS

## Problem

If you see this error:
```
ModuleNotFoundError: No module named '_tkinter'
```

This means Python 3.11 doesn't have tkinter support installed.

## Solution

### Option 1: Install python-tk (Recommended)

If you installed Python via Homebrew:

```bash
brew install python-tk@3.11
```

Then verify it works:
```bash
python3.11 -c "import tkinter; print('tkinter is working!')"
```

### Option 2: Reinstall Python with tkinter

If Option 1 doesn't work, reinstall Python:

```bash
brew reinstall python@3.11
```

### Option 3: Use System Python (Alternative)

If Homebrew Python doesn't work, you can use the system Python that comes with macOS:

1. Check if system Python has tkinter:
   ```bash
   /usr/bin/python3 -c "import tkinter; print('tkinter works!')"
   ```

2. If it works, you can use system Python instead:
   ```bash
   /usr/bin/python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

## Verify Fix

After installing tkinter, test it:

```bash
python3.11 -c "import tkinter; print('Success! tkinter is available')"
```

If you see "Success!", you're good to go. Run `setup.command` again.

## Quick Fix Command

Run this in Terminal:

```bash
brew install python-tk@3.11 && python3.11 -c "import tkinter; print('tkinter is now available!')"
```

Then run `setup.command` again.

