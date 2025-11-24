"""
Helper Utilities
Follows Single Responsibility Principle - provides utility functions
"""
import random
import string
from typing import Optional
from datetime import datetime, timedelta


class Helpers:
    """
    Helper utility class with common functions.
    Follows Interface Segregation Principle - provides specific helper methods.
    """
    
    @staticmethod
    def generate_random_string(length: int = 10, include_digits: bool = True) -> str:
        """
        Generate a random string.
        
        Args:
            length: Length of the string
            include_digits: Whether to include digits
            
        Returns:
            Random string
        """
        chars = string.ascii_letters
        if include_digits:
            chars += string.digits
        return ''.join(random.choice(chars) for _ in range(length))
    
    @staticmethod
    def generate_random_email(domain: str = "example.com") -> str:
        """
        Generate a random email address.
        
        Args:
            domain: Email domain
            
        Returns:
            Random email address
        """
        username = Helpers.generate_random_string(8, include_digits=False).lower()
        return f"{username}@{domain}"
    
    @staticmethod
    def generate_random_number(min_value: int = 1, max_value: int = 100) -> int:
        """
        Generate a random number.
        
        Args:
            min_value: Minimum value
            max_value: Maximum value
            
        Returns:
            Random number
        """
        return random.randint(min_value, max_value)
    
    @staticmethod
    def get_timestamp(format_string: str = "%Y%m%d_%H%M%S") -> str:
        """
        Get current timestamp as string.
        
        Args:
            format_string: Timestamp format string
            
        Returns:
            Formatted timestamp string
        """
        return datetime.now().strftime(format_string)
    
    @staticmethod
    def get_future_date(days: int = 30, format_string: str = "%Y-%m-%d") -> str:
        """
        Get a future date.
        
        Args:
            days: Number of days in the future
            format_string: Date format string
            
        Returns:
            Formatted future date string
        """
        future_date = datetime.now() + timedelta(days=days)
        return future_date.strftime(format_string)
    
    @staticmethod
    def get_past_date(days: int = 30, format_string: str = "%Y-%m-%d") -> str:
        """
        Get a past date.
        
        Args:
            days: Number of days in the past
            format_string: Date format string
            
        Returns:
            Formatted past date string
        """
        past_date = datetime.now() - timedelta(days=days)
        return past_date.strftime(format_string)
    
    @staticmethod
    def wait_for_condition(condition_func, timeout: int = 30, interval: float = 0.5):
        """
        Wait for a condition to be true.
        
        Args:
            condition_func: Function that returns True when condition is met
            timeout: Maximum time to wait in seconds
            interval: Time between checks in seconds
            
        Returns:
            True if condition met, False if timeout
        """
        import time
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            if condition_func():
                return True
            time.sleep(interval)
        
        return False

