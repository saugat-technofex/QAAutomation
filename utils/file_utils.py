"""
File Utilities
Follows Single Responsibility Principle - handles file operations only
"""
import json
import csv
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
from utils.logger import Logger


class FileUtils:
    """
    File operation utilities.
    Follows Interface Segregation Principle - provides specific file methods.
    """
    
    def __init__(self):
        """Initialize file utilities."""
        self.logger = Logger().get_logger()
    
    def read_json(self, file_path: str) -> Dict[str, Any]:
        """
        Read JSON file.
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            Dictionary containing JSON data
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            self.logger.error(f"Error reading JSON file {file_path}: {str(e)}")
            raise
    
    def write_json(self, file_path: str, data: Dict[str, Any], indent: int = 2):
        """
        Write data to JSON file.
        
        Args:
            file_path: Path to JSON file
            data: Data to write
            indent: JSON indentation
        """
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=indent, ensure_ascii=False)
            self.logger.info(f"JSON file written: {file_path}")
        except Exception as e:
            self.logger.error(f"Error writing JSON file {file_path}: {str(e)}")
            raise
    
    def read_csv(self, file_path: str) -> List[Dict[str, str]]:
        """
        Read CSV file.
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            List of dictionaries (one per row)
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                return list(reader)
        except Exception as e:
            self.logger.error(f"Error reading CSV file {file_path}: {str(e)}")
            raise
    
    def write_csv(self, file_path: str, data: List[Dict[str, Any]], fieldnames: Optional[List[str]] = None):
        """
        Write data to CSV file.
        
        Args:
            file_path: Path to CSV file
            data: List of dictionaries to write
            fieldnames: CSV column names (if None, uses keys from first dict)
        """
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            if not data:
                return
            
            if fieldnames is None:
                fieldnames = list(data[0].keys())
            
            with open(file_path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            self.logger.info(f"CSV file written: {file_path}")
        except Exception as e:
            self.logger.error(f"Error writing CSV file {file_path}: {str(e)}")
            raise
    
    def file_exists(self, file_path: str) -> bool:
        """
        Check if file exists.
        
        Args:
            file_path: Path to file
            
        Returns:
            True if file exists, False otherwise
        """
        return os.path.isfile(file_path)
    
    def directory_exists(self, dir_path: str) -> bool:
        """
        Check if directory exists.
        
        Args:
            dir_path: Path to directory
            
        Returns:
            True if directory exists, False otherwise
        """
        return os.path.isdir(dir_path)
    
    def create_directory(self, dir_path: str):
        """
        Create directory if it doesn't exist.
        
        Args:
            dir_path: Path to directory
        """
        os.makedirs(dir_path, exist_ok=True)
        self.logger.debug(f"Directory created/verified: {dir_path}")
    
    def delete_file(self, file_path: str):
        """
        Delete a file.
        
        Args:
            file_path: Path to file
        """
        try:
            if self.file_exists(file_path):
                os.remove(file_path)
                self.logger.info(f"File deleted: {file_path}")
        except Exception as e:
            self.logger.error(f"Error deleting file {file_path}: {str(e)}")
            raise
    
    def get_file_size(self, file_path: str) -> int:
        """
        Get file size in bytes.
        
        Args:
            file_path: Path to file
            
        Returns:
            File size in bytes
        """
        return os.path.getsize(file_path)
    
    def list_files(self, dir_path: str, pattern: Optional[str] = None) -> List[str]:
        """
        List files in directory.
        
        Args:
            dir_path: Path to directory
            pattern: Optional file pattern (e.g., "*.json")
            
        Returns:
            List of file paths
        """
        path = Path(dir_path)
        if pattern:
            return [str(f) for f in path.glob(pattern)]
        return [str(f) for f in path.iterdir() if f.is_file()]

