"""
Data-Driven Testing Utilities
Follows Single Responsibility Principle - handles data-driven testing only
"""
import csv
from typing import List, Dict, Any, Iterator, Optional
from pathlib import Path
from utils.logger import Logger
from utils.file_utils import FileUtils


class DataDrivenHelper:
    """
    Data-driven testing helper.
    Follows Single Responsibility Principle - handles data-driven test support only.
    """
    
    def __init__(self):
        """Initialize data-driven helper."""
        self.logger = Logger().get_logger()
        self.file_utils = FileUtils()
    
    def load_test_data_from_csv(self, csv_path: str) -> List[Dict[str, str]]:
        """
        Load test data from CSV file.
        
        Args:
            csv_path: Path to CSV file
            
        Returns:
            List of dictionaries (one per row)
        """
        try:
            data = self.file_utils.read_csv(csv_path)
            self.logger.info(f"Loaded {len(data)} test cases from {csv_path}")
            return data
        except Exception as e:
            self.logger.error(f"Failed to load CSV data: {str(e)}")
            raise
    
    def load_test_data_from_json(self, json_path: str, key: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Load test data from JSON file.
        
        Args:
            json_path: Path to JSON file
            key: Optional key to extract from JSON (if JSON is nested)
            
        Returns:
            List of test data dictionaries
        """
        try:
            data = self.file_utils.read_json(json_path)
            
            if key:
                if key not in data:
                    raise KeyError(f"Key '{key}' not found in JSON file")
                data = data[key]
            
            # If data is a single dict, wrap it in a list
            if isinstance(data, dict):
                data = [data]
            
            if not isinstance(data, list):
                raise ValueError("JSON data must be a list or dictionary")
            
            self.logger.info(f"Loaded {len(data)} test cases from {json_path}")
            return data
        except Exception as e:
            self.logger.error(f"Failed to load JSON data: {str(e)}")
            raise
    
    def generate_test_ids(self, test_data: List[Dict[str, Any]], id_field: str = "test_id") -> List[str]:
        """
        Generate test IDs from test data.
        
        Args:
            test_data: List of test data dictionaries
            id_field: Field name to use for test ID
            
        Returns:
            List of test IDs
        """
        test_ids = []
        for i, data in enumerate(test_data):
            if id_field in data:
                test_ids.append(str(data[id_field]))
            else:
                test_ids.append(f"test_{i+1}")
        
        return test_ids
    
    def filter_test_data(
        self,
        test_data: List[Dict[str, Any]],
        filter_dict: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Filter test data based on criteria.
        
        Args:
            test_data: List of test data dictionaries
            filter_dict: Filter criteria (key-value pairs)
            
        Returns:
            Filtered list of test data
        """
        filtered = []
        for data in test_data:
            match = True
            for key, value in filter_dict.items():
                if key not in data or data[key] != value:
                    match = False
                    break
            if match:
                filtered.append(data)
        
        self.logger.info(f"Filtered {len(filtered)} test cases from {len(test_data)}")
        return filtered
    
    def parameterize_test_data(
        self,
        test_data: List[Dict[str, Any]],
        param_names: List[str]
    ) -> List[tuple]:
        """
        Prepare test data for pytest parametrize.
        
        Args:
            test_data: List of test data dictionaries
            param_names: List of parameter names to extract
            
        Returns:
            List of tuples for pytest.mark.parametrize
        """
        parametrized = []
        for data in test_data:
            params = tuple(data.get(name) for name in param_names)
            parametrized.append(params)
        
        return parametrized


def pytest_csv_data(csv_path: str):
    """
    Pytest fixture decorator for CSV test data.
    
    Args:
        csv_path: Path to CSV file
        
    Returns:
        Pytest fixture function
    """
    def _fixture():
        helper = DataDrivenHelper()
        return helper.load_test_data_from_csv(csv_path)
    
    return _fixture


def pytest_json_data(json_path: str, key: Optional[str] = None):
    """
    Pytest fixture decorator for JSON test data.
    
    Args:
        json_path: Path to JSON file
        key: Optional key to extract from JSON
        
    Returns:
        Pytest fixture function
    """
    def _fixture():
        helper = DataDrivenHelper()
        return helper.load_test_data_from_json(json_path, key)
    
    return _fixture

