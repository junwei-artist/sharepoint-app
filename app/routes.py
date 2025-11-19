"""
API routes and endpoints
"""
import os
import uuid
import time
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Query, Depends, Request
from fastapi.responses import FileResponse, JSONResponse
from typing import List, Optional
from datetime import datetime
from app.storage import StorageManager
from app.config_loader import get_config

router = APIRouter(prefix="/api", tags=["api"])

# Get storage manager instance
def get_storage() -> StorageManager:
    """Get storage manager instance"""
    config = get_config()
    return StorageManager(config.root_folder)

# Check if read-only mode is enabled
def is_read_only() -> bool:
    """Check if server is in read-only mode"""
    config = get_config()
    return config.get("server.read_only", False)


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    config = get_config()
    storage = get_storage()
    return {
        "status": "healthy",
        "root_folder": storage.root_folder,
        "version": config.get("server.version", "1.0.0"),
        "read_only": is_read_only()
    }


@router.get("/files")
async def get_files(
    path: str = Query("", description="Subdirectory path"),
    storage: StorageManager = Depends(get_storage)
):
    """List files in directory"""
    try:
        items = storage.list_files(path)
        return {"items": items, "current_path": path}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/files/upload")
async def upload_file(
    file: UploadFile = File(...),
    path: str = Form(""),
    upload_id: str = Form(None),
    request: Request = None,
    storage: StorageManager = Depends(get_storage)
):
    """Upload a file with progress tracking via WebSocket"""
    if is_read_only():
        raise HTTPException(status_code=403, detail="Server is in read-only mode")
    
    # Get upload manager from app state
    manager = getattr(request.app.state, 'upload_manager', None) if request else None
    
    try:
        config = get_config()
        root_folder = storage.root_folder
        
        if path:
            full_path = os.path.join(root_folder, path)
        else:
            full_path = root_folder
        
        os.makedirs(full_path, exist_ok=True)
        
        file_path = os.path.join(full_path, file.filename)
        chunk_size = 8192  # 8KB chunks
        start_time = time.time()
        last_update_time = start_time
        total_bytes_uploaded = 0
        interval_bytes = 0  # Bytes uploaded in current interval
        
        # Try to get file size from Content-Length header or file object
        file_size = None
        # Check if UploadFile has size attribute
        if hasattr(file, 'size') and file.size:
            file_size = file.size
        # Check headers for Content-Length
        elif hasattr(file, 'headers'):
            content_length = file.headers.get('content-length')
            if content_length:
                try:
                    file_size = int(content_length)
                except (ValueError, TypeError):
                    pass
        # Try to get from request headers if available
        if file_size is None and request:
            content_length = request.headers.get('content-length')
            if content_length:
                try:
                    file_size = int(content_length)
                except (ValueError, TypeError):
                    pass
        
        # Send initial progress
        if manager and upload_id:
            await manager.send_progress(upload_id, {
                "type": "start",
                "filename": file.filename,
                "size": file_size or 0
            })
        
        # Stream upload with progress tracking
        with open(file_path, "wb") as f:
            while True:
                chunk = await file.read(chunk_size)
                if not chunk:
                    break
                
                f.write(chunk)
                chunk_len = len(chunk)
                total_bytes_uploaded += chunk_len
                interval_bytes += chunk_len
                
                # Update progress every 100ms or every 64KB
                current_time = time.time()
                elapsed_since_last = current_time - last_update_time
                if elapsed_since_last >= 0.1 or interval_bytes >= 65536:
                    total_elapsed = current_time - start_time
                    # Calculate speed based on interval
                    interval_speed = interval_bytes / elapsed_since_last if elapsed_since_last > 0 else 0
                    # Calculate overall average speed
                    avg_speed = total_bytes_uploaded / total_elapsed if total_elapsed > 0 else 0
                    # Calculate progress percentage
                    if file_size and file_size > 0:
                        progress = (total_bytes_uploaded / file_size) * 100
                    else:
                        progress = 0  # Unknown size
                    
                    if manager and upload_id:
                        await manager.send_progress(upload_id, {
                            "type": "progress",
                            "filename": file.filename,
                            "bytes_uploaded": total_bytes_uploaded,
                            "total_size": file_size or total_bytes_uploaded,
                            "progress": min(progress, 100),
                            "speed": interval_speed,  # Current speed
                            "elapsed": total_elapsed
                        })
                    
                    last_update_time = current_time
                    interval_bytes = 0  # Reset for next interval
        
        # Send completion
        total_time = time.time() - start_time
        final_size = file_size if file_size else total_bytes_uploaded
        if manager and upload_id:
            await manager.send_progress(upload_id, {
                "type": "complete",
                "filename": file.filename,
                "size": final_size,
                "total_time": total_time,
                "average_speed": final_size / total_time if total_time > 0 else 0
            })
        
        return {
            "filename": file.filename,
            "path": path,
            "size": final_size,
            "message": "File uploaded successfully"
        }
    except Exception as e:
        # Send error via WebSocket if available
        if manager and upload_id:
            try:
                await manager.send_progress(upload_id, {
                    "type": "error",
                    "filename": file.filename if 'file' in locals() else "unknown",
                    "error": str(e)
                })
            except:
                pass
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/files/download")
async def download_file(
    path: str = Query(""),
    filename: str = Query(...),
    storage: StorageManager = Depends(get_storage)
):
    """Download a file"""
    try:
        file_path = storage.get_download_path(path, filename)
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type="application/octet-stream"
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/files/thumbnail")
async def get_thumbnail(
    path: str = Query(""),
    filename: str = Query(...),
    storage: StorageManager = Depends(get_storage)
):
    """Get thumbnail for an image file - generates if not exists"""
    try:
        from lib.thumbnail_generator import get_or_generate_thumbnail, get_thumbnail_path
        from fastapi.responses import FileResponse
        
        file_path = storage.get_download_path(path, filename)
        
        # Get or generate thumbnail
        thumbnail_path = get_or_generate_thumbnail(file_path)
        
        if thumbnail_path and os.path.exists(thumbnail_path):
            return FileResponse(
                path=thumbnail_path,
                media_type="image/jpeg",
                headers={"Cache-Control": "public, max-age=31536000"}  # Cache for 1 year
            )
        else:
            raise HTTPException(status_code=404, detail="Thumbnail not available")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/files/mkdir")
