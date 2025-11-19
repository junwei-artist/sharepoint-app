# Building SharePoint App as Standalone Executable

This guide explains how to build the SharePoint App into a single standalone executable file that includes all dependencies and static files.

## Prerequisites

- Python 3.11 installed
- Virtual environment (will be created automatically if missing)

## Quick Start

### macOS / Linux

```bash
./build.sh
```

Or double-click `build.command` on macOS.

### Windows

```batch
build.bat
```

## What Gets Bundled

The build process creates a single executable that includes:

- All Python dependencies (FastAPI, uvicorn, PIL, etc.)
- Static files (CSS, JavaScript)
- HTML templates
- Configuration file (settings.yaml)
- All application code

## Build Process

1. **Setup**: Creates/activates virtual environment
2. **Install Dependencies**: Installs PyInstaller and all app requirements
3. **Build**: Runs PyInstaller with the spec file
4. **Output**: Creates `dist/SharePointApp` (or `SharePointApp.exe` on Windows)

## Output Location

After building, the executable will be in the `dist/` directory:

- **macOS/Linux**: `dist/SharePointApp`
- **Windows**: `dist/SharePointApp.exe`

## Running the Built App

Simply run the executable from the `dist/` directory:

```bash
# macOS/Linux
./dist/SharePointApp

# Windows
dist\SharePointApp.exe
```

The app will work exactly like the development version, but as a single standalone file.

## Customization

### Changing Console Output

If you want to see console output for debugging, edit `sharepoint_app.spec` and change:

```python
console=False,  # Change to True
```

### Adding an Icon

To add a custom icon:

1. Create or obtain an icon file:
   - macOS: `.icns` format
   - Windows: `.ico` format
   - Linux: `.png` format

2. Edit `sharepoint_app.spec` and update:

```python
icon='path/to/your/icon.icns',  # or .ico for Windows
```

### File Size Optimization

The executable may be large (100-200MB) because it includes:
- Python interpreter
- All dependencies
- Static files

To reduce size, you can:
- Use `--onefile` mode (already enabled)
- Exclude unused modules in the spec file
- Use UPX compression (already enabled)

## Troubleshooting

### Build Fails

1. Ensure Python 3.11 is installed and in PATH
2. Check that all requirements are installed
3. Review error messages in the build output

### App Doesn't Start

1. Try building with `console=True` in the spec file to see error messages
2. Check that all data files are included in the spec file
3. Verify the resource_path helper is working correctly

### Missing Static Files

If static files (CSS/JS) don't load:

1. Verify the paths in `sharepoint_app.spec` under `datas=`
2. Check that `lib/resource_path.py` is correctly detecting bundled mode
3. Ensure paths use forward slashes in the spec file

## Manual Build

If you prefer to build manually:

```bash
# Activate virtual environment
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows

# Install PyInstaller
pip install pyinstaller

# Build
pyinstaller sharepoint_app.spec --clean --noconfirm
```

## Notes

- The first build may take several minutes
- Subsequent builds are faster due to caching
- The executable is platform-specific (build on the target OS)
- For distribution, you may want to create separate builds for each platform

