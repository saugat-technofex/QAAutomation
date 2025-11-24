"""
Wait Strategies Utility
Follows Single Responsibility Principle - handles wait operations only
"""
import time
from typing import Callable, Optional, Any
from functools import wraps
from playwright.sync_api import Page, Locator
from utils.logger import Logger


class WaitStrategies:
    """
    Wait strategy utilities for Playwright.
    Follows Interface Segregation Principle - provides specific wait methods.
    """
    
    def __init__(self, page: Page):
        """
        Initialize wait strategies.
        
        Args:
            page: Playwright Page object
        """
        self.page = page
        self.logger = Logger().get_logger()
    
    def wait_for_element_visible(self, selector: str, timeout: int = 30000) -> bool:
        """
        Wait for element to be visible.
        
        Args:
            selector: Element selector
            timeout: Timeout in milliseconds
            
        Returns:
            True if element is visible, False otherwise
        """
        try:
            self.page.wait_for_selector(selector, state='visible', timeout=timeout)
            return True
        except Exception as e:
            self.logger.warning(f"Element not visible: {selector} - {str(e)}")
            return False
    
    def wait_for_element_hidden(self, selector: str, timeout: int = 30000) -> bool:
        """
        Wait for element to be hidden.
        
        Args:
            selector: Element selector
            timeout: Timeout in milliseconds
            
        Returns:
            True if element is hidden, False otherwise
        """
        try:
            self.page.wait_for_selector(selector, state='hidden', timeout=timeout)
            return True
        except Exception as e:
            self.logger.warning(f"Element not hidden: {selector} - {str(e)}")
            return False
    
    def wait_for_text(self, selector: str, text: str, timeout: int = 30000) -> bool:
        """
        Wait for element to contain specific text.
        
        Args:
            selector: Element selector
            text: Text to wait for
            timeout: Timeout in milliseconds
            
        Returns:
            True if text is found, False otherwise
        """
        try:
            self.page.wait_for_selector(
                selector,
                state='visible',
                timeout=timeout
            )
            locator = self.page.locator(selector)
            locator.filter(has_text=text).wait_for(timeout=timeout)
            return True
        except Exception as e:
            self.logger.warning(f"Text not found: {text} in {selector} - {str(e)}")
            return False
    
    def wait_for_url(self, url_pattern: str, timeout: int = 30000) -> bool:
        """
        Wait for URL to match pattern.
        
        Args:
            url_pattern: URL pattern (supports regex)
            timeout: Timeout in milliseconds
            
        Returns:
            True if URL matches, False otherwise
        """
        try:
            self.page.wait_for_url(url_pattern, timeout=timeout)
            return True
        except Exception as e:
            self.logger.warning(f"URL pattern not matched: {url_pattern} - {str(e)}")
            return False
    
    def wait_for_network_idle(self, timeout: int = 30000) -> bool:
        """
        Wait for network to be idle.
        
        Args:
            timeout: Timeout in milliseconds
            
        Returns:
            True if network is idle, False otherwise
        """
        try:
            self.page.wait_for_load_state('networkidle', timeout=timeout)
            return True
        except Exception as e:
            self.logger.warning(f"Network not idle: {str(e)}")
            return False
    
    def wait_for_custom_condition(
        self,
        condition: Callable[[], bool],
        timeout: int = 30000,
        interval: int = 500
    ) -> bool:
        """
        Wait for a custom condition to be true.
        
        Args:
            condition: Function that returns True when condition is met
            timeout: Timeout in milliseconds
            interval: Check interval in milliseconds
            
        Returns:
            True if condition is met, False otherwise
        """
        start_time = time.time() * 1000  # Convert to milliseconds
        
        while (time.time() * 1000) - start_time < timeout:
            try:
                if condition():
                    return True
            except Exception as e:
                self.logger.debug(f"Condition check failed: {str(e)}")
            
            time.sleep(interval / 1000)  # Convert to seconds
        
        return False


def retry(max_attempts: int = 3, delay: float = 1.0, exceptions: tuple = (Exception,)):
    """
    Retry decorator for flaky operations.
    Follows Single Responsibility Principle - handles retry logic only.
    
    Args:
        max_attempts: Maximum number of retry attempts
        delay: Delay between retries in seconds
        exceptions: Tuple of exceptions to catch and retry
        
    Returns:
        Decorated function
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger = Logger().get_logger()
            last_exception = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_attempts:
                        logger.warning(
                            f"Attempt {attempt}/{max_attempts} failed for {func.__name__}: {str(e)}. "
                            f"Retrying in {delay} seconds..."
                        )
                        time.sleep(delay)
                    else:
                        logger.error(
                            f"All {max_attempts} attempts failed for {func.__name__}: {str(e)}"
                        )
            
            raise last_exception
        
        return wrapper
    return decorator

