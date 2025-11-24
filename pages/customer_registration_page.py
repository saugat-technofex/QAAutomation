"""
Customer Registration Page Object
Handles customer registration page interactions
"""
from pages.base_page import BasePage
from playwright.sync_api import Locator, expect
from typing import Optional


class CustomerRegistrationPage(BasePage):
    """
    Customer registration page object.
    Follows Single Responsibility Principle - handles only customer registration page elements and actions.
    """
    
    # Locators
    FIRST_NAME_INPUT = "input[name='firstName'], input[name='first_name'], input#firstName"
    LAST_NAME_INPUT = "input[name='lastName'], input[name='last_name'], input#lastName"
    EMAIL_INPUT = "input[name='email'], input[type='email'], input#email"
    PHONE_INPUT = "input[name='phone'], input[type='tel'], input#phone"
    PASSWORD_INPUT = "input[name='password'], input[type='password'], input#password"
    CONFIRM_PASSWORD_INPUT = "input[name='confirmPassword'], input[name='confirm_password'], input#confirmPassword"
    REGISTER_BUTTON = "button[type='submit'], button:has-text('Register'), button:has-text('Sign Up')"
    ERROR_MESSAGE = ".bg-red-50, .text-red-700, .error-message"  # Error message container
    SUCCESS_MESSAGE = ".bg-green-50, .text-green-700, .success-message"  # Success message container
    TERMS_CHECKBOX = "input[name='terms'], input[name='agree'], input#terms"
    LOGIN_LINK = "a[href*='login']"
    
    def __init__(self, page, config=None):
        """
        Initialize customer registration page.
        
        Args:
            page: Playwright Page object
            config: Environment configuration instance
        """
        super().__init__(page, config)
        self.url = "/customer/register"
    
    def navigate(self):
        """Navigate to the customer registration page."""
        self.navigate_to(self.url)
        self.wait_for_element(self.EMAIL_INPUT)
    
    def enter_first_name(self, first_name: str):
        """
        Enter first name.
        
        Args:
            first_name: First name to enter
        """
        self.fill(self.FIRST_NAME_INPUT, first_name)
    
    def enter_last_name(self, last_name: str):
        """
        Enter last name.
        
        Args:
            last_name: Last name to enter
        """
        self.fill(self.LAST_NAME_INPUT, last_name)
    
    def enter_email(self, email: str):
        """
        Enter customer email.
        
        Args:
            email: Customer email to enter
        """
        self.fill(self.EMAIL_INPUT, email)
    
    def enter_phone(self, phone: str):
        """
        Enter phone number.
        
        Args:
            phone: Phone number to enter
        """
        self.fill(self.PHONE_INPUT, phone)
    
    def enter_password(self, password: str):
        """
        Enter password.
        
        Args:
            password: Password to enter
        """
        self.fill(self.PASSWORD_INPUT, password)
    
    def enter_confirm_password(self, confirm_password: str):
        """
        Enter confirm password.
        
        Args:
            confirm_password: Confirm password to enter
        """
        self.fill(self.CONFIRM_PASSWORD_INPUT, confirm_password)
    
    def click_register(self):
        """Click register button."""
        self.click(self.REGISTER_BUTTON)
    
    def set_terms_accepted(self, checked: bool = True):
        """
        Set terms and conditions checkbox.
        
        Args:
            checked: Whether to check or uncheck the checkbox
        """
        checkbox = self.page.locator(self.TERMS_CHECKBOX).first
        if checkbox.count() > 0:
            if checked:
                checkbox.check()
            else:
                checkbox.uncheck()
    
    def register(self, email: str, password: str, confirm_password: str = None, 
                 first_name: str = None, last_name: str = None, phone: str = None,
                 accept_terms: bool = True):
        """
        Perform complete customer registration action.
        
        Args:
            email: Customer email
            password: Password
            confirm_password: Confirm password (defaults to password if not provided)
            first_name: First name (optional)
            last_name: Last name (optional)
            phone: Phone number (optional)
            accept_terms: Whether to accept terms and conditions
        """
        if first_name:
            self.enter_first_name(first_name)
        if last_name:
            self.enter_last_name(last_name)
        self.enter_email(email)
        if phone:
            self.enter_phone(phone)
        self.enter_password(password)
        self.enter_confirm_password(confirm_password or password)
        if accept_terms:
            self.set_terms_accepted(True)
        self.click_register()
    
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
            ".error-message",
            "[class*='red-50']",
            "[class*='red-700']",
            "[class*='error']"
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
                "text=/Registration failed/i",
                "text=/Invalid/i",
                "text=/already exists/i",
                "text=/Email already registered/i",
                "text=/failed/i",
                "text=/error/i",
                "text=/validation/i"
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
            error_keywords = ["Registration failed", "Invalid", "already exists", "Email already", 
                            "error", "validation", "required", "password"]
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
            ".error-message",
            "text=/Registration failed/i",
            "text=/Invalid/i",
            "text=/already exists/i",
            "text=/failed/i",
            "text=/error/i",
            "[class*='red-50']",
            "[class*='red-700']",
            "[class*='error']"
        ]
        
        for selector in error_selectors:
            try:
                locator = self.page.locator(selector).first
                if locator.is_visible(timeout=2000):
                    return True
            except:
                continue
        
        # Also check if we're still on registration page (indicates error)
        current_url = self.get_current_url()
        if "/customer/register" in current_url:
            # Check for any visible error text
            try:
                error_elements = self.page.locator("text=/failed|invalid|error|wrong|already exists|validation/i").all()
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
                ".success-message",
                "text=/Registration successful/i",
                "text=/successful/i",
                "text=/Welcome/i",
                "text=/Account created/i"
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
    
    def wait_for_redirect_after_registration(self, timeout: Optional[int] = None):
        """
        Wait for redirect after successful registration (usually to login or dashboard).
        
        Args:
            timeout: Optional timeout in milliseconds
        """
        timeout = timeout or self.default_timeout
        self.logger.info("Waiting for redirect after registration")
        
        # Wait a bit for registration to process
        self.page.wait_for_timeout(2000)
        
        # Check if success message is visible (indicates registration was successful)
        if self.is_success_visible():
            self.logger.info("Success message detected, waiting for redirect")
            # Wait for redirect after success message
            self.page.wait_for_timeout(1000)
        
        # Wait for URL to change away from registration page
        try:
            # Wait for URL to contain login or dashboard
            self.page.wait_for_url(
                lambda url: "/customer/login" in url or "/customer/dashboard" in url or "/customer/verify" in url,
                timeout=timeout
            )
        except Exception:
            # Fallback: check current URL
            current_url = self.get_current_url()
            if "/customer/register" not in current_url:
                return
            # If still on registration but success message was shown, wait a bit more
            if self.is_success_visible():
                self.page.wait_for_timeout(3000)
                current_url = self.get_current_url()
                if "/customer/register" not in current_url:
                    return
            raise
    
    def is_registration_successful(self) -> bool:
        """
        Check if registration was successful (redirected away from registration page).
        
        Returns:
            True if registration successful, False otherwise
        """
        current_url = self.get_current_url()
        # Registration is successful if we're redirected away from registration page
        # and either on login, dashboard, or verification page
        return "/customer/register" not in current_url and (
            "/customer/login" in current_url or 
            "/customer/dashboard" in current_url or
            "/customer/verify" in current_url or
            self.is_success_visible()
        )
    
    def is_validation_error_visible(self) -> bool:
        """
        Check if form validation error is visible (HTML5 validation).
        
        Returns:
            True if validation error is visible, False otherwise
        """
        try:
            # Check for HTML5 validation on input fields
            inputs = [
                self.FIRST_NAME_INPUT,
                self.LAST_NAME_INPUT,
                self.EMAIL_INPUT,
                self.PASSWORD_INPUT,
                self.CONFIRM_PASSWORD_INPUT
            ]
            
            for input_selector in inputs:
                try:
                    input_element = self.page.locator(input_selector).first
                    if input_element.count() > 0:
                        # Check if field has :invalid pseudo-class (indicates validation error)
                        is_invalid = self.page.evaluate(
                            f"document.querySelector('{input_selector.split(',')[0].strip()}')?.validity.valid === false"
                        )
                        if is_invalid:
                            return True
                except:
                    continue
        except:
            pass
        
        return False

