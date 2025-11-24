# Playwright Automation Framework - Complete Guidelines

Comprehensive guide for using the enterprise-grade Playwright automation framework.

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [Project Structure](#project-structure)
3. [Configuration Management](#configuration-management)
4. [Payload Management](#payload-management)
5. [Page Object Model](#page-object-model)
6. [Writing Tests](#writing-tests)
7. [Utilities & Features](#utilities--features)
8. [Architecture & Design Patterns](#architecture--design-patterns)
9. [Best Practices](#best-practices)
10. [Troubleshooting](#troubleshooting)

---

## Quick Start

### Installation

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Install Playwright browsers
playwright install

# 3. Set environment (optional, defaults to 'dev')
export ENV=qa  # Windows: $env:ENV="qa"

# 4. Run tests
pytest tests/ -v
```

### First Test in 5 Minutes

1. **Configure Environment**
   ```json
   // config/environments/dev.json
   {
     "app": {
       "base_url": "https://your-app-url.com"
     }
   }
   ```

2. **Create Payload**
   ```json
   // payloads/environments/dev/user_payloads.json
   {
     "valid_user": {
       "username": "testuser",
       "password": "Test@123"
     }
   }
   ```

3. **Create Page Object**
   ```python
   # pages/login_page.py
   from pages.base_page import BasePage
   
   class LoginPage(BasePage):
       USERNAME_INPUT = "#username"
       PASSWORD_INPUT = "#password"
       LOGIN_BUTTON = "button[type='submit']"
       
       def login(self, username: str, password: str):
           self.fill(self.USERNAME_INPUT, username)
           self.fill(self.PASSWORD_INPUT, password)
           self.click(self.LOGIN_BUTTON)
   ```

4. **Write Test**
   ```python
   # tests/test_login.py
   from tests.base_test import BaseTest
   from pages.login_page import LoginPage
   
   class TestLogin(BaseTest):
       def test_login(self):
           page = LoginPage(self.page, self.config)
           page.navigate_to("/login")
           
           # Get test data - super simple!
           user = self.get_payload(key="valid_user")
           
           page.login(user["username"], user["password"])
           assert page.is_success_visible()
   ```

5. **Run Test**
   ```bash
   pytest tests/test_login.py -v
   ```

---

## Project Structure

```
QAAutomation/
├── config/                      # Configuration management
│   ├── base_config.py           # Base configuration class
│   ├── environment_config.py    # Environment-specific config
│   └── environments/            # Environment config files
│       ├── dev.json
│       ├── qa.json
│       ├── uat.json
│       └── prod.json
│
├── pages/                       # Page Object Models
│   ├── base_page.py            # Base page class
│   └── [your_pages].py         # Your page objects
│
├── tests/                       # Test cases
│   ├── base_test.py            # Base test class
│   ├── fixtures.py             # Additional fixtures
│   └── [your_tests].py         # Your test cases
│
├── payloads/                    # Test data/payloads
│   ├── payload_manager.py      # Payload manager
│   └── environments/           # Environment-specific payloads
│       ├── dev/                # Dev-specific payloads
│       ├── qa/                 # QA-specific payloads
│       ├── uat/                # UAT-specific payloads
│       ├── prod/               # Prod-specific payloads
│       └── common/             # Shared payloads (fallback)
│
├── utils/                       # Utilities
│   ├── logger.py               # Logging utility
│   ├── helpers.py              # Helper functions
│   ├── api_client.py           # API client
│   ├── wait_strategies.py      # Wait strategies & retry
│   ├── locator_strategies.py   # Locator strategies
│   ├── assertions.py           # Custom assertions
│   ├── validators.py           # Data validators
│   ├── db_utils.py             # Database utilities
│   ├── test_data_generator.py  # Test data generation
│   ├── report_generator.py     # Report generation
│   ├── api_validator.py        # API validation
│   └── [more utilities...]
│
├── core/                        # Generic architecture components
│   ├── factory.py              # Factory pattern
│   ├── registry.py             # Service registry
│   ├── plugin.py               # Plugin system
│   ├── strategy.py             # Strategy pattern
│   ├── adapter.py              # Adapter pattern
│   └── component.py            # Component pattern
│
├── templates/                   # Code templates
│   ├── page_template.py        # Page object template
│   └── test_template.py        # Test template
│
├── docs/                        # Documentation
│   └── examples/               # Code examples
│
├── reports/                     # Test reports (auto-generated)
├── logs/                        # Log files (auto-generated)
│
├── conftest.py                 # Pytest configuration
├── pytest.ini                  # Pytest settings
├── requirements.txt            # Python dependencies
└── README.md                   # Main documentation
```

---

## Configuration Management

### Environment Configuration

Configuration files are located in `config/environments/`:
- `dev.json` - Development environment
- `qa.json` - QA environment
- `uat.json` - UAT environment
- `prod.json` - Production environment

### Configuration Structure

```json
{
  "app": {
    "base_url": "https://dev.example.com",
    "api_url": "https://api-dev.example.com"
  },
  "browser": {
    "name": "chromium",
    "headless": false,
    "viewport": {
      "width": 1920,
      "height": 1080
    }
  },
  "timeouts": {
    "default": 30000,
    "navigation": 60000,
    "api": 10000
  },
  "credentials": {
    "username": "dev_user",
    "password": "dev_password"
  },
  "database": {
    "host": "dev-db.example.com",
    "port": 5432,
    "name": "dev_db"
  }
}
```

### Environment Variables Override

You can override config values using environment variables:
- `ENV` - Environment name (dev, qa, uat, prod)
- `BASE_URL` - Overrides app.base_url
- `BROWSER` - Overrides browser.name
- `HEADLESS` - Overrides browser.headless (true/false)
- `TIMEOUT` - Overrides timeouts.default

### Usage in Code

```python
from config.environment_config import EnvironmentConfig

config = EnvironmentConfig()
base_url = config.get('app.base_url')
timeout = config.get('timeouts.default', 30000)
```

---

## Payload Management

### Flexible Payload Structure

Payloads are organized by environment with a common fallback:

```
payloads/environments/
├── dev/          # Dev-specific (highest priority)
├── qa/           # QA-specific
├── uat/          # UAT-specific
├── prod/         # Prod-specific
└── common/       # Shared payloads (fallback)
```

**Priority**: Environment-specific > Common

### Simple Payload Access

```python
# Get entire payload
payload = self.get_payload("user_payloads")

# Get specific key
user = self.get_payload("user_payloads", "valid_user")

# Quick access (defaults to user_payloads)
user = self.get_payload(key="valid_user")

# Even quicker - dedicated methods
user = self.get_payload_user("valid_user")
api_data = self.get_payload_api("create_user")

# Nested access with dot notation
username = self.get_payload("user_payloads", "valid_user.username")
email = self.get_payload("user_payloads", "valid_user.email")
```

### Payload Overrides

```python
# Override specific fields
user = self.get_payload("user_payloads", "valid_user",
                       username="custom_user",
                       email="custom@example.com")

# Using double underscore for nested keys
user = self.get_payload("user_payloads", "valid_user",
                       valid_user__username="custom",
                       valid_user__email="custom@example.com")
```

### Payload File Structure

```json
{
  "valid_user": {
    "username": "testuser",
    "email": "testuser@example.com",
    "password": "Test@123",
    "firstName": "Test",
    "lastName": "User"
  },
  "admin_user": {
    "username": "admin",
    "email": "admin@example.com",
    "password": "Admin@123",
    "role": "admin"
  }
}
```

### Best Practices

1. **Use common payloads** for data shared across environments
2. **Use environment-specific** for environment differences
3. **Never hardcode** test data in test code
4. **Use descriptive keys** for easy identification
5. **Keep payloads organized** by feature/domain

---

## Page Object Model

### Creating Page Objects

```python
from pages.base_page import BasePage

class LoginPage(BasePage):
    # Locators
    USERNAME_INPUT = "#username"
    PASSWORD_INPUT = "#password"
    LOGIN_BUTTON = "button[type='submit']"
    ERROR_MESSAGE = ".error-message"
    
    def __init__(self, page, config=None):
        super().__init__(page, config)
        self.url = "/login"
    
    def navigate(self):
        """Navigate to login page."""
        self.navigate_to(self.url)
    
    def enter_username(self, username: str):
        """Enter username."""
        self.fill(self.USERNAME_INPUT, username)
    
    def enter_password(self, password: str):
        """Enter password."""
        self.fill(self.PASSWORD_INPUT, password)
    
    def click_login(self):
        """Click login button."""
        self.click(self.LOGIN_BUTTON)
    
    def login(self, username: str, password: str):
        """Perform complete login."""
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()
    
    def is_error_visible(self) -> bool:
        """Check if error message is visible."""
        return self.is_element_visible(self.ERROR_MESSAGE)
```

### BasePage Methods

```python
# Navigation
page.navigate_to("/path")
page.reload()

# Element interactions
page.click(selector)
page.fill(selector, value)
page.get_text(selector)

# Waits
page.wait_for_element(selector)
page.is_element_visible(selector)

# Locators
locator = page.get_locator(selector)

# Screenshots
page.take_screenshot("filename.png")

# URL
current_url = page.get_current_url()
page.wait_for_url("pattern")
```

### Locator Strategies

```python
from utils.locator_strategies import LocatorStrategies

locators = LocatorStrategies(page)

# Multiple locator types
button = locators.by_role("button", name="Submit")
input = locators.by_label("Username")
link = locators.by_text("Click here")
element = locators.by_test_id("submit-btn")

# Combine locators
combined = locators.combine_locators(loc1, loc2)
```

---

## Writing Tests

### Test Structure

```python
from tests.base_test import BaseTest
from pages.login_page import LoginPage

class TestLogin(BaseTest):
    """Test class for login functionality."""
    
    def test_successful_login(self):
        """Test successful login with valid credentials."""
        # Arrange
        page = LoginPage(self.page, self.config)
        page.navigate()
        
        user = self.get_payload_user("valid_user")
        
        # Act
        page.login(user["username"], user["password"])
        
        # Assert
        assert page.get_current_url().endswith("/dashboard")
    
    def test_login_with_invalid_credentials(self):
        """Test login with invalid credentials."""
        # Arrange
        page = LoginPage(self.page, self.config)
        page.navigate()
        
        user = self.get_payload_user("invalid_user")
        
        # Act
        page.login(user["username"], user["password"])
        
        # Assert
        assert page.is_error_visible()
```

### Test Data Access

```python
# Quick user access
user = self.get_payload_user("valid_user")
admin = self.get_payload_user("admin_user")

# API payloads
api_data = self.get_payload_api("create_user")

# Custom payloads
custom = self.get_payload("custom_payloads", "key")

# With overrides
user = self.get_payload("user_payloads", "valid_user",
                       username="dynamic_user")
```

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_login.py -v

# Run specific test
pytest tests/test_login.py::TestLogin::test_successful_login -v

# Run with environment
ENV=qa pytest tests/ -v

# Run in parallel
pytest tests/ -n auto

# Generate HTML report
pytest tests/ --html=reports/report.html --self-contained-html

# Run with markers
pytest tests/ -m smoke
pytest tests/ -m "smoke and not slow"
```

### Test Markers

```python
import pytest

@pytest.mark.smoke
def test_critical_feature(self):
    """Smoke test."""
    pass

@pytest.mark.regression
def test_full_flow(self):
    """Regression test."""
    pass

@pytest.mark.api
def test_api_endpoint(self):
    """API test."""
    pass

@pytest.mark.slow
def test_long_running(self):
    """Slow test."""
    pass
```

---

## Utilities & Features

### Wait Strategies

```python
from utils.wait_strategies import WaitStrategies, retry

wait = WaitStrategies(page)

# Wait for element
wait.wait_for_element_visible("#submit-button", timeout=10000)

# Wait for text
wait.wait_for_text("#message", "Success")

# Wait for URL
wait.wait_for_url("*/dashboard")

# Wait for network
wait.wait_for_network_idle()

# Custom condition
wait.wait_for_custom_condition(lambda: condition(), timeout=5000)

# Retry decorator
@retry(max_attempts=3, delay=1.0)
def flaky_operation():
    # Your code
    pass
```

### Custom Assertions

```python
from utils.assertions import CustomAssertions

assertions = CustomAssertions(page)

# Element assertions
assertions.assert_element_visible("#success-message")
assertions.assert_element_not_visible("#error-message")
assertions.assert_text_contains("#message", "Success")
assertions.assert_count(".item", expected_count=5)

# URL assertions
assertions.assert_url_contains("/dashboard")

# Data assertions
assertions.assert_dict_contains(actual, expected)
assertions.assert_list_contains(items, expected_item)
```

### Validators

```python
from utils.validators import Validators

validators = Validators()

# Data validation
if validators.is_valid_email("test@example.com"):
    # Process email
    pass

if validators.is_valid_phone("+1234567890"):
    # Process phone
    pass

if validators.is_valid_url("https://example.com"):
    # Process URL
    pass
```

### API Testing

```python
from utils.api_client import APIClient
from utils.api_validator import APIResponseValidator
from config.environment_config import EnvironmentConfig

config = EnvironmentConfig()
api = APIClient(config)
validator = APIResponseValidator()

# Make API calls
response = api.post("users", json={"name": "John"})

# Validate response
validator.validate_status_code(response, 201)
validator.validate_json_schema(response.json(), {"id": int, "name": str})
validator.validate_response_time(response, max_time_ms=1000)
```

### Database Operations

```python
from utils.db_utils import DBUtils
from config.environment_config import EnvironmentConfig

config = EnvironmentConfig()
db_config = config.get('database')
db = DBUtils.create_client('postgresql', db_config)

db.connect()
results = db.execute_query("SELECT * FROM users WHERE id = %s", {"id": 1})
db.execute_update("UPDATE users SET name = %s WHERE id = %s", 
                  {"name": "New Name", "id": 1})
db.disconnect()
```

### Test Data Generation

```python
from utils.test_data_generator import TestDataGenerator

generator = TestDataGenerator()

# Generate test data
user = generator.generate_user_data()
product = generator.generate_product_data("Electronics")
order = generator.generate_order_data(user_id=1)
address = generator.generate_address_data()

# Bulk generation
users = generator.generate_bulk_data("user", count=10)
```

### Screenshot Management

```python
from utils.screenshot_manager import ScreenshotManager

screenshot_mgr = ScreenshotManager()

# Take screenshots
screenshot_mgr.take_screenshot(page, "test_screenshot", full_page=True)
screenshot_mgr.take_element_screenshot(page, "#element", "element_screenshot")

# Cleanup old screenshots
screenshot_mgr.cleanup_old_screenshots(days=30)
```

### Data-Driven Testing

```python
from utils.data_driven import DataDrivenHelper
import pytest

helper = DataDrivenHelper()

# Load test data
test_data = helper.load_test_data_from_csv("tests/test_data/users.csv")
# or
test_data = helper.load_test_data_from_json("tests/test_data/test_cases.json", "login_tests")

# Use in tests
@pytest.mark.parametrize("user", test_data)
def test_login(user):
    # Use user data from CSV/JSON
    pass
```

---

## Architecture & Design Patterns

### SOLID Principles

1. **Single Responsibility**: Each class has one clear purpose
2. **Open/Closed**: Open for extension, closed for modification
3. **Liskov Substitution**: Derived classes can substitute base classes
4. **Interface Segregation**: Clients don't depend on unused methods
5. **Dependency Inversion**: Depend on abstractions, not concretions

### Design Patterns

#### Factory Pattern
```python
from core.factory import ComponentFactory

factory = ComponentFactory()
factory.register("MyComponent", MyComponentClass)
instance = factory.create("MyComponent", arg1, arg2)
```

#### Service Registry
```python
from core.registry import service_registry

# Register service
service_registry.register("my_service", my_service_instance)

# Get service
service = service_registry.get("my_service")
```

#### Strategy Pattern
```python
from core.strategy import StrategyContext, StrategyRegistry

# Using context
context = StrategyContext()
context.set_strategy(FastStrategy())
result = context.execute()

# Using registry
registry = StrategyRegistry()
registry.register("fast", FastStrategy(), is_default=True)
strategy = registry.get("fast")
```

#### Plugin System
```python
from core.plugin import IPlugin, plugin_manager

class MyPlugin(IPlugin):
    def initialize(self, context):
        return True
    def get_name(self):
        return "MyPlugin"
    def get_version(self):
        return "1.0.0"

plugin_manager.register_plugin(MyPlugin())
```

---

## Best Practices

### 1. Page Object Model
- Always use POM for page interactions
- Keep locators in page objects
- Create reusable page methods
- Don't mix page logic with test logic

### 2. Test Data Management
- Keep all test data in payload files
- Use common payloads for shared data
- Use environment-specific for differences
- Never hardcode test data

### 3. Configuration
- Use environment-specific configurations
- Override with environment variables when needed
- Keep sensitive data out of config files (use env vars)

### 4. Error Handling
- Use wait strategies instead of hardcoded sleeps
- Implement proper error handling
- Use retry decorator for flaky operations
- Take screenshots on failures

### 5. Code Organization
- Follow naming conventions
- Keep tests focused and atomic
- Use descriptive test names
- Add comments for complex logic

### 6. Logging
- Use logger for important operations
- Log test steps for debugging
- Check logs in `logs/` directory

### 7. Test Execution
- Use markers for test categorization
- Run tests in parallel when possible
- Generate reports for analysis
- Clean up test data after tests

---

## Troubleshooting

### Common Issues

#### 1. Payload Not Found
```
Error: Payload file not found: user_payloads.json
```
**Solution**: 
- Check if file exists in `payloads/environments/{env}/`
- Or create in `payloads/environments/common/`
- Verify environment is set correctly

#### 2. Element Not Found
```
Error: Element not visible: #selector
```
**Solution**:
- Use wait strategies: `wait.wait_for_element_visible(selector)`
- Check selector is correct
- Verify element exists on page

#### 3. Configuration Not Found
```
Error: Configuration file not found
```
**Solution**:
- Create config file in `config/environments/{env}.json`
- Set ENV environment variable
- Check file path is correct

#### 4. Import Errors
```
Error: Cannot import module
```
**Solution**:
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check Python path
- Verify module structure

### Debugging Tips

1. **Check Logs**: Review `logs/` directory for detailed error messages
2. **Screenshots**: Check `reports/screenshots/` for failure screenshots
3. **Run Single Test**: Isolate issues by running one test at a time
4. **Use Debug Mode**: Set `headless=false` in config to see browser
5. **Increase Timeouts**: Adjust timeout values if tests are flaky

---

## Quick Reference

### Payload Access
```python
# Quick methods
user = self.get_payload_user("valid_user")
api = self.get_payload_api("create_user")

# Full methods
data = self.get_payload("payload_name", "key")
data = self.get_payload("payload_name", "key", override="value")
```

### Page Operations
```python
page.navigate_to("/path")
page.click(selector)
page.fill(selector, value)
page.get_text(selector)
page.wait_for_element(selector)
page.is_element_visible(selector)
```

### Test Execution
```bash
pytest tests/ -v                    # Run all tests
pytest tests/ -m smoke             # Run smoke tests
pytest tests/ -n auto              # Run in parallel
pytest tests/ --html=reports/...   # Generate report
```

### Environment
```bash
export ENV=qa                      # Set environment
ENV=qa pytest tests/               # Run with environment
```

---

## Support & Resources

- **Templates**: Check `templates/` for code templates
- **Examples**: See `docs/examples/` for usage examples
- **Logs**: Review `logs/` for execution details
- **Reports**: Check `reports/` for test results

---

**For questions or issues, refer to this guide or check the framework documentation.**

