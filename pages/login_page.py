"""
Login Page Object Model
Handles all interactions with the login page
"""
from typing import Optional
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from utils.logger import Logger


class LoginPage(BasePage):
    """
    Page Object Model for Login Page.
    Handles login form interactions, OTP input, and navigation.
    """
    
    # Locators - Update these based on actual page structure
    EMAIL_INPUT = "input[type='email'], input[name='email'], input[id*='email'], input[placeholder*='email' i]"
    STAFF_CODE_INPUT = "input[name='staffCode'], input[id*='staffCode'], input[id*='staff'], input[placeholder*='staff' i]"
    PASSWORD_INPUT = "input[type='password'], input[name='password'], input[id*='password']"
    LOGIN_BUTTON = "button[type='submit'], button:has-text('Login'), button:has-text('Sign In'), button.login-button"
    OTP_INPUT = "input[name='otp'], input[id*='otp'], input[placeholder*='otp' i], input[placeholder*='code' i]"
    OTP_SUBMIT_BUTTON = "button:has-text('Verify'), button:has-text('Submit'), button[type='submit']"
    ERROR_MESSAGE = ".error-message, .alert-danger, [role='alert'], .error, .invalid-feedback"
    SUCCESS_MESSAGE = ".success-message, .alert-success"
    LOADING_SPINNER = ".spinner, .loading, [class*='loading'], [class*='spinner']"
    
    def __init__(self, page: Page, config=None):
        """
        Initialize Login Page.
        
        Args:
            page: Playwright Page object
            config: Environment configuration instance
        """
        super().__init__(page, config)
        self.logger = Logger().get_logger()
        self.url = "/login"
    
    def navigate(self):
        """Navigate to login page."""
        self.logger.info("Navigating to login page")
        self.navigate_to(self.url)
        self.wait_for_page_load()
    
    def wait_for_page_load(self, timeout: Optional[int] = None):
        """Wait for login page to be fully loaded."""
        timeout = timeout or self.default_timeout
        try:
            # Wait for email input to be visible (assuming it's always present)
            self.wait_for_element(self.EMAIL_INPUT, timeout=timeout)
            self.logger.info("Login page loaded successfully")
        except Exception as e:
            self.logger.warning(f"Login page may not be fully loaded: {str(e)}")
    
    def _find_element_by_multiple_selectors(self, selectors: str, timeout: Optional[int] = None):
        """
        Find element using multiple selector strategies.
        Tries each selector until one works.
        
        Args:
            selectors: Comma-separated CSS selectors
            timeout: Optional timeout in milliseconds
            
        Returns:
            Playwright Locator object
        """
        timeout = timeout or self.default_timeout
        selector_list = [s.strip() for s in selectors.split(',')]
        
        for selector in selector_list:
            try:
                locator = self.page.locator(selector).first
                locator.wait_for(state='visible', timeout=5000)
                self.logger.debug(f"Found element using selector: {selector}")
                return locator
            except Exception as e:
                self.logger.debug(f"Selector '{selector}' did not work: {str(e)}")
                continue
        
        # If none worked, raise error
        raise ValueError(f"Could not find element using any of these selectors: {selectors}")
    
    def enter_email(self, email: str):
        """
        Enter email address.
        
        Args:
            email: Email address to enter
        """
        self.logger.info(f"Entering email: {email}")
        
        # Find email input using multiple selector strategies
        email_locator = self._find_element_by_multiple_selectors(self.EMAIL_INPUT)
        
        # Clear the field first
        email_locator.clear()
        
        # Fill the field
        email_locator.fill(email)
        
        # Verify the value was entered
        entered_value = email_locator.input_value()
        if entered_value != email:
            self.logger.warning(f"Email value mismatch. Expected: {email}, Got: {entered_value}")
            # Try filling again
            email_locator.fill("")
            email_locator.fill(email)
            entered_value = email_locator.input_value()
            if entered_value != email:
                self.logger.error(f"Failed to enter email. Expected: {email}, Got: {entered_value}")
                raise ValueError(f"Failed to enter email. Expected: {email}, Got: {entered_value}")
        
        self.logger.info(f"Successfully entered email: {email}")
    
    def enter_staff_code(self, staff_code: str):
        """
        Enter staff code.
        
        Args:
            staff_code: Staff code to enter
        """
        self.logger.info(f"Entering staff code: {staff_code}")
        
        # Convert to string if not already
        staff_code = str(staff_code) if staff_code else ""
        
        # Find staff code input using multiple selector strategies
        staff_code_locator = self._find_element_by_multiple_selectors(self.STAFF_CODE_INPUT)
        
        # Clear the field first
        staff_code_locator.clear()
        
        # Fill the field
        staff_code_locator.fill(staff_code)
        
        # Verify the value was entered
        entered_value = staff_code_locator.input_value()
        if entered_value != staff_code:
            self.logger.warning(f"Staff code value mismatch. Expected: {staff_code}, Got: {entered_value}")
            # Try filling again
            staff_code_locator.fill("")
            staff_code_locator.fill(staff_code)
            entered_value = staff_code_locator.input_value()
            if entered_value != staff_code:
                self.logger.error(f"Failed to enter staff code. Expected: {staff_code}, Got: {entered_value}")
                raise ValueError(f"Failed to enter staff code. Expected: {staff_code}, Got: {entered_value}")
        
        self.logger.info(f"Successfully entered staff code: {staff_code}")
    
    def enter_password(self, password: str):
        """
        Enter password.
        
        Args:
            password: Password to enter
        """
        self.logger.info("Entering password")
        
        # Find password input using multiple selector strategies
        password_locator = self._find_element_by_multiple_selectors(self.PASSWORD_INPUT)
        
        # Clear the field first
        password_locator.clear()
        
        # Fill the field
        password_locator.fill(password)
        
        # Verify the value was entered (check length since password is masked)
        entered_length = len(password_locator.input_value())
        expected_length = len(password)
        if entered_length != expected_length:
            self.logger.warning(f"Password length mismatch. Expected length: {expected_length}, Got: {entered_length}")
            # Try filling again
            password_locator.fill("")
            password_locator.fill(password)
            entered_length = len(password_locator.input_value())
            if entered_length != expected_length:
                self.logger.error(f"Failed to enter password. Expected length: {expected_length}, Got: {entered_length}")
                raise ValueError(f"Failed to enter password. Expected length: {expected_length}, Got: {entered_length}")
        
        self.logger.info("Successfully entered password")
    
    def click_login(self):
        """Click login button."""
        self.logger.info("Clicking login button")
        try:
            self.click(self.LOGIN_BUTTON)
        except Exception as e:
            self.logger.error(f"Failed to click login button: {str(e)}")
            # Try alternative locators
            try:
                self.page.click("button[type='submit']")
            except:
                self.page.click("button:has-text('Login')")
    
    def fill_login_form(self, email: str, staff_code: str, password: str):
        """
        Fill complete login form.
        
        Args:
            email: Email address
            staff_code: Staff code
            password: Password
        """
        self.logger.info("Filling login form")
        self.logger.info(f"Form data - Email: {email}, StaffCode: {staff_code}, Password: {'*' * len(password) if password else 'None'}")
        
        # Fill fields with small delays between them
        import time
        self.enter_email(email)
        time.sleep(0.5)  # Small delay between fields
        
        self.enter_staff_code(staff_code)
        time.sleep(0.5)  # Small delay between fields
        
        self.enter_password(password)
        
        # Verify all fields are filled
        self.logger.info("Verifying form fields are filled correctly")
        try:
            email_locator = self._find_element_by_multiple_selectors(self.EMAIL_INPUT)
            staff_code_locator = self._find_element_by_multiple_selectors(self.STAFF_CODE_INPUT)
            password_locator = self._find_element_by_multiple_selectors(self.PASSWORD_INPUT)
            
            entered_email = email_locator.input_value()
            entered_staff_code = staff_code_locator.input_value()
            entered_password_length = len(password_locator.input_value())
            
            self.logger.info(f"Form verification - Email: {entered_email}, StaffCode: {entered_staff_code}, Password length: {entered_password_length}")
            
            if entered_email != email:
                self.logger.error(f"Email verification failed. Expected: {email}, Got: {entered_email}")
            if entered_staff_code != str(staff_code):
                self.logger.error(f"Staff code verification failed. Expected: {staff_code}, Got: {entered_staff_code}")
            if entered_password_length != len(password):
                self.logger.error(f"Password verification failed. Expected length: {len(password)}, Got: {entered_password_length}")
        except Exception as e:
            self.logger.warning(f"Could not verify form fields: {str(e)}")
        
        self.logger.info("Login form filled successfully")
    
    def login(self, email: str, staff_code: str, password: str):
        """
        Perform complete login action.
        
        Args:
            email: Email address
            staff_code: Staff code
            password: Password
        """
        self.logger.info("Performing login")
        self.fill_login_form(email, staff_code, password)
        self.click_login()
    
    def wait_for_otp_prompt(self, timeout: Optional[int] = None) -> bool:
        """
        Wait for OTP input field to appear.
        
        Args:
            timeout: Optional timeout in milliseconds
            
        Returns:
            True if OTP field appears, False otherwise
        """
        timeout = timeout or self.default_timeout
        self.logger.info("Waiting for OTP prompt")
        try:
            self.wait_for_element(self.OTP_INPUT, timeout=timeout)
            self.logger.info("OTP prompt appeared")
            return True
        except Exception as e:
            self.logger.warning(f"OTP prompt did not appear: {str(e)}")
            return False
    
    def enter_otp(self, otp_code: str):
        """
        Enter OTP code (manual intervention required).
        
        Args:
            otp_code: OTP code from Google Authenticator
        """
        self.logger.info("Entering OTP code")
        try:
            self.fill(self.OTP_INPUT, otp_code)
        except Exception as e:
            self.logger.error(f"Failed to fill OTP field: {str(e)}")
            # Try alternative locators
            try:
                self.page.fill("input[name='otp']", otp_code)
            except:
                self.page.fill("input[placeholder*='code' i]", otp_code)
    
    def submit_otp(self):
        """Submit OTP code."""
        self.logger.info("Submitting OTP code")
        try:
            self.click(self.OTP_SUBMIT_BUTTON)
        except Exception as e:
            self.logger.error(f"Failed to click OTP submit button: {str(e)}")
            # Try alternative locators
            try:
                self.page.click("button:has-text('Verify')")
            except:
                self.page.click("button[type='submit']")
    
    def wait_for_otp_and_enter(self, otp_code: str, timeout: Optional[int] = None):
        """
        Wait for OTP prompt and enter OTP code.
        This method pauses for manual OTP entry if needed.
        
        Args:
            otp_code: OTP code from Google Authenticator (can be None for manual entry)
            timeout: Optional timeout in milliseconds
        """
        timeout = timeout or self.default_timeout
        
        if self.wait_for_otp_prompt(timeout):
            if otp_code:
                self.enter_otp(otp_code)
                self.submit_otp()
            else:
                # Manual intervention - wait for user to enter OTP
                self.logger.info("Waiting for manual OTP entry...")
                self.logger.info("Please enter the OTP code from Google Authenticator")
                # Wait for OTP field to be filled
                self.page.wait_for_function(
                    "document.querySelector('input[name=\"otp\"], input[id*=\"otp\"], input[placeholder*=\"otp\" i], input[placeholder*=\"code\" i]')?.value.length >= 6",
                    timeout=120000  # 2 minutes for manual entry
                )
                self.submit_otp()
        else:
            self.logger.warning("OTP prompt did not appear - login may have failed or OTP not required")
    
    def is_error_visible(self, timeout: Optional[int] = None) -> bool:
        """
        Check if error message is visible.
        
        Args:
            timeout: Optional timeout in milliseconds
            
        Returns:
            True if error message is visible, False otherwise
        """
        timeout = timeout or 5000  # Shorter timeout for error check
        return self.is_element_visible(self.ERROR_MESSAGE, timeout=timeout)
    
    def get_error_message(self) -> str:
        """
        Get error message text if visible.
        
        Returns:
            Error message text or empty string
        """
        try:
            if self.is_error_visible():
                return self.get_text(self.ERROR_MESSAGE)
        except Exception:
            pass
        return ""
    
    def is_success_visible(self, timeout: Optional[int] = None) -> bool:
        """
        Check if success message is visible.
        
        Args:
            timeout: Optional timeout in milliseconds
            
        Returns:
            True if success message is visible, False otherwise
        """
        timeout = timeout or 5000
        return self.is_element_visible(self.SUCCESS_MESSAGE, timeout=timeout)
    
    def wait_for_redirect_to_staff(self, timeout: Optional[int] = None) -> bool:
        """
        Wait for redirect to staff page after successful login.
        
        Args:
            timeout: Optional timeout in milliseconds
            
        Returns:
            True if redirected to staff page, False otherwise
        """
        timeout = timeout or self.default_timeout
        self.logger.info("Waiting for redirect to staff page")
        
        try:
            # Wait for URL to contain 'staff' or navigate away from login
            self.page.wait_for_url(
                "**/staff**",
                timeout=timeout
            )
            current_url = self.get_current_url()
            self.logger.info(f"Redirected to: {current_url}")
            return True
        except Exception as e:
            # Also check if we're no longer on login page
            current_url = self.get_current_url()
            if "/login" not in current_url.lower():
                self.logger.info(f"Redirected away from login page to: {current_url}")
                return True
            self.logger.warning(f"Did not redirect to staff page: {str(e)}")
            return False
    
    def is_on_staff_page(self) -> bool:
        """
        Check if currently on staff page.
        
        Returns:
            True if on staff page, False otherwise
        """
        current_url = self.get_current_url().lower()
        return "staff" in current_url or "/staff" in current_url
    
    def wait_for_loading_to_complete(self, timeout: Optional[int] = None):
        """
        Wait for loading spinner to disappear.
        
        Args:
            timeout: Optional timeout in milliseconds
        """
        timeout = timeout or self.default_timeout
        try:
            # Wait for loading spinner to disappear
            self.page.wait_for_selector(
                self.LOADING_SPINNER,
                state="hidden",
                timeout=timeout
            )
        except Exception:
            # If no spinner found, assume loading is complete
            pass

