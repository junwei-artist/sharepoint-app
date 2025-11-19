"""
Resource path helper for bundled applications
Handles both development and PyInstaller bundled paths
"""
import os
import sys
from pathlib import Path


def resource_path(relative_path: str) -> Path:
    """
    Get absolute path to resource, works for dev and PyInstaller
    
    Args:
        relative_path: Path relative to the app root directory
        
    Returns:
        Absolute Path object
    """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = Path(sys._MEIPASS)
    except AttributeError:
        # Running in development mode
        # Get the app root directory (parent of lib/)
        app_dir = Path(__file__).parent.parent
        base_path = app_dir
    
    return base_path / relative_path


def get_app_dir() -> Path:
    """
    Get the application root directory
    
    Returns:
        Path to app root directory
    """
    try:
        # PyInstaller bundled
        base_path = Path(sys._MEIPASS)
    except AttributeError:
        # Development mode
        base_path = Path(__file__).parent.parent
    
    return base_path

