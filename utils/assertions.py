"""
Custom Assertion Utilities
Follows Single Responsibility Principle - handles assertions only
"""
from typing import Any, Optional
from playwright.sync_api import Page, Locator
from utils.logger import Logger


class CustomAssertions:
    """
    Custom assertion utilities for better test readability.
    Follows Interface Segregation Principle - provides specific assertion methods.
    """
    
    def __init__(self, page: Optional[Page] = None):
        """
        Initialize custom assertions.
        
        Args:
            page: Optional Playwright Page object
        """
        self.page = page
        self.logger = Logger().get_logger()
    
    def assert_element_visible(self, selector: str, message: Optional[str] = None):
        """
        Assert that element is visible.
        
        Args:
            selector: Element selector
            message: Optional custom error message
        """
        if not self.page:
            raise ValueError("Page object is required for this assertion")
        
        is_visible = self.page.locator(selector).is_visible()
        error_msg = message or f"Element {selector} is not visible"
        
        assert is_visible, error_msg
        self.logger.debug(f"Assertion passed: {selector} is visible")
    
    def assert_element_not_visible(self, selector: str, message: Optional[str] = None):
        """
        Assert that element is not visible.
        
        Args:
            selector: Element selector
            message: Optional custom error message
        """
        if not self.page:
            raise ValueError("Page object is required for this assertion")
        
        is_visible = self.page.locator(selector).is_visible()
        error_msg = message or f"Element {selector} is visible (expected hidden)"
        
        assert not is_visible, error_msg
        self.logger.debug(f"Assertion passed: {selector} is not visible")
    
    def assert_text_contains(self, selector: str, expected_text: str, message: Optional[str] = None):
        """
        Assert that element contains expected text.
        
        Args:
            selector: Element selector
            expected_text: Expected text
            message: Optional custom error message
        """
        if not self.page:
            raise ValueError("Page object is required for this assertion")
        
        actual_text = self.page.locator(selector).inner_text()
        error_msg = message or f"Element {selector} does not contain text '{expected_text}'. Actual: '{actual_text}'"
        
        assert expected_text in actual_text, error_msg
        self.logger.debug(f"Assertion passed: {selector} contains '{expected_text}'")
    
    def assert_url_contains(self, expected_url: str, message: Optional[str] = None):
        """
        Assert that current URL contains expected URL.
        
        Args:
            expected_url: Expected URL pattern
            message: Optional custom error message
        """
        if not self.page:
            raise ValueError("Page object is required for this assertion")
        
        actual_url = self.page.url
        error_msg = message or f"URL does not contain '{expected_url}'. Actual: '{actual_url}'"
        
        assert expected_url in actual_url, error_msg
        self.logger.debug(f"Assertion passed: URL contains '{expected_url}'")
    
    def assert_count(self, selector: str, expected_count: int, message: Optional[str] = None):
        """
        Assert that number of elements matches expected count.
        
        Args:
            selector: Element selector
            expected_count: Expected count
            message: Optional custom error message
        """
        if not self.page:
            raise ValueError("Page object is required for this assertion")
        
        actual_count = self.page.locator(selector).count()
        error_msg = message or f"Element count mismatch. Expected: {expected_count}, Actual: {actual_count}"
        
        assert actual_count == expected_count, error_msg
        self.logger.debug(f"Assertion passed: {selector} count is {expected_count}")
    
    @staticmethod
    def assert_dict_contains(actual: dict, expected: dict, message: Optional[str] = None):
        """
        Assert that actual dictionary contains all keys and values from expected dictionary.
        
        Args:
            actual: Actual dictionary
            expected: Expected dictionary
            message: Optional custom error message
        """
        for key, value in expected.items():
            error_msg = message or f"Key '{key}' not found or value mismatch"
            assert key in actual, f"{error_msg}: Key '{key}' not in actual dict"
            assert actual[key] == value, f"{error_msg}: Expected '{value}', got '{actual[key]}'"
    
    @staticmethod
    def assert_list_contains(items: list, expected_item: Any, message: Optional[str] = None):
        """
        Assert that list contains expected item.
        
        Args:
            items: List to check
            expected_item: Item to find
            message: Optional custom error message
        """
        error_msg = message or f"List does not contain expected item: {expected_item}"
        assert expected_item in items, error_msg

