"""
Locator Strategies Utility
Follows Single Responsibility Principle - handles locator management only
"""
from typing import Dict, Optional
from playwright.sync_api import Page, Locator
from utils.logger import Logger


class LocatorStrategies:
    """
    Locator strategy utilities for better element identification.
    Follows Interface Segregation Principle - provides specific locator methods.
    """
    
    def __init__(self, page: Page):
        """
        Initialize locator strategies.
        
        Args:
            page: Playwright Page object
        """
        self.page = page
        self.logger = Logger().get_logger()
    
    def by_text(self, text: str, exact: bool = False) -> Locator:
        """
        Get locator by text content.
        
        Args:
            text: Text to search for
            exact: Whether to match exact text
            
        Returns:
            Locator object
        """
        if exact:
            return self.page.get_by_text(text, exact=True)
        return self.page.get_by_text(text)
    
    def by_role(self, role: str, name: Optional[str] = None, **kwargs) -> Locator:
        """
        Get locator by ARIA role.
        
        Args:
            role: ARIA role (button, textbox, etc.)
            name: Accessible name
            **kwargs: Additional role options
            
        Returns:
            Locator object
        """
        return self.page.get_by_role(role, name=name, **kwargs)
    
    def by_label(self, label: str) -> Locator:
        """
        Get locator by label text.
        
        Args:
            label: Label text
            
        Returns:
            Locator object
        """
        return self.page.get_by_label(label)
    
    def by_placeholder(self, placeholder: str) -> Locator:
        """
        Get locator by placeholder text.
        
        Args:
            placeholder: Placeholder text
            
        Returns:
            Locator object
        """
        return self.page.get_by_placeholder(placeholder)
    
    def by_test_id(self, test_id: str) -> Locator:
        """
        Get locator by test ID attribute.
        
        Args:
            test_id: Test ID value
            
        Returns:
            Locator object
        """
        return self.page.get_by_test_id(test_id)
    
    def by_alt_text(self, alt_text: str) -> Locator:
        """
        Get locator by alt text (for images).
        
        Args:
            alt_text: Alt text value
            
        Returns:
            Locator object
        """
        return self.page.get_by_alt_text(alt_text)
    
    def by_title(self, title: str) -> Locator:
        """
        Get locator by title attribute.
        
        Args:
            title: Title value
            
        Returns:
            Locator object
        """
        return self.page.get_by_title(title)
    
    def combine_locators(self, *locators: Locator) -> Locator:
        """
        Combine multiple locators (AND condition).
        
        Args:
            *locators: Multiple locator objects
            
        Returns:
            Combined locator
        """
        if not locators:
            raise ValueError("At least one locator is required")
        
        combined = locators[0]
        for locator in locators[1:]:
            combined = combined.and_(locator)
        
        return combined
    
    def get_nth_element(self, selector: str, index: int) -> Locator:
        """
        Get nth element matching selector.
        
        Args:
            selector: Element selector
            index: Zero-based index
            
        Returns:
            Locator for nth element
        """
        return self.page.locator(selector).nth(index)
    
    def get_parent(self, locator: Locator) -> Locator:
        """
        Get parent element of locator.
        
        Args:
            locator: Child locator
            
        Returns:
            Parent locator
        """
        return locator.locator("..")
    
    def get_sibling(self, locator: Locator, sibling_selector: str) -> Locator:
        """
        Get sibling element of locator.
        
        Args:
            locator: Reference locator
            sibling_selector: Sibling selector
            
        Returns:
            Sibling locator
        """
        return self.get_parent(locator).locator(sibling_selector)

