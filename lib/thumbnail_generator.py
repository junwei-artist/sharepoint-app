"""
Thumbnail generator for image files
Generates thumbnails in the same folder as source files with .thumb_ prefix
Supports TIF, NEF (RAW), and other image formats
"""
import os
import io
from pathlib import Path
from typing import Optional
from PIL import Image

# Try to import rawpy for RAW file support
try:
    import rawpy
    RAWPY_AVAILABLE = True
except ImportError:
    RAWPY_AVAILABLE = False

# Default thumbnail size
DEFAULT_THUMBNAIL_SIZE = 300


def get_thumbnail_size() -> tuple:
    """Get thumbnail size"""
    return (DEFAULT_THUMBNAIL_SIZE, DEFAULT_THUMBNAIL_SIZE)


def get_thumbnail_path(file_path: str) -> str:
    """Get the path where thumbnail should be stored (same folder as source file with .thumb_ prefix)
    
    Args:
        file_path: Path to the source file
        
    Returns:
        Path to the thumbnail file (e.g., /path/to/.thumb_image.jpg)
    """
    file_dir = os.path.dirname(file_path)
    file_name = os.path.basename(file_path)
    # Create thumbnail name with .thumb_ prefix
    # e.g., image.jpg -> .thumb_image.jpg
    thumbnail_name = f".thumb_{file_name}.jpg"
    return os.path.join(file_dir, thumbnail_name)


def is_image_file(file_path: str) -> bool:
    """Check if file is a supported image format"""
    ext = Path(file_path).suffix.lower()
    supported_formats = ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp', '.tif', '.tiff', '.nef']
    return ext in supported_formats


def generate_raw_thumbnail(file_path: str, thumbnail_path: Optional[str] = None) -> str:
    """Generate thumbnail for RAW image files (NEF, etc.)
    
    Args:
        file_path: Path to the RAW file
        thumbnail_path: Optional path for thumbnail (if None, uses get_thumbnail_path)
        
    Returns:
        Path to the generated thumbnail
    """
    if not RAWPY_AVAILABLE:
        raise ValueError("rawpy library is required for RAW file support. Install with: pip install rawpy")
    
    if thumbnail_path is None:
        thumbnail_path = get_thumbnail_path(file_path)
    
    # Check if thumbnail already exists
    if os.path.exists(thumbnail_path):
        return thumbnail_path
    
    # Try to extract embedded JPEG preview first (fastest, works even with some corruption)
    try:
        raw = rawpy.imread(file_path)
        try:
            thumb = raw.extract_thumb()
            if thumb and thumb.format == rawpy.ThumbFormat.JPEG:
                # Use embedded JPEG thumbnail - wrap in BytesIO to handle null bytes
                try:
                    # Try BytesIO first (works with corrupted embedded thumbnails)
                    with Image.open(io.BytesIO(thumb.data)) as img:
                        img.thumbnail(get_thumbnail_size(), Image.Resampling.LANCZOS)
                        img.save(thumbnail_path, 'JPEG', quality=85, optimize=True)
                    raw.close()
                    return thumbnail_path
                except Exception as img_error:
                    # If BytesIO fails, try direct open as fallback
                    try:
                        with Image.open(thumb.data) as img:
                            img.thumbnail(get_thumbnail_size(), Image.Resampling.LANCZOS)
                            img.save(thumbnail_path, 'JPEG', quality=85, optimize=True)
                        raw.close()
                        return thumbnail_path
                    except Exception:
                        # Both failed, continue to try full processing
                        import logging
                        logging.debug(f"Image processing from embedded thumbnail failed: {str(img_error)}")
            else:
                # Thumbnail exists but not JPEG format, try full processing
                raw.close()
                raise ValueError("Embedded thumbnail is not JPEG format")
        except Exception as thumb_error:
            # Close raw file before trying next approach
            raw.close()
            import logging
            logging.debug(f"Embedded thumbnail extraction failed for {file_path}: {str(thumb_error)}")
            pass
    except (rawpy.LibRawFileUnsupportedError, rawpy.LibRawIOError, rawpy.LibRawDataError) as e:
        # File is too corrupted or unsupported
        raise ValueError(f"RAW file is corrupted or unsupported: {str(e)}")
    except Exception as thumb_error:
        import logging
        logging.debug(f"Error opening RAW file for thumbnail extraction: {str(thumb_error)}")
        pass
    
    # Try full RAW processing (slower but necessary if no embedded preview)
    # Try with different options to handle corruption
    processing_options = [
        {'use_camera_wb': True, 'half_size': False, 'no_auto_bright': False, 'output_bps': 8},
        {'use_camera_wb': True, 'half_size': True, 'no_auto_bright': False, 'output_bps': 8},
        {'use_camera_wb': False, 'half_size': True, 'no_auto_bright': True, 'output_bps': 8},
    ]
    
    last_error = None
    for options in processing_options:
        try:
            with rawpy.imread(file_path) as raw:
                # Process the RAW image with current options
                rgb = raw.postprocess(**options)
                
                # Convert numpy array to PIL Image
                img = Image.fromarray(rgb)
                
                # Create thumbnail maintaining aspect ratio
                img.thumbnail(get_thumbnail_size(), Image.Resampling.LANCZOS)
                
                # Save as JPEG
                img.save(thumbnail_path, 'JPEG', quality=85, optimize=True)
                
            return thumbnail_path
        except (rawpy.LibRawFileUnsupportedError, rawpy.LibRawIOError, rawpy.LibRawDataError) as e:
            last_error = str(e)
            # If it's a data error, try next option
            if options != processing_options[-1]:
                continue
            else:
                # All options failed
                raise ValueError(f"RAW file is too corrupted to process: {last_error}")
        except Exception as e:
            last_error = str(e)
            # Try next option if available
            if options != processing_options[-1]:
                continue
            else:
                raise ValueError(f"Failed to process RAW file after trying multiple options: {last_error}")
    
    # Should not reach here, but just in case
    raise ValueError(f"Failed to process RAW file: {last_error or 'Unknown error'}")


