"""
Hashing utilities for checksums and password hashing
"""
import hashlib
from typing import Optional


def calculate_sha256(data: bytes) -> str:
    """Calculate SHA256 hash of data"""
    return hashlib.sha256(data).hexdigest()


def calculate_sha256_file(file_path: str, chunk_size: int = 8192) -> str:
    """Calculate SHA256 hash of a file"""
    sha256_hash = hashlib.sha256()
    try:
        with open(file_path, "rb") as f:
            while chunk := f.read(chunk_size):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()
    except Exception as e:
        raise ValueError(f"Failed to calculate SHA256: {str(e)}")


def calculate_md5_string(data: str) -> str:
    """Calculate MD5 hash of a string"""
    return hashlib.md5(data.encode('utf-8')).hexdigest()


def verify_file_integrity(file_path: str, expected_hash: str, algorithm: str = "md5") -> bool:
    """Verify file integrity by comparing hash"""
    if algorithm.lower() == "md5":
        from lib.file_utils import calculate_md5
        actual_hash = calculate_md5(file_path)
    elif algorithm.lower() == "sha256":
        actual_hash = calculate_sha256_file(file_path)
    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}")
    
    return actual_hash.lower() == expected_hash.lower()

