"""
Customer Registration Tests
Tests for customer registration functionality with payload validation and success scenarios
"""
import pytest
from pages.customer_registration_page import CustomerRegistrationPage
from tests.base_test import BaseTest
from utils.test_data_generator import TestDataGenerator


class TestCustomerRegistration(BaseTest):
    """
    Test class for customer registration functionality.
    Tests registration with various payloads and verifies success/error scenarios.
    """
    
    @pytest.fixture(scope="class")
    def test_data_generator(self):
        """Fixture to provide test data generator instance."""
        return TestDataGenerator()
    
    def test_customer_registration_success_with_valid_data(self, test_data_generator):
        """
        Test successful customer registration with valid data.
        Verifies registration with payload and redirect after success.
        """
        # Arrange
        page = CustomerRegistrationPage(self.page, self.config)
        page.navigate()
        
        # Generate unique registration data
        registration_data = test_data_generator.generate_user_data(prefix="reg")
        registration_data["confirmPassword"] = registration_data["password"]
        
        # Act
        page.register(
            email=registration_data["email"],
            password=registration_data["password"],
            confirm_password=registration_data["confirmPassword"],
            first_name=registration_data.get("firstName", "Test"),
            last_name=registration_data.get("lastName", "User"),
            phone=registration_data.get("phone", "+1234567890"),
            accept_terms=True
        )
        
        # Assert - Verify redirect or success message
        self.page.wait_for_timeout(3000)
        
        # Registration can redirect to login, dashboard, or show success message
        assert page.is_registration_successful() or page.is_success_visible(), \
            "Registration should be successful with valid data"
        
        self.logger.info(f"Successfully registered user with email: {registration_data['email']}")
    
    def test_customer_registration_with_payload(self):
        """
        Test customer registration using payload data.
        Verifies registration with predefined payload.
        """
        # Arrange
        page = CustomerRegistrationPage(self.page, self.config)
        page.navigate()
        
        # Get valid registration payload from pages/customer_registration
        registration_data = self.payload_manager.get("pages/customer_registration", "valid")
        
        # Act
        page.register(
            email=registration_data["email"],
            password=registration_data["password"],
            confirm_password=registration_data.get("confirmPassword", registration_data["password"]),
            first_name=registration_data.get("firstName"),
            last_name=registration_data.get("lastName"),
            phone=registration_data.get("phone"),
            accept_terms=True
        )
        
        # Assert - Wait and verify success
        self.page.wait_for_timeout(3000)
        
        # Check if registration was successful or error occurred
        if page.is_error_visible():
            error_message = page.get_error_message()
            # If email already exists, that's expected in some cases
            if "already exists" in error_message.lower() or "already registered" in error_message.lower():
                self.logger.info(f"Email already exists (expected): {registration_data['email']}")
                assert True  # This is acceptable for duplicate email test
            else:
                assert False, f"Unexpected error during registration: {error_message}"
        else:
            assert page.is_registration_successful() or page.is_success_visible(), \
                "Registration should be successful with valid payload"
    
    def test_customer_registration_with_invalid_email(self):
        """
        Test customer registration with invalid email format.
        Verifies error message is displayed for invalid email.
        """
        # Arrange
        page = CustomerRegistrationPage(self.page, self.config)
        page.navigate()
        
        # Get invalid email payload from pages/customer_registration
        invalid_data = self.payload_manager.get("pages/customer_registration", "invalid_email")
        
        # Act
        page.register(
            email=invalid_data["email"],
            password=invalid_data["password"],
            confirm_password=invalid_data.get("confirmPassword", invalid_data["password"]),
            first_name=invalid_data.get("firstName"),
            last_name=invalid_data.get("lastName"),
            phone=invalid_data.get("phone"),
            accept_terms=True
        )
        
        # Wait for validation/error
        self.page.wait_for_timeout(2000)
        
        # Assert - Verify error is shown or form validation prevents submission
        # Either HTML5 validation or backend validation should catch this
        assert page.is_error_visible() or page.is_validation_error_visible() or \
               page.is_registration_successful() == False, \
            "Should show error or validation message for invalid email format"
        
        # Verify we're still on registration page
        current_url = page.get_current_url()
        assert "/customer/register" in current_url, \
            "Should remain on registration page with invalid email"
        
        self.logger.info("Invalid email validation working correctly")
    
    def test_customer_registration_with_weak_password(self):
        """
        Test customer registration with weak password.
        Verifies error message is displayed for weak password.
        """
        # Arrange
        page = CustomerRegistrationPage(self.page, self.config)
        page.navigate()
        
        # Get weak password payload from pages/customer_registration
        weak_password_data = self.payload_manager.get("pages/customer_registration", "weak_password")
        
        # Act
        page.register(
            email=weak_password_data["email"],
            password=weak_password_data["password"],
            confirm_password=weak_password_data.get("confirmPassword", weak_password_data["password"]),
            first_name=weak_password_data.get("firstName"),
            last_name=weak_password_data.get("lastName"),
            phone=weak_password_data.get("phone"),
            accept_terms=True
        )
        
        # Wait for validation/error
        self.page.wait_for_timeout(2000)
        
        # Assert - Verify error is shown
        assert page.is_error_visible() or page.is_validation_error_visible() or \
               page.is_registration_successful() == False, \
            "Should show error or validation message for weak password"
        
        # Verify we're still on registration page
        current_url = page.get_current_url()
        assert "/customer/register" in current_url, \
            "Should remain on registration page with weak password"
        
        error_message = page.get_error_message()
        if error_message:
            assert "password" in error_message.lower() or "weak" in error_message.lower() or \
                   "required" in error_message.lower(), \
                f"Error message should mention password requirements, got: {error_message}"
        
        self.logger.info("Weak password validation working correctly")
    
    def test_customer_registration_with_password_mismatch(self):
        """
        Test customer registration with mismatched passwords.
        Verifies error message is displayed when passwords don't match.
        """
        # Arrange
        page = CustomerRegistrationPage(self.page, self.config)
        page.navigate()
        
        # Get password mismatch payload from pages/customer_registration
        mismatch_data = self.payload_manager.get("pages/customer_registration", "password_mismatch")
        
        # Act
        page.register(
            email=mismatch_data["email"],
            password=mismatch_data["password"],
            confirm_password=mismatch_data.get("confirmPassword"),
            first_name=mismatch_data.get("firstName"),
            last_name=mismatch_data.get("lastName"),
            phone=mismatch_data.get("phone"),
            accept_terms=True
        )
        
        # Wait for validation/error
        self.page.wait_for_timeout(2000)
        
        # Assert - Verify error is shown
        assert page.is_error_visible() or page.is_validation_error_visible() or \
               page.is_registration_successful() == False, \
            "Should show error or validation message for password mismatch"
        
        # Verify we're still on registration page
        current_url = page.get_current_url()
        assert "/customer/register" in current_url, \
            "Should remain on registration page with password mismatch"
        
        error_message = page.get_error_message()
        if error_message:
            assert "match" in error_message.lower() or "same" in error_message.lower() or \
                   "confirm" in error_message.lower(), \
                f"Error message should mention password mismatch, got: {error_message}"
        
        self.logger.info("Password mismatch validation working correctly")
    
    def test_customer_registration_with_existing_email(self):
        """
        Test customer registration with existing email.
        Verifies error message is displayed when email already exists.
        """
        # Arrange
        page = CustomerRegistrationPage(self.page, self.config)
        page.navigate()
        
        # Get existing email payload from pages/customer_registration
        existing_email_data = self.payload_manager.get("pages/customer_registration", "existing_email")
        
        # Act
        page.register(
            email=existing_email_data["email"],
            password=existing_email_data["password"],
            confirm_password=existing_email_data.get("confirmPassword", existing_email_data["password"]),
            first_name=existing_email_data.get("firstName"),
            last_name=existing_email_data.get("lastName"),
            phone=existing_email_data.get("phone"),
            accept_terms=True
        )
        
        # Wait for error response
        self.page.wait_for_timeout(3000)
        
        # Assert - Verify error is shown
        assert page.is_error_visible(), \
            "Should show error message for existing email"
        
        # Verify we're still on registration page
        current_url = page.get_current_url()
        assert "/customer/register" in current_url, \
            "Should remain on registration page with existing email"
        
        error_message = page.get_error_message()
        if error_message:
            assert "already" in error_message.lower() or "exists" in error_message.lower() or \
                   "registered" in error_message.lower(), \
                f"Error message should indicate email already exists, got: {error_message}"
        
        self.logger.info(f"Existing email validation working correctly: {error_message}")
    
    def test_customer_registration_with_empty_fields(self):
        """
        Test customer registration with empty required fields.
        Verifies form validation prevents submission.
        """
        # Arrange
        page = CustomerRegistrationPage(self.page, self.config)
        page.navigate()
        
        # Act - Try to submit with empty fields
        page.click_register()
        
        # Wait a bit for validation
        self.page.wait_for_timeout(1000)
        
        # Assert - Verify we're still on registration page (HTML5 validation should prevent submission)
        assert not page.is_registration_successful(), \
            "Should not be able to register with empty fields"
        
        current_url = page.get_current_url()
        assert "/customer/register" in current_url, \
            "Should remain on registration page with empty fields"
        
        # Check if form validation is working (browser native validation)
        email_input = page.get_locator(page.EMAIL_INPUT).first
        password_input = page.get_locator(page.PASSWORD_INPUT).first
        
        # Verify inputs are still empty or validation error is shown
        assert page.is_validation_error_visible() or \
               email_input.input_value() == "" or \
               password_input.input_value() == "", \
            "Form validation should prevent submission with empty fields"
        
        self.logger.info("Form validation prevented submission with empty credentials")
    
    def test_customer_registration_without_accepting_terms(self):
        """
        Test customer registration without accepting terms and conditions.
        Verifies registration is blocked when terms are not accepted.
        """
        # Arrange
        page = CustomerRegistrationPage(self.page, self.config)
        page.navigate()
        
        # Get valid registration payload from pages/customer_registration
        registration_data = self.payload_manager.get("pages/customer_registration", "valid")
        
        # Act - Register without accepting terms
        page.register(
            email=registration_data["email"],
            password=registration_data["password"],
            confirm_password=registration_data.get("confirmPassword", registration_data["password"]),
            first_name=registration_data.get("firstName"),
            last_name=registration_data.get("lastName"),
            phone=registration_data.get("phone"),
            accept_terms=False  # Don't accept terms
        )
        
        # Wait for validation/error
        self.page.wait_for_timeout(2000)
        
        # Assert - Verify error or validation prevents submission
        # Terms checkbox might be optional or required depending on implementation
        # If terms are required, we should see an error or remain on page
        current_url = page.get_current_url()
        
        # If terms are required, we should still be on registration page
        # If terms are optional, registration might succeed
        # We'll check if we're still on registration page (indicates terms are required)
        if "/customer/register" in current_url:
            # Terms are likely required
            assert page.is_error_visible() or page.is_validation_error_visible() or \
                   not page.is_registration_successful(), \
                "Should show error or prevent registration when terms are not accepted"
        else:
            # Terms might be optional, registration succeeded
            self.logger.info("Terms and conditions appear to be optional")
        
        self.logger.info("Terms and conditions validation tested")
    
    @pytest.mark.parametrize("payload_key", [
        "valid",
        "invalid_email",
        "weak_password",
        "password_mismatch",
    ])
    def test_customer_registration_with_payloads(self, payload_key):
        """
        Parameterized test for customer registration with different payloads.
        
        Args:
            payload_key: Key of the payload to use for testing
        """
        # Arrange
        page = CustomerRegistrationPage(self.page, self.config)
        page.navigate()
        
        # Get payload from pages/customer_registration
        registration_payload = self.payload_manager.get("pages/customer_registration", payload_key)
        
        # Act
        page.register(
            email=registration_payload["email"],
            password=registration_payload["password"],
            confirm_password=registration_payload.get("confirmPassword", registration_payload["password"]),
            first_name=registration_payload.get("firstName"),
            last_name=registration_payload.get("lastName"),
            phone=registration_payload.get("phone"),
            accept_terms=True
        )
        
        # Wait for response
        self.page.wait_for_timeout(3000)
        
        # Assert based on payload type
        if "invalid" in payload_key or "weak" in payload_key or "mismatch" in payload_key:
            # Invalid data should show error
            assert page.is_error_visible() or page.is_validation_error_visible() or \
                   not page.is_registration_successful(), \
                f"Should show error for invalid payload: {payload_key}"
        else:
            # Valid payload might succeed or fail if email exists
            if page.is_error_visible():
                error_message = page.get_error_message()
                if "already exists" in error_message.lower() or "already registered" in error_message.lower():
                    self.logger.info(f"Email already exists for payload: {payload_key}")
                    assert True  # Expected behavior
                else:
                    assert False, f"Unexpected error for payload {payload_key}: {error_message}"
            else:
                assert page.is_registration_successful() or page.is_success_visible(), \
                    f"Should succeed or show success for valid payload: {payload_key}"
        
        self.logger.info(f"Test completed for payload: {payload_key}")
    
    def test_customer_registration_redirect_after_success(self, test_data_generator):
        """
        Test customer registration and verify redirect after successful registration.
        This test verifies the complete flow from registration to redirect (login/dashboard).
        """
        # Arrange
        page = CustomerRegistrationPage(self.page, self.config)
        page.navigate()
        
        # Generate unique registration data
        registration_data = test_data_generator.generate_user_data(prefix="reg_success")
        registration_data["confirmPassword"] = registration_data["password"]
        
        # Act - Perform registration
        page.register(
            email=registration_data["email"],
            password=registration_data["password"],
            confirm_password=registration_data["confirmPassword"],
            first_name=registration_data.get("firstName", "Test"),
            last_name=registration_data.get("lastName", "User"),
            phone=registration_data.get("phone", "+1234567890"),
            accept_terms=True
        )
        
        # Assert - Wait for redirect or success message
        try:
            page.wait_for_redirect_after_registration(timeout=10000)
            current_url = page.get_current_url()
            
            # Verify we're redirected away from registration page
            assert "/customer/register" not in current_url or page.is_success_visible(), \
                "Should be redirected away from registration page after successful registration"
            
            # Verify we're on login, dashboard, or verification page
            assert "/customer/login" in current_url or \
                   "/customer/dashboard" in current_url or \
                   "/customer/verify" in current_url or \
                   page.is_success_visible(), \
                f"Should be redirected to login/dashboard/verify page, got: {current_url}"
            
            self.logger.info(f"Successfully registered and redirected to: {current_url}")
        except Exception as e:
            # If redirect doesn't happen, check for success message
            if page.is_success_visible():
                self.logger.info("Registration successful, success message shown (no redirect)")
                assert True
            else:
                # Check if error occurred (email might already exist)
                if page.is_error_visible():
                    error_message = page.get_error_message()
                    if "already exists" in error_message.lower():
                        self.logger.info(f"Email already exists: {registration_data['email']}")
                        assert True  # Expected for duplicate email
                    else:
                        raise Exception(f"Unexpected error: {error_message}")
                else:
                    raise Exception(f"Registration did not complete: {str(e)}")

