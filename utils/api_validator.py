"""
API Response Validator
Follows Single Responsibility Principle - handles API response validation only
"""
from typing import Dict, Any, List, Optional
import json
from utils.logger import Logger
from utils.validators import Validators


class APIResponseValidator:
    """
    API response validation utility.
    Follows Single Responsibility Principle - handles API validation only.
    """
    
    def __init__(self):
        """Initialize API response validator."""
        self.logger = Logger().get_logger()
        self.validators = Validators()
    
    def validate_status_code(self, response, expected_status: int) -> bool:
        """
        Validate response status code.
        
        Args:
            response: HTTP response object
            expected_status: Expected status code
            
        Returns:
            True if status code matches, False otherwise
        """
        actual_status = response.status_code
        if actual_status != expected_status:
            self.logger.error(
                f"Status code mismatch. Expected: {expected_status}, Actual: {actual_status}"
            )
            return False
        return True
    
    def validate_response_time(self, response, max_time_ms: int = 1000) -> bool:
        """
        Validate response time.
        
        Args:
            response: HTTP response object
            max_time_ms: Maximum allowed response time in milliseconds
            
        Returns:
            True if response time is acceptable, False otherwise
        """
        if hasattr(response, 'elapsed'):
            elapsed_ms = response.elapsed.total_seconds() * 1000
            if elapsed_ms > max_time_ms:
                self.logger.warning(
                    f"Response time {elapsed_ms:.2f}ms exceeds maximum {max_time_ms}ms"
                )
                return False
        return True
    
    def validate_json_schema(self, response_data: Dict[str, Any], schema: Dict[str, Any]) -> bool:
        """
        Validate JSON response against schema.
        
        Args:
            response_data: Response JSON data
            schema: Expected schema dictionary
            
        Returns:
            True if response matches schema, False otherwise
        """
        try:
            for key, expected_type in schema.items():
                if key not in response_data:
                    self.logger.error(f"Missing key in response: {key}")
                    return False
                
                actual_type = type(response_data[key]).__name__
                expected_type_name = expected_type.__name__ if hasattr(expected_type, '__name__') else str(expected_type)
                
                if not isinstance(response_data[key], expected_type):
                    self.logger.error(
                        f"Type mismatch for key '{key}'. Expected: {expected_type_name}, "
                        f"Got: {actual_type}"
                    )
                    return False
            
            return True
        except Exception as e:
            self.logger.error(f"Schema validation error: {str(e)}")
            return False
    
    def validate_response_contains(self, response_data: Dict[str, Any], expected_data: Dict[str, Any]) -> bool:
        """
        Validate that response contains expected data.
        
        Args:
            response_data: Response JSON data
            expected_data: Expected data dictionary
            
        Returns:
            True if response contains expected data, False otherwise
        """
        for key, expected_value in expected_data.items():
            if key not in response_data:
                self.logger.error(f"Missing key in response: {key}")
                return False
            
            actual_value = response_data[key]
            if actual_value != expected_value:
                self.logger.error(
                    f"Value mismatch for key '{key}'. Expected: {expected_value}, "
                    f"Got: {actual_value}"
                )
                return False
        
        return True
    
    def validate_response_headers(self, response, expected_headers: Dict[str, str]) -> bool:
        """
        Validate response headers.
        
        Args:
            response: HTTP response object
            expected_headers: Expected headers dictionary
            
        Returns:
            True if headers match, False otherwise
        """
        for header_name, expected_value in expected_headers.items():
            actual_value = response.headers.get(header_name)
            if actual_value != expected_value:
                self.logger.error(
                    f"Header mismatch for '{header_name}'. Expected: {expected_value}, "
                    f"Got: {actual_value}"
                )
                return False
        
        return True
    
    def validate_list_response(
        self,
        response_data: List[Dict[str, Any]],
        min_items: Optional[int] = None,
        max_items: Optional[int] = None,
        item_schema: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Validate list response.
        
        Args:
            response_data: Response list data
            min_items: Minimum number of items
            max_items: Maximum number of items
            item_schema: Schema for each item
            
        Returns:
            True if list is valid, False otherwise
        """
        if not isinstance(response_data, list):
            self.logger.error("Response is not a list")
            return False
        
        item_count = len(response_data)
        
        if min_items is not None and item_count < min_items:
            self.logger.error(f"List has {item_count} items, expected at least {min_items}")
            return False
        
        if max_items is not None and item_count > max_items:
            self.logger.error(f"List has {item_count} items, expected at most {max_items}")
            return False
        
        if item_schema:
            for i, item in enumerate(response_data):
                if not self.validate_json_schema(item, item_schema):
                    self.logger.error(f"Item {i} does not match schema")
                    return False
        
        return True
    
    def validate_error_response(
        self,
        response_data: Dict[str, Any],
        expected_error_code: Optional[str] = None,
        expected_error_message: Optional[str] = None
    ) -> bool:
        """
        Validate error response structure.
        
        Args:
            response_data: Response JSON data
            expected_error_code: Expected error code
            expected_error_message: Expected error message
            
        Returns:
            True if error response is valid, False otherwise
        """
        required_fields = ["error", "message"]
        
        for field in required_fields:
            if field not in response_data:
                self.logger.error(f"Missing required error field: {field}")
                return False
        
        if expected_error_code and response_data.get("error") != expected_error_code:
            self.logger.error(
                f"Error code mismatch. Expected: {expected_error_code}, "
                f"Got: {response_data.get('error')}"
            )
            return False
        
        if expected_error_message and expected_error_message not in response_data.get("message", ""):
            self.logger.error(
                f"Error message mismatch. Expected to contain: {expected_error_message}, "
                f"Got: {response_data.get('message')}"
            )
            return False
        
        return True

