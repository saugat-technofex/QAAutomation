"""
Base Page Class
Follows Single Responsibility Principle - handles page interactions only
Follows Liskov Substitution Principle - can be substituted by any page class
"""
from typing import Optional, List
from playwright.sync_api import Page, Locator, expect
from config.environment_config import EnvironmentConfig
from utils.logger import Logger


class BasePage:
    """
    Base class for all page objects.
    Follows Open/Closed Principle - open for extension, closed for modification.
    """
    
    def __init__(self, page: Page, config: EnvironmentConfig = None):
        """
        Initialize base page.
        
        Args:
            page: Playwright Page object
            config: Environment configuration instance
        """
        self.page = page
        self.config = config or EnvironmentConfig()
        self.logger = Logger().get_logger()
        self.base_url = self.config.get('app.base_url')
        self.default_timeout = self.config.get('timeouts.default', 30000)
    
    def navigate_to(self, path: str = ""):
        """
        Navigate to a URL.
        
        Args:
            path: URL path to navigate to (relative to base_url)
        """
        url = f"{self.base_url}/{path.lstrip('/')}" if path else self.base_url
        self.logger.info(f"Navigating to: {url}")
        self.page.goto(url, wait_until='networkidle', timeout=self.config.get('timeouts.navigation', 60000))
    
    def click(self, selector: str, timeout: Optional[int] = None):
        """
        Click an element.
        
        Args:
            selector: CSS selector or locator string
            timeout: Optional timeout in milliseconds
        """
        timeout = timeout or self.default_timeout
        self.logger.debug(f"Clicking element: {selector}")
        self.page.click(selector, timeout=timeout)
    
    def fill(self, selector: str, value: str, timeout: Optional[int] = None):
        """
        Fill an input field.
        
        Args:
            selector: CSS selector or locator string
            value: Value to fill
            timeout: Optional timeout in milliseconds
        """
        timeout = timeout or self.default_timeout
        self.logger.debug(f"Filling {selector} with value: {value}")
        self.page.fill(selector, value, timeout=timeout)
    
    def get_text(self, selector: str, timeout: Optional[int] = None) -> str:
        """
        Get text content of an element.
        
        Args:
            selector: CSS selector or locator string
            timeout: Optional timeout in milliseconds
            
        Returns:
            Text content of the element
        """
        timeout = timeout or self.default_timeout
        self.logger.debug(f"Getting text from: {selector}")
        return self.page.locator(selector).inner_text(timeout=timeout)
    
    def wait_for_element(self, selector: str, timeout: Optional[int] = None):
        """
        Wait for element to be visible.
        
        Args:
            selector: CSS selector or locator string
            timeout: Optional timeout in milliseconds
        """
        timeout = timeout or self.default_timeout
        self.logger.debug(f"Waiting for element: {selector}")
        self.page.wait_for_selector(selector, state='visible', timeout=timeout)
    
    def is_element_visible(self, selector: str, timeout: Optional[int] = None) -> bool:
        """
        Check if element is visible.
        
        Args:
            selector: CSS selector or locator string
            timeout: Optional timeout in milliseconds
            
        Returns:
            True if element is visible, False otherwise
        """
        timeout = timeout or self.default_timeout
        try:
            self.page.wait_for_selector(selector, state='visible', timeout=timeout)
            return True
        except Exception:
            return False
    
    def get_locator(self, selector: str) -> Locator:
        """
        Get Playwright Locator object.
        
        Args:
            selector: CSS selector or locator string
            
        Returns:
            Playwright Locator object
        """
        return self.page.locator(selector)
    
    def take_screenshot(self, filename: str):
        """
        Take a screenshot.
        
        Args:
            filename: Name of the screenshot file
        """
        self.logger.info(f"Taking screenshot: {filename}")
        self.page.screenshot(path=filename)
    
    def wait_for_url(self, url_pattern: str, timeout: Optional[int] = None):
        """
        Wait for URL to match pattern.
        
        Args:
            url_pattern: URL pattern to wait for
            timeout: Optional timeout in milliseconds
        """
        timeout = timeout or self.default_timeout
        self.logger.debug(f"Waiting for URL pattern: {url_pattern}")
        self.page.wait_for_url(url_pattern, timeout=timeout)
    
    def get_current_url(self) -> str:
        """
        Get current page URL.
        
        Returns:
            Current URL
        """
        return self.page.url
    
    def reload(self):
        """Reload the current page."""
        self.logger.info("Reloading page")
        self.page.reload(wait_until='networkidle')

