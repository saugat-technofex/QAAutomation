"""
Validation Utilities
Follows Single Responsibility Principle - handles data validation only
"""
import re
from typing import Any, Optional
from datetime import datetime
from utils.logger import Logger


class Validators:
    """
    Data validation utilities.
    Follows Interface Segregation Principle - provides specific validation methods.
    """
    
    def __init__(self):
        """Initialize validators."""
        self.logger = Logger().get_logger()
    
    @staticmethod
    def is_valid_email(email: str) -> bool:
        """
        Validate email format.
        
        Args:
            email: Email address to validate
            
        Returns:
            True if valid, False otherwise
        """
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def is_valid_phone(phone: str) -> bool:
        """
        Validate phone number format (supports international format).
        
        Args:
            phone: Phone number to validate
            
        Returns:
            True if valid, False otherwise
        """
        # Remove spaces, dashes, and parentheses
        cleaned = re.sub(r'[\s\-\(\)]', '', phone)
        # Check for international format (+ followed by digits) or local format
        pattern = r'^(\+\d{1,3})?\d{7,15}$'
        return bool(re.match(pattern, cleaned))
    
    @staticmethod
    def is_valid_url(url: str) -> bool:
        """
        Validate URL format.
        
        Args:
            url: URL to validate
            
        Returns:
            True if valid, False otherwise
        """
        pattern = r'^https?://(?:[-\w.])+(?::\d+)?(?:\/(?:[\w\/_.])*)?(?:\?(?:[\w&=%.])*)?(?:#(?:\w*))?$'
        return bool(re.match(pattern, url))
    
    @staticmethod
    def is_valid_date(date_string: str, format_string: str = "%Y-%m-%d") -> bool:
        """
        Validate date format.
        
        Args:
            date_string: Date string to validate
            format_string: Expected date format
            
        Returns:
            True if valid, False otherwise
        """
        try:
            datetime.strptime(date_string, format_string)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def is_valid_credit_card(card_number: str) -> bool:
        """
        Validate credit card number using Luhn algorithm.
        
        Args:
            card_number: Credit card number to validate
            
        Returns:
            True if valid, False otherwise
        """
        # Remove spaces and dashes
        card_number = re.sub(r'[\s\-]', '', card_number)
        
        # Check if all digits
        if not card_number.isdigit():
            return False
        
        # Luhn algorithm
        def luhn_check(card_num):
            def digits_of(n):
                return [int(d) for d in str(n)]
            digits = digits_of(card_num)
            odd_digits = digits[-1::-2]
            even_digits = digits[-2::-2]
            checksum = sum(odd_digits)
            for d in even_digits:
                checksum += sum(digits_of(d * 2))
            return checksum % 10 == 0
        
        return luhn_check(card_number)
    
    @staticmethod
    def is_valid_zip_code(zip_code: str, country: str = "US") -> bool:
        """
        Validate zip/postal code.
        
        Args:
            zip_code: Zip code to validate
            country: Country code (default: US)
            
        Returns:
            True if valid, False otherwise
        """
        patterns = {
            "US": r'^\d{5}(-\d{4})?$',
            "CA": r'^[A-Za-z]\d[A-Za-z] ?\d[A-Za-z]\d$',
            "UK": r'^[A-Z]{1,2}\d[A-Z\d]? ?\d[A-Z]{2}$',
        }
        
        pattern = patterns.get(country.upper(), patterns["US"])
        return bool(re.match(pattern, zip_code))
    
    @staticmethod
    def is_not_empty(value: Any) -> bool:
        """
        Check if value is not empty.
        
        Args:
            value: Value to check
            
        Returns:
            True if not empty, False otherwise
        """
        if value is None:
            return False
        if isinstance(value, str):
            return bool(value.strip())
        if isinstance(value, (list, dict, tuple)):
            return len(value) > 0
        return True
    
    @staticmethod
    def is_numeric(value: str) -> bool:
        """
        Check if value is numeric.
        
        Args:
            value: Value to check
            
        Returns:
            True if numeric, False otherwise
        """
        try:
            float(value)
            return True
        except (ValueError, TypeError):
            return False