async def mkdir(
    path: str = Query(""),
    dirname: str = Query(...),
    storage: StorageManager = Depends(get_storage)
):
    """Create a new directory"""
    if is_read_only():
        raise HTTPException(status_code=403, detail="Server is in read-only mode")
    try:
        result = storage.create_directory(path, dirname)
        return {"message": "Directory created", "dir": result}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/files/delete")
async def delete_file(
    path: str = Query(""),
    name: str = Query(...),
    storage: StorageManager = Depends(get_storage)
):
    """Delete a file or directory"""
    if is_read_only():
        raise HTTPException(status_code=403, detail="Server is in read-only mode")
    try:
        result = storage.delete_item(path, name)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/files/move")
async def move_files(
    path: str = Query(""),
    destination: str = Form(...),
    items: List[str] = Form(...),
    storage: StorageManager = Depends(get_storage)
):
    """Move files or directories to another location"""
    if is_read_only():
        raise HTTPException(status_code=403, detail="Server is in read-only mode")
    try:
        result = storage.move_items(path, items, destination)
        return JSONResponse(content=result)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/files/rename")
async def rename_file(
    path: str = Query(""),
    old_name: str = Query(...),
    new_name: str = Query(...),
    storage: StorageManager = Depends(get_storage)
):
    """Rename a file or directory"""
    if is_read_only():
        raise HTTPException(status_code=403, detail="Server is in read-only mode")
    try:
        result = storage.rename_item(path, old_name, new_name)
        return JSONResponse(content=result)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

