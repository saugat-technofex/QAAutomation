"""
Page Template
Template for creating new page objects
"""
from pages.base_page import BasePage
from playwright.sync_api import Locator


class TemplatePage(BasePage):
    """
    Template page object for creating new page objects.
    Follows Single Responsibility Principle - handles only this page's elements and actions.
    """
    
    # Locators - Add your page locators here
    # EXAMPLE_BUTTON = "button.example"
    # EXAMPLE_INPUT = "input.example"
    
    def __init__(self, page, config=None):
        """
        Initialize template page.
        
        Args:
            page: Playwright Page object
            config: Environment configuration instance
        """
        super().__init__(page, config)
        self.url = "/template"  # Update with your page URL
    
    def navigate(self):
        """Navigate to the page."""
        self.navigate_to(self.url)
    
    # Add your page methods here