def generate_thumbnail(file_path: str, thumbnail_path: Optional[str] = None) -> str:
    """Generate a thumbnail for an image file
    
    Args:
        file_path: Path to the source image file
        thumbnail_path: Optional path for thumbnail (if None, uses get_thumbnail_path)
        
    Returns:
        Path to the generated thumbnail
        
    Raises:
        ValueError: If thumbnail generation fails
    """
    if thumbnail_path is None:
        thumbnail_path = get_thumbnail_path(file_path)
    
    # Check if thumbnail already exists
    if os.path.exists(thumbnail_path):
        return thumbnail_path
    
    try:
        # Handle RAW files (NEF) separately
        ext = Path(file_path).suffix.lower()
        if ext == '.nef':
            return generate_raw_thumbnail(file_path, thumbnail_path)
        
        # Open and process the image
        with Image.open(file_path) as img:
            # Convert to RGB if necessary (for formats like PNG with transparency, TIF, etc.)
            if img.mode in ('RGBA', 'LA', 'P'):
                # Create a white background
                rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                rgb_img.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                img = rgb_img
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Create thumbnail maintaining aspect ratio
            img.thumbnail(get_thumbnail_size(), Image.Resampling.LANCZOS)
            
            # Save as JPEG
            img.save(thumbnail_path, 'JPEG', quality=85, optimize=True)
            
        return thumbnail_path
    except Exception as e:
        raise ValueError(f"Failed to generate thumbnail: {str(e)}")


def get_or_generate_thumbnail(file_path: str) -> Optional[str]:
    """Get thumbnail path, generating if necessary
    
    Args:
        file_path: Path to the source file
        
    Returns:
        Path to thumbnail if successful, None otherwise
    """
    if not os.path.exists(file_path):
        return None
    
    if not is_image_file(file_path):
        return None
    
    # Get thumbnail path
    thumbnail_path = get_thumbnail_path(file_path)
    
    # Check if thumbnail already exists
    if os.path.exists(thumbnail_path):
        return thumbnail_path
    
    # Generate thumbnail
    try:
        return generate_thumbnail(file_path, thumbnail_path)
    except Exception as e:
        import logging
        logging.warning(f"Failed to generate thumbnail for {file_path}: {str(e)}")
        return None

