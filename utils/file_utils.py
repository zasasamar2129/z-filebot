import os
import aiofiles
import hashlib
from typing import Optional
import logging

logger = logging.getLogger(__name__)

async def get_file_size(file_path: str) -> int:
    """Get file size in bytes"""
    try:
        return os.path.getsize(file_path)
    except Exception as e:
        logger.error(f"Error getting file size for {file_path}: {e}")
        return 0

async def get_file_hash(file_path: str, algorithm: str = 'md5') -> str:
    """Calculate file hash"""
    hash_func = getattr(hashlib, algorithm)()
    
    try:
        async with aiofiles.open(file_path, 'rb') as f:
            while True:
                chunk = await f.read(8192)
                if not chunk:
                    break
                hash_func.update(chunk)
        return hash_func.hexdigest()
    except Exception as e:
        logger.error(f"Error calculating hash for {file_path}: {e}")
        return ""

async def detect_file_type(file_path: str) -> str:
    """Detect file type using python-magic"""
    if not HAS_MAGIC:
        return "application/octet-stream"
    
    try:
        file_type = magic.from_file(file_path, mime=True)
        return file_type
    except Exception as e:
        logger.error(f"Error detecting file type for {file_path}: {e}")
        return "application/octet-stream"
        
async def safe_remove(file_path: str):
    """Safely remove a file"""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        logger.error(f"Error removing file {file_path}: {e}")

async def create_directory(directory: str):
    """Create directory if it doesn't exist"""
    try:
        os.makedirs(directory, exist_ok=True)
    except Exception as e:
        logger.error(f"Error creating directory {directory}: {e}")

def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.2f} {size_names[i]}"

def get_file_extension(file_name: str) -> str:
    """Get file extension from filename"""
    return file_name.lower().split('.')[-1] if '.' in file_name else ''

def is_supported_format(file_name: str, supported_formats: list) -> bool:
    """Check if file format is supported"""
    file_ext = get_file_extension(file_name)
    return file_ext in supported_formats