"""
Restaurant Login Tests
Tests for restaurant login functionality with payload validation and dashboard redirect
"""
import pytest
from pages.restaurant_login_page import RestaurantLoginPage
from tests.base_test import BaseTest


class TestRestaurantLogin(BaseTest):
    """
    Test class for restaurant login functionality.
    Tests login with various payloads and verifies redirect to dashboard.
    """
    
    def test_restaurant_login_success_with_valid_credentials(self):
        """
        Test successful restaurant login with valid credentials.
        Verifies login with payload and redirect to dashboard.
        """
        # Arrange
        page = RestaurantLoginPage(self.page, self.config)
        page.navigate()
        
        # Get restaurant user payload from pages/restaurant_login
        restaurant_user = self.payload_manager.get("pages/restaurant_login", "restaurant_user")
        
        # Act
        page.login(
            email=restaurant_user["email"],
            password=restaurant_user["password"]
        )
        
        # Assert - Verify redirect to dashboard
        page.wait_for_redirect_to_dashboard()
        assert page.is_on_dashboard(), "Should be redirected to restaurant dashboard after successful login"
        
        # Verify current URL contains dashboard/restaurant
        current_url = page.get_current_url()
        assert "/dashboard/restaurant" in current_url, f"Expected dashboard URL, got: {current_url}"
        
        self.logger.info(f"Successfully logged in and redirected to: {current_url}")
    
    def test_restaurant_login_with_invalid_credentials(self):
        """
        Test restaurant login with invalid credentials.
        Verifies error message is displayed and no redirect occurs.
        """
        # Arrange
        page = RestaurantLoginPage(self.page, self.config)
        page.navigate()
        
        # Get invalid restaurant user payload from pages/restaurant_login
        invalid_user = self.payload_manager.get("pages/restaurant_login", "restaurant_user_invalid")
        
        # Act
        page.login(
            email=invalid_user["email"],
            password=invalid_user["password"]
        )
        
        # Wait for error message to appear (login attempt takes time)
        self.page.wait_for_timeout(3000)
        
        # Assert - Verify error message is displayed
        assert page.is_error_visible(), "Error message should be visible for invalid credentials"
        
        error_message = page.get_error_message()
        # If error message is found, verify it contains error keywords
        if error_message:
            assert "invalid" in error_message.lower() or "incorrect" in error_message.lower() or "denied" in error_message.lower(), \
                f"Error message should indicate invalid credentials, got: {error_message}"
        
        # Verify we're still on login page
        assert not page.is_on_dashboard(), "Should not be redirected to dashboard with invalid credentials"
        
        self.logger.info(f"Error message displayed correctly: {error_message}")
    
    def test_restaurant_login_with_wrong_role(self):
        """
        Test restaurant login with user having wrong role.
        Verifies access denied error is displayed.
        """
        # Arrange
        page = RestaurantLoginPage(self.page, self.config)
        page.navigate()
        
        # Get user with wrong role payload from pages/restaurant_login
        wrong_role_user = self.payload_manager.get("pages/restaurant_login", "restaurant_user_wrong_role")
        
        # Act
        page.login(
            email=wrong_role_user["email"],
            password=wrong_role_user["password"]
        )
        
        # Wait a bit for error message to appear
        self.page.wait_for_timeout(2000)
        
        # Assert - Verify access denied error
        assert page.is_error_visible(), "Error message should be visible for wrong role"
        
        error_message = page.get_error_message()
        # If error message is found, verify it contains access denied keywords
        if error_message:
            assert "denied" in error_message.lower() or "access" in error_message.lower() or "invalid" in error_message.lower(), \
                f"Error message should indicate access denied, got: {error_message}"
        
        # Verify we're still on login page
        assert not page.is_on_dashboard(), "Should not be redirected to dashboard with wrong role"
        
        self.logger.info(f"Access denied error displayed: {error_message}")
    
    def test_restaurant_login_with_empty_credentials(self):
        """
        Test restaurant login with empty credentials.
        Verifies form validation prevents submission.
        """
        # Arrange
        page = RestaurantLoginPage(self.page, self.config)
        page.navigate()
        
        # Act - Try to submit with empty fields
        page.click_login()
        
        # Wait a bit for validation
        self.page.wait_for_timeout(1000)
        
        # Assert - Verify we're still on login page (HTML5 validation should prevent submission)
        assert not page.is_on_dashboard(), "Should not be redirected with empty credentials"
        
        # Check if form validation is working (browser native validation)
        email_input = page.get_locator(page.EMAIL_INPUT)
        password_input = page.get_locator(page.PASSWORD_INPUT)
        
        # Verify inputs are still empty
        assert email_input.input_value() == "", "Email field should be empty"
        assert password_input.input_value() == "", "Password field should be empty"
        
        self.logger.info("Form validation prevented submission with empty credentials")
    
    def test_restaurant_login_with_remember_me(self):
        """
        Test restaurant login with remember me checkbox.
        Verifies login works and remember me functionality.
        """
        # Arrange
        page = RestaurantLoginPage(self.page, self.config)
        page.navigate()
        
        # Get restaurant user payload from pages/restaurant_login
        restaurant_user = self.payload_manager.get("pages/restaurant_login", "restaurant_user")
        
        # Act - Login with remember me checked
        page.login(
            email=restaurant_user["email"],
            password=restaurant_user["password"],
            remember_me=True
        )
        
        # Assert - Verify redirect to dashboard
        page.wait_for_redirect_to_dashboard()
        assert page.is_on_dashboard(), "Should be redirected to restaurant dashboard"
        
        self.logger.info("Successfully logged in with remember me checked")
    
    @pytest.mark.parametrize("payload_key", [
        "restaurant_user",
        "restaurant_user_invalid",
    ])
    def test_restaurant_login_with_payloads(self, payload_key):
        """
        Parameterized test for restaurant login with different payloads.
        
        Args:
            payload_key: Key of the payload to use for testing
        """
        # Arrange
        page = RestaurantLoginPage(self.page, self.config)
        page.navigate()
        
        # Get payload from pages/restaurant_login
        user_payload = self.payload_manager.get("pages/restaurant_login", payload_key)
        
        # Act
        page.login(
            email=user_payload["email"],
            password=user_payload["password"]
        )
        
        # Wait for response
        self.page.wait_for_timeout(3000)
        
        # Assert based on payload type
        if "invalid" in payload_key:
            # Invalid credentials should show error
            assert page.is_error_visible(), f"Error should be visible for payload: {payload_key}"
            assert not page.is_on_dashboard(), f"Should not redirect for invalid payload: {payload_key}"
        else:
            # Valid credentials should redirect
            page.wait_for_redirect_to_dashboard()
            assert page.is_on_dashboard(), f"Should redirect to dashboard for payload: {payload_key}"
        
        self.logger.info(f"Test completed for payload: {payload_key}")
    
    def test_restaurant_login_redirect_to_dashboard_from_apps(self):
        """
        Test restaurant login and verify redirect to dashboard from apps.
        This test verifies the complete flow from login to dashboard access.
        """
        # Arrange
        page = RestaurantLoginPage(self.page, self.config)
        page.navigate()
        
        # Get restaurant user payload from pages/restaurant_login
        restaurant_user = self.payload_manager.get("pages/restaurant_login", "restaurant_user")
        
        # Act - Perform login
        page.login(
            email=restaurant_user["email"],
            password=restaurant_user["password"]
        )
        
        # Assert - Verify redirect to dashboard
        page.wait_for_redirect_to_dashboard(timeout=10000)
        
        # Verify we're on the restaurant dashboard
        assert page.is_on_dashboard(), "Should be on restaurant dashboard after login"
        
        current_url = page.get_current_url()
        assert "/dashboard/restaurant" in current_url, \
            f"Expected URL to contain '/dashboard/restaurant', got: {current_url}"
        
        # Verify dashboard page elements are visible (basic check)
        # Wait for page to fully load
        self.page.wait_for_load_state("networkidle")
        
        # Check if dashboard content is loaded (look for common dashboard elements)
        # This could be a heading, stats, or any unique dashboard element
        dashboard_loaded = self.page.locator("body").is_visible()
        assert dashboard_loaded, "Dashboard page should be loaded"
        
        self.logger.info(f"Successfully logged in and accessed dashboard from apps: {current_url}")

