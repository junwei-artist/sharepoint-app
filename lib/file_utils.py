"""
Low-level file utilities
"""
import os
import hashlib
from pathlib import Path
from typing import Optional


def calculate_md5(file_path: str, chunk_size: int = 8192) -> str:
    """Calculate MD5 hash of a file"""
    md5_hash = hashlib.md5()
    try:
        with open(file_path, "rb") as f:
            while chunk := f.read(chunk_size):
                md5_hash.update(chunk)
        return md5_hash.hexdigest()
    except Exception as e:
        raise ValueError(f"Failed to calculate MD5: {str(e)}")


def get_file_mtime(file_path: str) -> float:
    """Get file modification time"""
    return os.path.getmtime(file_path)


def is_safe_path(base_path: str, requested_path: str) -> bool:
    """Ensure requested path is within base path (prevent directory traversal)"""
    base = Path(base_path).resolve()
    requested = Path(base_path, requested_path).resolve()
    return str(requested).startswith(str(base))


def ensure_directory(path: str) -> None:
    """Ensure directory exists, create if it doesn't"""
    os.makedirs(path, exist_ok=True)


def get_file_size(file_path: str) -> int:
    """Get file size in bytes"""
    return os.path.getsize(file_path)


def is_file(path: str) -> bool:
    """Check if path is a file"""
    return os.path.isfile(path)


def is_directory(path: str) -> bool:
    """Check if path is a directory"""
    return os.path.isdir(path)


def exists(path: str) -> bool:
    """Check if path exists"""
    return os.path.exists(path)

