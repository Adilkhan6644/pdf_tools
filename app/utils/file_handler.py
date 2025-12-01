import os
import uuid
from pathlib import Path
from typing import List, Optional
from fastapi import UploadFile
import aiofiles
from datetime import datetime, timedelta

# Create directories
UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
TEMP_DIR = Path("temp")

# Create directories if they don't exist
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)


async def save_uploaded_file(file: UploadFile, subfolder: str = "") -> str:
    """Save uploaded file and return file path"""
    file_id = str(uuid.uuid4())
    file_ext = Path(file.filename).suffix if file.filename else ""
    folder = UPLOAD_DIR / subfolder
    folder.mkdir(exist_ok=True)
    
    file_path = folder / f"{file_id}{file_ext}"
    
    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)
    
    return str(file_path)


async def save_multiple_files(files: List[UploadFile], subfolder: str = "") -> List[str]:
    """Save multiple uploaded files and return list of file paths"""
    file_paths = []
    for file in files:
        path = await save_uploaded_file(file, subfolder)
        file_paths.append(path)
    return file_paths


def get_output_path(filename: str, subfolder: str = "") -> str:
    """Get output file path"""
    folder = OUTPUT_DIR / subfolder
    folder.mkdir(exist_ok=True)
    return str(folder / filename)


def cleanup_temp_files(file_paths: List[str]):
    """Clean up temporary files"""
    for path in file_paths:
        try:
            if os.path.exists(path):
                os.remove(path)
        except Exception as e:
            print(f"Error deleting file {path}: {e}")


def get_file_size(file_path: str) -> int:
    """Get file size in bytes"""
    return os.path.getsize(file_path)


def format_file_size(size_bytes: int) -> str:
    """Format file size in human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"

