"""
Customer Login Page Object
Handles customer login page interactions
"""
from pages.base_page import BasePage
from playwright.sync_api import Locator, expect
from typing import Optional


class CustomerLoginPage(BasePage):
    """
    Customer login page object.
    Follows Single Responsibility Principle - handles only customer login page elements and actions.
    """
    
    # Locators
    EMAIL_INPUT = "input[name='email'], input#email"
    PASSWORD_INPUT = "input[name='password'], input#password"
    LOGIN_BUTTON = "button[type='submit']"
    ERROR_MESSAGE = ".bg-red-50, .text-red-700"  # Error message container
    SUCCESS_MESSAGE = ".bg-green-50, .text-green-700"  # Success message container
    REMEMBER_ME_CHECKBOX = "input#remember-me"
    FORGOT_PASSWORD_LINK = "a[href*='forgot']"
    SIGN_UP_LINK = "a[href*='register']"
    
    def __init__(self, page, config=None):
        """
        Initialize customer login page.
        
        Args:
            page: Playwright Page object
            config: Environment configuration instance
        """
        super().__init__(page, config)
        self.url = "/customer/login"
    
    def navigate(self):
        """Navigate to the customer login page."""
        self.navigate_to(self.url)
        self.wait_for_element(self.EMAIL_INPUT)
    
    def enter_email(self, email: str):
        """
        Enter customer email.
        
        Args:
            email: Customer email to enter
        """
        self.fill(self.EMAIL_INPUT, email)
    
    def enter_password(self, password: str):
        """
        Enter password.
        
        Args:
            password: Password to enter
        """
        self.fill(self.PASSWORD_INPUT, password)
    
    def click_login(self):
        """Click login button."""
        self.click(self.LOGIN_BUTTON)
    
    def set_remember_me(self, checked: bool = True):
        """
        Set remember me checkbox.
        
        Args:
            checked: Whether to check or uncheck the checkbox
        """
        checkbox = self.page.locator(self.REMEMBER_ME_CHECKBOX)
        if checked:
            checkbox.check()
        else:
            checkbox.uncheck()
    
    def login(self, email: str, password: str, remember_me: bool = False):
        """
        Perform complete customer login action.
        
        Args:
            email: Customer email
            password: Password
            remember_me: Whether to check remember me
        """
        self.enter_email(email)
        self.enter_password(password)
        if remember_me:
            self.set_remember_me(True)
        self.click_login()
    
    def get_error_message(self) -> str:
        """
        Get error message text.
        
        Returns:
            Error message text
        """
        # Wait a bit for error message to appear
        self.page.wait_for_timeout(1000)
        
        # Try multiple selectors to find error message
        error_selectors = [
            ".bg-red-50 .text-red-700",
            ".bg-red-50",
            ".text-red-700",
            "[class*='red-50']",
            "[class*='red-700']"
        ]
        
        for selector in error_selectors:
            try:
                locator = self.page.locator(selector).first
                if locator.is_visible(timeout=2000):
                    text = locator.inner_text()
                    if text and text.strip():
                        return text.strip()
            except:
                continue
        
        # Try to find any text containing error keywords
        try:
            error_patterns = [
                "text=/Login failed/i",
                "text=/Invalid/i",
                "text=/failed/i",
                "text=/error/i"
            ]
            for pattern in error_patterns:
                error_text = self.page.locator(pattern).first
                if error_text.is_visible(timeout=1000):
                    text = error_text.inner_text()
                    if text and text.strip():
                        return text.strip()
        except:
            pass
        
        # Fallback: search for any visible error text in the page
        try:
            page_text = self.page.locator("body").inner_text()
            error_keywords = ["Login failed", "Invalid", "failed", "error", "check your credentials"]
            for keyword in error_keywords:
                if keyword.lower() in page_text.lower():
                    # Try to extract the sentence containing the keyword
                    lines = page_text.split('\n')
                    for line in lines:
                        if keyword.lower() in line.lower():
                            return line.strip()
        except:
            pass
        
        return ""
    
    def is_error_visible(self) -> bool:
        """
        Check if error message is visible.
        
        Returns:
            True if error is visible, False otherwise
        """
        # Wait a bit for error message to appear after form submission
        self.page.wait_for_timeout(2000)
        
        # Try multiple selectors for error messages
        error_selectors = [
            "div.bg-red-50",
            ".text-red-700",
            "text=/Login failed/i",
            "text=/Invalid/i",
            "text=/failed/i",
            "[class*='red-50']",
            "[class*='red-700']"
        ]
        
        for selector in error_selectors:
            try:
                locator = self.page.locator(selector).first
                if locator.is_visible(timeout=2000):
                    return True
            except:
                continue
        
        # Also check if we're still on login page (indicates error)
        current_url = self.get_current_url()
        if "/customer/login" in current_url:
            # Check for any visible error text
            try:
                error_elements = self.page.locator("text=/failed|invalid|error|wrong|incorrect/i").all()
                for elem in error_elements:
                    if elem.is_visible(timeout=500):
                        return True
            except:
                pass
        
        return False
    
    def is_success_visible(self) -> bool:
        """
        Check if success message is visible.
        
        Returns:
            True if success message is visible, False otherwise
        """
        try:
            success_selectors = [
                ".bg-green-50",
                ".text-green-700",
                "text=/Login successful/i",
                "text=/successful/i"
            ]
            
            for selector in success_selectors:
                try:
                    locator = self.page.locator(selector).first
                    if locator.is_visible(timeout=2000):
                        return True
                except:
                    continue
        except:
            pass
        
        return False
    
    def wait_for_redirect_to_dashboard(self, timeout: Optional[int] = None):
        """
        Wait for redirect to customer dashboard after successful login.
        
        Args:
            timeout: Optional timeout in milliseconds
        """
        timeout = timeout or self.default_timeout
        self.logger.info("Waiting for redirect to customer dashboard")
        
        # Wait a bit for login to process and redirect to start
        self.page.wait_for_timeout(2000)
        
        # Check if success message is visible (indicates login was successful)
        if self.is_success_visible():
            self.logger.info("Success message detected, waiting for redirect")
            # Wait for redirect after success message
            self.page.wait_for_timeout(1000)
        
        # Wait for URL to change away from login page or to dashboard
        try:
            # Wait for URL to contain customer/dashboard or to change from login
            self.page.wait_for_url(
                lambda url: "/customer/dashboard" in url or ("/customer/login" not in url and "/customer" in url),
                timeout=timeout
            )
        except Exception:
            # Fallback: check current URL
            current_url = self.get_current_url()
            if "/customer/dashboard" in current_url:
                return
            # If still on login but success message was shown, wait a bit more
            if self.is_success_visible():
                self.page.wait_for_timeout(3000)
                current_url = self.get_current_url()
                if "/customer/dashboard" in current_url:
                    return
            raise
    
    def is_on_dashboard(self) -> bool:
        """
        Check if currently on customer dashboard.
        
        Returns:
            True if on dashboard, False otherwise
        """
        current_url = self.get_current_url()
        return "/customer/dashboard" in current_url

