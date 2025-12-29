"""File operations."""

import logging
import os
from pathlib import Path
from typing import Optional, List

logger = logging.getLogger(__name__)


class FileOperations:
    """Handles file operations."""
    
    def read_file(self, file_path: str) -> Optional[str]:
        """
        Read file content.
        
        Args:
            file_path: Path to file
            
        Returns:
            File content or None if error
        """
        try:
            path = Path(file_path)
            if not path.exists():
                logger.error(f"File not found: {file_path}")
                return None
            
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            logger.info(f"Read file: {file_path} ({len(content)} bytes)")
            return content
        
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            return None
    
    def write_file(self, file_path: str, content: str, append: bool = False) -> bool:
        """
        Write content to file.
        
        Args:
            file_path: Path to file
            content: Content to write
            append: If True, append to file
            
        Returns:
            True if successful
        """
        try:
            path = Path(file_path)
            
            # Create directory if needed
            path.parent.mkdir(parents=True, exist_ok=True)
            
            mode = 'a' if append else 'w'
            with open(path, mode, encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"Wrote file: {file_path} ({len(content)} bytes)")
            return True
        
        except Exception as e:
            logger.error(f"Error writing file {file_path}: {e}")
            return False
    
    def delete_file(self, file_path: str) -> bool:
        """
        Delete a file.
        
        Args:
            file_path: Path to file
            
        Returns:
            True if successful
        """
        try:
            path = Path(file_path)
            if not path.exists():
                logger.warning(f"File not found: {file_path}")
                return False
            
            path.unlink()
            logger.info(f"Deleted file: {file_path}")
            return True
        
        except Exception as e:
            logger.error(f"Error deleting file {file_path}: {e}")
            return False
    
    def search_files(self, directory: str, pattern: str, recursive: bool = True) -> List[str]:
        """
        Search for files matching pattern.
        
        Args:
            directory: Directory to search
            pattern: File pattern (e.g., "*.py", "test*")
            recursive: Search recursively
            
        Returns:
            List of matching file paths
        """
        try:
            path = Path(directory)
            if not path.exists():
                logger.error(f"Directory not found: {directory}")
                return []
            
            if recursive:
                matches = list(path.rglob(pattern))
            else:
                matches = list(path.glob(pattern))
            
            file_paths = [str(m) for m in matches if m.is_file()]
            logger.info(f"Found {len(file_paths)} files matching {pattern} in {directory}")
            return file_paths
        
        except Exception as e:
            logger.error(f"Error searching files: {e}")
            return []
    
    def file_exists(self, file_path: str) -> bool:
        """Check if file exists."""
        return Path(file_path).exists()
    
    def get_file_info(self, file_path: str) -> Optional[dict]:
        """
        Get file information.
        
        Args:
            file_path: Path to file
            
        Returns:
            Dictionary with file info or None
        """
        try:
            path = Path(file_path)
            if not path.exists():
                return None
            
            stat = path.stat()
            return {
                "path": str(path.absolute()),
                "size": stat.st_size,
                "modified": stat.st_mtime,
                "is_file": path.is_file(),
                "is_dir": path.is_dir(),
            }
        
        except Exception as e:
            logger.error(f"Error getting file info: {e}")
            return None

