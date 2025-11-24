"""
Restaurant Login Page Object
Handles restaurant login page interactions
"""
from pages.base_page import BasePage
from playwright.sync_api import Locator, expect
from typing import Optional


class RestaurantLoginPage(BasePage):
    """
    Restaurant login page object.
    Follows Single Responsibility Principle - handles only restaurant login page elements and actions.
    """
    
    # Locators
    EMAIL_INPUT = "input[name='email']"
    PASSWORD_INPUT = "input[name='password']"
    LOGIN_BUTTON = "button[type='submit']"
    ERROR_MESSAGE = ".bg-red-500\\/20, .text-red-200, [class*='error'], [class*='Error']"  # Error message container
    REMEMBER_ME_CHECKBOX = "input#remember-me"
    FORGOT_PASSWORD_LINK = "a[href*='forgot-password']"
    REGISTER_LINK = "a[href*='onboard']"
    DEMO_CREDENTIALS_BUTTON = "button:has-text('Use Demo Credentials')"
    
    def __init__(self, page, config=None):
        """
        Initialize restaurant login page.
        
        Args:
            page: Playwright Page object
            config: Environment configuration instance
        """
        super().__init__(page, config)
        self.url = "/restaurant/auth/login"
    
    def navigate(self):
        """Navigate to the restaurant login page."""
        self.navigate_to(self.url)
        self.wait_for_element(self.EMAIL_INPUT)
    
    def enter_email(self, email: str):
        """
        Enter restaurant email.
        
        Args:
            email: Restaurant email to enter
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
        Perform complete restaurant login action.
        
        Args:
            email: Restaurant email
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
            "div.bg-red-500\\/20 span.text-sm",
            "div.bg-red-500\\/20",
            ".text-red-200",
            "[class*='red-500'] span",
            "[class*='red-500']"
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
                "text=/Invalid username and password/i",
                "text=/Access denied/i",
                "text=/Invalid/i",
                "text=/denied/i"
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
            error_keywords = ["Invalid username and password", "Access denied", "Invalid", "denied"]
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
            "div.bg-red-500\\/20",
            ".text-red-200",
            "text=/Invalid username and password/i",
            "text=/Access denied/i",
            "text=/invalid/i",
            "text=/denied/i",
            "[class*='red-500']",
            "[class*='error']"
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
        if "/restaurant/auth/login" in current_url:
            # Check for any visible error text
            try:
                error_elements = self.page.locator("text=/Invalid|invalid|denied|error|wrong|incorrect/i").all()
                for elem in error_elements:
                    if elem.is_visible(timeout=500):
                        return True
            except:
                pass
        
        return False
    
    def wait_for_redirect_to_dashboard(self, timeout: Optional[int] = None):
        """
        Wait for redirect to restaurant dashboard after successful login.
        
        Args:
            timeout: Optional timeout in milliseconds
        """
        timeout = timeout or self.default_timeout
        self.logger.info("Waiting for redirect to restaurant dashboard")
        # Wait for URL to contain dashboard/restaurant
        self.page.wait_for_url("**/dashboard/restaurant**", timeout=timeout)
    
    def is_on_dashboard(self) -> bool:
        """
        Check if currently on restaurant dashboard.
        
        Returns:
            True if on dashboard, False otherwise
        """
        current_url = self.get_current_url()
        return "/dashboard/restaurant" in current_url
    
    def use_demo_credentials(self):
        """Click demo credentials button (if available in development)."""
        if self.is_element_visible(self.DEMO_CREDENTIALS_BUTTON):
            self.click(self.DEMO_CREDENTIALS_BUTTON)

