"""
File storage operations - handles files and directories
"""
import os
import shutil
import mimetypes
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict, Any
from lib.file_utils import is_safe_path, ensure_directory, exists, is_file, is_directory


class StorageManager:
    """Manages file storage operations"""
    
    def __init__(self, root_folder: str):
        """Initialize storage manager with root folder"""
        self.root_folder = os.path.abspath(root_folder)
        ensure_directory(self.root_folder)
    
    def get_file_info(self, file_path: str, relative_to: Optional[str] = None) -> Dict[str, Any]:
        """Get file information"""
        path = Path(file_path)
        if not exists(file_path):
            raise ValueError(f"File not found: {file_path}")
        
        stat = path.stat()
        
        mime_type = None
        if is_file(file_path):
            mime_type, _ = mimetypes.guess_type(file_path)
            if mime_type is None:
                ext = path.suffix.lower()
                if ext in ['.tif', '.tiff']:
                    mime_type = 'image/tiff'
                elif ext == '.nef':
                    mime_type = 'image/x-nikon-nef'
        
        rel_path = str(path)
        if relative_to:
            try:
                rel_path = str(Path(file_path).relative_to(relative_to))
            except ValueError:
                pass
        
        return {
            "name": path.name,
            "path": rel_path,
            "is_dir": is_directory(file_path),
            "size": stat.st_size,
            "modified": datetime.fromtimestamp(stat.st_mtime),
            "mime_type": mime_type
        }
    
    def list_files(self, sub_path: str = "") -> List[Dict[str, Any]]:
        """List files in directory"""
        if sub_path:
            if not is_safe_path(self.root_folder, sub_path):
                raise ValueError("Invalid path")
            full_path = os.path.join(self.root_folder, sub_path)
        else:
            full_path = self.root_folder
        
        if not is_directory(full_path):
            raise ValueError("Path is not a directory")
        
        ensure_directory(full_path)
        
        items = []
        try:
            for item in os.listdir(full_path):
                # Skip thumbnail files (files starting with .thumb_)
                if item.startswith('.thumb_'):
                    continue
                
                item_path = os.path.join(full_path, item)
                if not exists(item_path):
                    continue
                
                try:
                    file_info = self.get_file_info(item_path, relative_to=self.root_folder)
                    items.append(file_info)
                except Exception as e:
                    import logging
                    logging.warning(f"Error getting file info for {item_path}: {e}")
                    continue
        except PermissionError:
            raise ValueError("Permission denied")
        
        return sorted(items, key=lambda x: (not x["is_dir"], x["name"]))
    
    def create_directory(self, sub_path: str, dir_name: str) -> Dict[str, Any]:
        """Create a new directory"""
        if sub_path:
            if not is_safe_path(self.root_folder, sub_path):
                raise ValueError("Invalid path")
            full_path = os.path.join(self.root_folder, sub_path)
        else:
            full_path = self.root_folder
        
        new_dir_path = os.path.join(full_path, dir_name)
        
        if not is_safe_path(self.root_folder, os.path.join(sub_path or "", dir_name)):
            raise ValueError("Invalid path")
        
        ensure_directory(new_dir_path)
        return self.get_file_info(new_dir_path, relative_to=self.root_folder)
    
    def delete_item(self, sub_path: str, item_name: str) -> Dict[str, str]:
        """Delete file or directory"""
        if sub_path:
            if not is_safe_path(self.root_folder, sub_path):
                raise ValueError("Invalid path")
            full_path = os.path.join(self.root_folder, sub_path)
        else:
            full_path = self.root_folder
        
        item_path = os.path.join(full_path, item_name)
        
        if not is_safe_path(self.root_folder, os.path.join(sub_path or "", item_name)):
            raise ValueError("Invalid path")
        
        if not exists(item_path):
            raise ValueError("Item not found")
        
        # Delete thumbnail if it's a file
        if is_file(item_path):
            from lib.thumbnail_generator import get_thumbnail_path
            thumbnail_path = get_thumbnail_path(item_path)
            if exists(thumbnail_path):
                try:
                    os.remove(thumbnail_path)
                except Exception:
                    pass  # Continue even if thumbnail deletion fails
        
        # Delete the file or directory
        if is_directory(item_path):
            shutil.rmtree(item_path)
        else:
            os.remove(item_path)
        
        return {"message": f"Deleted {item_name}"}
    
    def get_download_path(self, sub_path: str, filename: str) -> str:
        """Get safe file path for download"""
        if sub_path:
            if not is_safe_path(self.root_folder, sub_path):
                raise ValueError("Invalid path")
            full_path = os.path.join(self.root_folder, sub_path)
        else:
            full_path = self.root_folder
        
        file_path = os.path.join(full_path, filename)
        
        if not is_safe_path(self.root_folder, os.path.join(sub_path or "", filename)):
            raise ValueError("Invalid path")
        
        if not exists(file_path):
            raise ValueError(f"File not found: {filename}")
        
        if not is_file(file_path):
            raise ValueError(f"Path exists but is not a file: {filename}")
        
        return file_path
    
    def move_items(self, sub_path: str, item_names: List[str], destination_path: str) -> Dict[str, Any]:
        """Move files or directories to another location"""
        if sub_path:
            if not is_safe_path(self.root_folder, sub_path):
                raise ValueError("Invalid source path")
            source_full_path = os.path.join(self.root_folder, sub_path)
        else:
            source_full_path = self.root_folder
        
        if destination_path:
            if not is_safe_path(self.root_folder, destination_path):
                raise ValueError("Invalid destination path")
            dest_full_path = os.path.join(self.root_folder, destination_path)
        else:
            dest_full_path = self.root_folder
        
        if not exists(dest_full_path) or not is_directory(dest_full_path):
            raise ValueError("Destination directory does not exist")
        
        moved_items = []
        errors = []
        
        for item_name in item_names:
            try:
                source_item_path = os.path.join(source_full_path, item_name)
                
                if not is_safe_path(self.root_folder, os.path.join(sub_path or "", item_name)):
                    errors.append(f"{item_name}: Invalid path")
                    continue
                
                if not exists(source_item_path):
                    errors.append(f"{item_name}: Not found")
                    continue
                
                dest_item_path = os.path.join(dest_full_path, item_name)
                if exists(dest_item_path):
                    errors.append(f"{item_name}: Already exists in destination")
                    continue
                
                # Move thumbnail file if it exists (for files, not directories)
                if is_file(source_item_path):
                    from lib.thumbnail_generator import get_thumbnail_path
                    source_thumbnail = get_thumbnail_path(source_item_path)
                    if exists(source_thumbnail):
                        dest_thumbnail = get_thumbnail_path(dest_item_path)
                        try:
                            # Ensure destination directory exists
                            os.makedirs(os.path.dirname(dest_thumbnail), exist_ok=True)
                            shutil.move(source_thumbnail, dest_thumbnail)
                        except Exception as e:
                            import logging
                            logging.warning(f"Failed to move thumbnail for {item_name}: {str(e)}")
                            # Continue with file move even if thumbnail move fails
                
                shutil.move(source_item_path, dest_item_path)
                moved_items.append(item_name)
            except Exception as e:
                errors.append(f"{item_name}: {str(e)}")
        
        return {"moved": moved_items, "errors": errors}
    
    def rename_item(self, sub_path: str, old_name: str, new_name: str) -> Dict[str, str]:
        """Rename a file or directory"""
        if sub_path:
            if not is_safe_path(self.root_folder, sub_path):
                raise ValueError("Invalid path")
            full_path = os.path.join(self.root_folder, sub_path)
        else:
            full_path = self.root_folder
        
        if not old_name or not new_name:
            raise ValueError("Item name cannot be empty")
        
        invalid_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
        if any(char in new_name for char in invalid_chars):
            raise ValueError(f"New name contains invalid characters")
        
        old_item_path = os.path.join(full_path, old_name)
        new_item_path = os.path.join(full_path, new_name)
        
        if not is_safe_path(self.root_folder, os.path.join(sub_path or "", old_name)):
            raise ValueError("Invalid old item path")
        
        if not is_safe_path(self.root_folder, os.path.join(sub_path or "", new_name)):
            raise ValueError("Invalid new item path")
        
        if not exists(old_item_path):
            raise ValueError(f"Item '{old_name}' not found")
        
        if exists(new_item_path):
            raise ValueError(f"Item '{new_name}' already exists")
        
        # Move thumbnail file if it exists (for files, not directories)
        if is_file(old_item_path):
            from lib.thumbnail_generator import get_thumbnail_path
            old_thumbnail = get_thumbnail_path(old_item_path)
            if exists(old_thumbnail):
                new_thumbnail = get_thumbnail_path(new_item_path)
                try:
                    # Ensure destination directory exists
                    os.makedirs(os.path.dirname(new_thumbnail), exist_ok=True)
                    shutil.move(old_thumbnail, new_thumbnail)
                except Exception as e:
                    import logging
                    logging.warning(f"Failed to move thumbnail for {old_name}: {str(e)}")
                    # Continue with file rename even if thumbnail move fails
        
        os.rename(old_item_path, new_item_path)
        
        return {
            "message": "Item renamed successfully",
            "old_name": old_name,
            "new_name": new_name
        }

