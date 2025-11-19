"""
Access Control List (ACL) helpers and permission management
"""
from enum import Enum
from typing import Optional, List
from pathlib import Path


class PermissionLevel(str, Enum):
    """User permission levels"""
    READ_ONLY = "read_only"
    EDIT_DELETE = "edit_delete"
    ADMIN = "admin"


class ActionType(str, Enum):
    """Types of actions that can be logged"""
    DOWNLOAD = "download"
    UPLOAD = "upload"
    DELETE = "delete"
    MOVE = "move"
    MKDIR = "mkdir"
    LOGIN = "login"
    LOGOUT = "logout"
    VIEW = "view"
    THUMBNAIL = "thumbnail"
    PREVIEW = "preview"


def check_permission(user_level: PermissionLevel, required_level: PermissionLevel) -> bool:
    """Check if user has required permission level"""
    level_hierarchy = {
        PermissionLevel.READ_ONLY: 1,
        PermissionLevel.EDIT_DELETE: 2,
        PermissionLevel.ADMIN: 3
    }
    return level_hierarchy.get(user_level, 0) >= level_hierarchy.get(required_level, 0)


def can_read(user_level: PermissionLevel) -> bool:
    """Check if user can read files"""
    return True  # All users can read


def can_edit(user_level: PermissionLevel) -> bool:
    """Check if user can edit/delete files"""
    return user_level in [PermissionLevel.EDIT_DELETE, PermissionLevel.ADMIN]


def can_admin(user_level: PermissionLevel) -> bool:
    """Check if user has admin permissions"""
    return user_level == PermissionLevel.ADMIN


def validate_path_access(base_path: str, requested_path: str, allowed_paths: Optional[List[str]] = None) -> bool:
    """Validate that requested path is within allowed paths"""
    from lib.file_utils import is_safe_path
    
    # First check if it's within base path
    if not is_safe_path(base_path, requested_path):
        return False
    
    # If allowed_paths is specified, check against it
    if allowed_paths:
        requested_abs = Path(base_path, requested_path).resolve()
        for allowed in allowed_paths:
            allowed_abs = Path(base_path, allowed).resolve()
            if str(requested_abs).startswith(str(allowed_abs)):
                return True
        return False
    
    return True

