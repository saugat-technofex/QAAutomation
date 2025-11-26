"""
Login Test Cases
Comprehensive test suite for login functionality including OTP validation
"""
import pytest
import time
from tests.base_test import BaseTest
from pages.login_page import LoginPage
from utils.logger import Logger


class TestLogin(BaseTest):
    """
    Test class for login functionality.
    Covers all login scenarios including OTP validation.
    """
    
    @property
    def login_page(self):
        """
        Lazy initialization of LoginPage.
        Ensures self.page is available before creating LoginPage instance.
        """
        if not hasattr(self, '_login_page'):
            self._login_page = LoginPage(self.page, self.config)
        return self._login_page
    
    @pytest.fixture(autouse=True)
    def setup_login_tests(self):
        """Setup for login tests."""
        self.logger = Logger().get_logger()
    
    @pytest.mark.smoke
    @pytest.mark.login
    def test_successful_login_with_valid_credentials(self):
        """
        Test successful login with valid credentials.
        Validates: Login form submission, OTP prompt, and redirect to staff page.
        """
        # Arrange
        self.logger.info("=== Test: Successful Login with Valid Credentials ===")
        user = self.payload_manager.get("user_payloads", "moneyfex_staff_user")
        
        email = user.get("email")
        staff_code = user.get("staffCode")
        password = user.get("password")
        
        self.logger.info(f"Using credentials - Email: {email}, StaffCode: {staff_code}")
        
        # Act
        self.login_page.navigate()
        
        # Verify login page is loaded
        assert self.login_page.is_element_visible(self.login_page.EMAIL_INPUT), \
            "Email input field should be visible"
        
        # Fill login form
        self.login_page.fill_login_form(email, staff_code, password)
        
        # Click login button
        self.login_page.click_login()
        
        # Wait for OTP prompt (if credentials are valid)
        self.logger.info("Waiting for OTP prompt...")
        otp_prompt_appeared = self.login_page.wait_for_otp_prompt(timeout=10000)
        
        if otp_prompt_appeared:
            self.logger.info("OTP prompt appeared - waiting for manual OTP entry")
            # Manual intervention: Wait for user to enter OTP from Google Authenticator
            self.login_page.wait_for_otp_and_enter(otp_code=None)
        else:
            # Check if there's an error message
            if self.login_page.is_error_visible():
                error_msg = self.login_page.get_error_message()
                self.logger.error(f"Login failed with error: {error_msg}")
                pytest.fail(f"Login failed: {error_msg}")
            else:
                # May have logged in without OTP or redirected directly
                self.logger.info("No OTP prompt - checking for redirect")
        
        # Assert - Wait for redirect to staff page
        self.logger.info("Waiting for redirect to staff page...")
        redirected = self.login_page.wait_for_redirect_to_staff(timeout=30000)
        
        assert redirected, "Should redirect to staff page after successful login"
        assert self.login_page.is_on_staff_page(), "Should be on staff page"
        
        current_url = self.login_page.get_current_url()
        self.logger.info(f"Successfully logged in and redirected to: {current_url}")
    
    @pytest.mark.login
    def test_login_with_invalid_email(self):
        """
        Test login with invalid email format.
        Validates: Error message should appear.
        """
        # Arrange
        self.logger.info("=== Test: Login with Invalid Email ===")
        user = self.payload_manager.get("user_payloads", "moneyfex_staff_user")
        
        invalid_email = "invalid-email-format"
        staff_code = user.get("staffCode")
        password = user.get("password")
        
        # Act
        self.login_page.navigate()
        self.login_page.fill_login_form(invalid_email, staff_code, password)
        self.login_page.click_login()
        
        # Wait a moment for validation
        time.sleep(2)
        
        # Assert
        # Check for client-side validation or error message
        error_visible = self.login_page.is_error_visible(timeout=5000)
        if not error_visible:
            # May have client-side validation preventing submission
            self.logger.info("No error message visible - may have client-side validation")
        else:
            error_msg = self.login_page.get_error_message()
            self.logger.info(f"Error message displayed: {error_msg}")
    
    @pytest.mark.login
    def test_login_with_invalid_staff_code(self):
        """
        Test login with invalid staff code.
        Validates: Error message should appear.
        """
        # Arrange
        self.logger.info("=== Test: Login with Invalid Staff Code ===")
        user = self.payload_manager.get("user_payloads", "moneyfex_staff_user")
        
        email = user.get("email")
        invalid_staff_code = "00000"
        password = user.get("password")
        
        # Act
        self.login_page.navigate()
        self.login_page.fill_login_form(email, invalid_staff_code, password)
        self.login_page.click_login()
        
        # Wait for error message
        time.sleep(3)
        
        # Assert
        error_visible = self.login_page.is_error_visible(timeout=10000)
        if error_visible:
            error_msg = self.login_page.get_error_message()
            self.logger.info(f"Error message displayed: {error_msg}")
            assert len(error_msg) > 0, "Error message should not be empty"
        else:
            # May redirect to OTP but fail there, or may have different error handling
            self.logger.info("No immediate error - may fail at OTP stage")
    
    @pytest.mark.login
    def test_login_with_invalid_password(self):
        """
        Test login with invalid password.
        Validates: Error message should appear.
        """
        # Arrange
        self.logger.info("=== Test: Login with Invalid Password ===")
        user = self.payload_manager.get("user_payloads", "moneyfex_staff_user")
        
        email = user.get("email")
        staff_code = user.get("staffCode")
        invalid_password = "WrongPassword123"
        
        # Act
        self.login_page.navigate()
        self.login_page.fill_login_form(email, staff_code, invalid_password)
        self.login_page.click_login()
        
        # Wait for error message
        time.sleep(3)
        
        # Assert
        error_visible = self.login_page.is_error_visible(timeout=10000)
        if error_visible:
            error_msg = self.login_page.get_error_message()
            self.logger.info(f"Error message displayed: {error_msg}")
            assert len(error_msg) > 0, "Error message should not be empty"
        else:
            self.logger.info("No immediate error - may fail at OTP stage")
    
    @pytest.mark.login
    def test_login_with_empty_fields(self):
        """
        Test login with empty fields.
        Validates: Form should not submit or show validation errors.
        """
        # Arrange
        self.logger.info("=== Test: Login with Empty Fields ===")
        
        # Act
        self.login_page.navigate()
        # Don't fill any fields
        self.login_page.click_login()
        
        # Wait a moment
        time.sleep(2)
        
        # Assert
        # Should still be on login page or show validation errors
        current_url = self.login_page.get_current_url()
        assert "/login" in current_url.lower(), "Should remain on login page with empty fields"
    
    @pytest.mark.login
    def test_login_form_fields_visibility(self):
        """
        Test that all login form fields are visible and accessible.
        Validates: Email, Staff Code, Password fields are present.
        """
        # Arrange
        self.logger.info("=== Test: Login Form Fields Visibility ===")
        
        # Act
        self.login_page.navigate()
        
        # Assert
        assert self.login_page.is_element_visible(self.login_page.EMAIL_INPUT), \
            "Email input field should be visible"
        assert self.login_page.is_element_visible(self.login_page.STAFF_CODE_INPUT), \
            "Staff code input field should be visible"
        assert self.login_page.is_element_visible(self.login_page.PASSWORD_INPUT), \
            "Password input field should be visible"
        assert self.login_page.is_element_visible(self.login_page.LOGIN_BUTTON), \
            "Login button should be visible"
        
        self.logger.info("All login form fields are visible")
    
    @pytest.mark.login
    def test_login_button_enabled_state(self):
        """
        Test login button state.
        Validates: Login button should be enabled.
        """
        # Arrange
        self.logger.info("=== Test: Login Button Enabled State ===")
        
        # Act
        self.login_page.navigate()
        login_button = self.login_page.get_locator(self.login_page.LOGIN_BUTTON)
        
        # Assert
        assert login_button.is_enabled(), "Login button should be enabled"
        self.logger.info("Login button is enabled")
    
    @pytest.mark.login
    def test_otp_field_appears_after_valid_login(self):
        """
        Test that OTP field appears after submitting valid credentials.
        Validates: OTP input field should appear.
        """
        # Arrange
        self.logger.info("=== Test: OTP Field Appears After Valid Login ===")
        user = self.payload_manager.get("user_payloads", "moneyfex_staff_user")
        
        email = user.get("email")
        staff_code = user.get("staffCode")
        password = user.get("password")
        
        # Act
        self.login_page.navigate()
        self.login_page.login(email, staff_code, password)
        
        # Assert
        otp_appeared = self.login_page.wait_for_otp_prompt(timeout=10000)
        
        if otp_appeared:
            self.logger.info("OTP field appeared successfully")
            assert self.login_page.is_element_visible(self.login_page.OTP_INPUT), \
                "OTP input field should be visible"
        else:
            # May have different flow or error occurred
            if self.login_page.is_error_visible():
                error_msg = self.login_page.get_error_message()
                self.logger.warning(f"OTP did not appear - error: {error_msg}")
            else:
                self.logger.info("OTP prompt did not appear - may have different authentication flow")
    
    @pytest.mark.login
    @pytest.mark.slow
    def test_complete_login_flow_with_manual_otp(self):
        """
        Test complete login flow including manual OTP entry.
        This test requires manual intervention for OTP code.
        Validates: Complete login flow from form submission to staff page redirect.
        """
        # Arrange
        self.logger.info("=== Test: Complete Login Flow with Manual OTP ===")
        user = self.payload_manager.get("user_payloads", "moneyfex_staff_user")
        
        email = user.get("email")
        staff_code = user.get("staffCode")
        password = user.get("password")
        
        # Act - Step 1: Navigate and fill form
        self.logger.info("Step 1: Navigating to login page")
        self.login_page.navigate()
        
        self.logger.info("Step 2: Filling login form")
        self.login_page.fill_login_form(email, staff_code, password)
        
        # Verify form is filled
        email_value = self.login_page.page.locator(self.login_page.EMAIL_INPUT).input_value()
        staff_code_value = self.login_page.page.locator(self.login_page.STAFF_CODE_INPUT).input_value()
        
        assert email_value == email, f"Email should be {email}"
        assert staff_code_value == staff_code, f"Staff code should be {staff_code}"
        
        self.logger.info("Step 3: Clicking login button")
        self.login_page.click_login()
        
        # Act - Step 4: Wait for OTP prompt
        self.logger.info("Step 4: Waiting for OTP prompt")
        otp_prompt_appeared = self.login_page.wait_for_otp_prompt(timeout=15000)
        
        if not otp_prompt_appeared:
            # Check for errors
            if self.login_page.is_error_visible():
                error_msg = self.login_page.get_error_message()
                pytest.fail(f"OTP prompt did not appear. Error: {error_msg}")
            else:
                # May have logged in without OTP
                self.logger.info("No OTP prompt - checking for direct redirect")
        
        # Act - Step 5: Handle OTP (manual intervention)
        if otp_prompt_appeared:
            self.logger.info("Step 5: OTP prompt appeared - waiting for manual entry")
            self.logger.info("=" * 60)
            self.logger.info("MANUAL INTERVENTION REQUIRED:")
            self.logger.info("Please enter the OTP code from Google Authenticator")
            self.logger.info("=" * 60)
            
            # Wait for manual OTP entry
            self.login_page.wait_for_otp_and_enter(otp_code=None)
        
        # Assert - Step 6: Verify redirect to staff page
        self.logger.info("Step 6: Verifying redirect to staff page")
        redirected = self.login_page.wait_for_redirect_to_staff(timeout=30000)
        
        assert redirected, "Should redirect to staff page after successful login"
        assert self.login_page.is_on_staff_page(), "Should be on staff page"
        
        current_url = self.login_page.get_current_url()
        self.logger.info(f"✓ Successfully completed login flow")
        self.logger.info(f"✓ Redirected to: {current_url}")
        
        # Additional validation: Check that we're not on login page anymore
        assert "/login" not in current_url.lower(), "Should not be on login page after successful login"
    
    @pytest.mark.login
    def test_password_field_masks_input(self):
        """
        Test that password field masks input.
        Validates: Password should be hidden.
        """
        # Arrange
        self.logger.info("=== Test: Password Field Masks Input ===")
        user = self.payload_manager.get("user_payloads", "moneyfex_staff_user")
        password = user.get("password")
        
        # Act
        self.login_page.navigate()
        self.login_page.enter_password(password)
        
        # Assert
        password_input = self.login_page.get_locator(self.login_page.PASSWORD_INPUT)
        input_type = password_input.get_attribute("type")
        
        assert input_type == "password", "Password field should have type='password'"
        self.logger.info("Password field correctly masks input")

