# SharePoint App - Pure Python GUI Version

A pure Python file server application with a GUI control panel for managing a local file sharing service.

## Features

- **GUI Control Panel**: Easy-to-use graphical interface to start/stop the server and configure settings
- **Web Interface**: Modern web-based file browser accessible from any device
- **File Server**: HTTP server for file sharing with REST API
- **File Operations**: List, upload, download, delete, move, and rename files
- **Directory Management**: Create and manage directories
- **Thumbnail View**: Visual thumbnail grid for images
- **List View**: Detailed file list with metadata
- **Configuration**: YAML-based configuration file
- **Logging**: Built-in logging to file and GUI

## Installation

### Quick Setup (Recommended)

**macOS (Easiest - Double-Click):**
1. Double-click `setup.command` in Finder (first time only)
2. Double-click `run.command` in Finder to start the app

**macOS/Linux (Terminal):**
1. **Run the setup script:**
   ```bash
   ./setup.sh
   ```

2. **Run the application:**
   ```bash
   ./run.sh
   ```

**Windows:**
1. **Run the setup script:**
   ```bash
   setup.bat
   ```

2. **Run the application:**
   ```bash
   run.bat
   ```

All setup scripts will:
   - Create a virtual environment with Python 3.11
   - Install all dependencies
   - Create necessary directories

### Manual Installation

1. Install Python 3.11 or higher

2. Create virtual environment:
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Running the GUI Control Panel

**Using the run script (recommended):**
```bash
# macOS/Linux
./run.sh

# Windows
run.bat
```

**Or manually:**
```bash
source venv/bin/activate  # On Windows: venv\Scripts\activate
python main.py
```

The GUI will open with the following features:

1. **Root Folder**: Select the root folder where files will be served from
2. **Server Settings**: Configure host and port (default: 0.0.0.0:8000)
3. **Start/Stop Server**: Control the server with start and stop buttons
4. **Save Settings**: Save configuration to `config/settings.yaml`
5. **Server Status**: View current server status and URL
6. **Logs**: View server logs in real-time

### Accessing the Web Interface

Once the server is running, open your web browser and navigate to:

- **Local**: `http://localhost:8000`
- **Network**: `http://YOUR_IP_ADDRESS:8000`

The web interface provides:
- **File Browser**: Browse files and folders with breadcrumb navigation
- **List View**: Detailed file list with size and modification date
- **Thumbnail View**: Visual grid of images with thumbnails
- **File Upload**: Drag-and-drop or click to upload files
- **File Operations**: Download, delete, and create folders
- **Responsive Design**: Works on desktop, tablet, and mobile devices

### Configuration

Configuration is stored in `config/settings.yaml`. You can edit it directly or use the GUI.

### API Endpoints

Once the server is running, you can access:

- `GET /api/health` - Health check
- `GET /api/files?path=` - List files in directory
- `POST /api/files/upload` - Upload a file
- `GET /api/files/download?path=&filename=` - Download a file
- `GET /api/files/thumbnail?path=&filename=` - Get thumbnail for image
- `POST /api/files/mkdir?path=&dirname=` - Create directory
- `DELETE /api/files/delete?path=&name=` - Delete file/directory
- `POST /api/files/move` - Move files
- `POST /api/files/rename` - Rename file/directory

### Web Interface Routes

- `GET /` - Main file browser web interface
- `GET /api` - API documentation page

## Project Structure

```
sharepoint_app/
│── main.py                 # GUI control panel (entry point)
│── requirements.txt       # Python dependencies
│── README.md              # This file
│── config/
│   │── settings.yaml      # Configuration file
│── app/
│   │── __init__.py
│   │── server.py          # FastAPI server
│   │── routes.py          # API endpoints
│   │── storage.py         # File storage operations
│   │── config_loader.py   # Configuration loader
│   │── web/
│   │   │── static/        # Static files (JS, CSS)
│   │   │── templates/     # HTML templates
│── lib/
│   │── file_utils.py      # Low-level file utilities
│   │── hashing.py         # Checksum and hashing utilities
│   │── permissions.py     # ACL helpers
│── logs/
│   │── server.log         # Server logs
```

## Development

### Running the Server Directly (without GUI)

```bash
python -m app.server
```

### Testing

You can test the API using curl or any HTTP client:

```bash
# Health check
curl http://localhost:8000/api/health

# List files
curl http://localhost:8000/api/files

# Upload file
curl -X POST -F "file=@test.txt" -F "path=" http://localhost:8000/api/files/upload
```

## Troubleshooting

### tkinter Module Not Found (macOS)

If you see `ModuleNotFoundError: No module named '_tkinter'`:

**Quick Fix:**
1. Double-click `fix_tkinter.command` in Finder, OR
2. Run in Terminal: `brew install python-tk@3.11`

See `FIX_TKINTER.md` for detailed instructions.

## Notes

- The server runs on `0.0.0.0` by default, making it accessible from other machines on the network
- Root folder must exist before starting the server
- Logs are written to both the GUI and `logs/server.log`
- Configuration is automatically saved when you click "Save Settings" in the GUI
- On macOS, tkinter support may need to be installed separately (see troubleshooting above)

## License

This project is provided as-is for local file sharing purposes.

