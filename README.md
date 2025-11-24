# Playwright Automation Framework

Enterprise-grade Playwright automation framework built with Python, following SOLID principles and QA best practices.

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt
playwright install

# Run tests
pytest tests/ -v
```

## 🏗️ Architecture

- **SOLID Principles**: All classes follow best practices
- **Design Patterns**: Factory, Strategy, Adapter, Plugin, Component patterns
- **Page Object Model**: Clean separation of concerns
- **Environment-based**: Separate configs for dev, qa, uat, prod
- **Flexible Payloads**: Easy-to-use payload management
- **Modular Design**: Reusable components

## 📁 Project Structure

```
QAAutomation/
├── config/              # Configuration (dev, qa, uat, prod)
├── pages/               # Page Object Models
├── tests/               # Test cases
├── payloads/            # Test data (flexible structure)
│   ├── environments/    # Environment-specific payloads
│   └── common/          # Common payloads (shared)
├── utils/               # Utilities
├── core/                # Generic architecture components
├── templates/           # Code templates
├── docs/                # Documentation
└── reports/             # Test reports (auto-generated)
```

## 💡 Easy Payload Usage

```python
from tests.base_test import BaseTest

class TestLogin(BaseTest):
    def test_login(self):
        # Simple payload access
        user = self.get_payload(key="valid_user")  # Gets from user_payloads
        
        # Or specify payload file
        user = self.get_payload("user_payloads", "valid_user")
        
        # Quick user access
        user = self.get_payload_user("valid_user")
        
        # With overrides
        user = self.get_payload("user_payloads", "valid_user", 
                               username="custom_user")
```

## 📚 Documentation

- **[Complete Guidelines](GUIDELINES.md)** - Comprehensive framework guide
- **[Templates](templates/)** - Code templates for pages and tests
- **[Examples](docs/examples/)** - Code examples

## 🎯 Key Features

- ✅ **Flexible Payloads**: Simple API with dot notation support
- ✅ **Environment Management**: Easy environment switching
- ✅ **Page Object Model**: Clean, maintainable page objects
- ✅ **Comprehensive Utilities**: Wait strategies, validators, assertions
- ✅ **Database Support**: PostgreSQL and MySQL clients
- ✅ **API Testing**: Full API client with validation
- ✅ **Data-Driven Testing**: CSV/JSON support
- ✅ **Enhanced Reporting**: HTML and JSON reports
- ✅ **CI/CD Ready**: GitHub Actions workflow

## 🔧 Configuration

Set environment:
```bash
export ENV=qa  # or dev, uat, prod
```

Edit `config/environments/{env}.json` with your URLs and settings.

## 📝 Writing Tests

```python
from tests.base_test import BaseTest
from pages.login_page import LoginPage

class TestLogin(BaseTest):
    def test_successful_login(self):
        page = LoginPage(self.page, self.config)
        page.navigate()
        
        # Get test data
        user = self.get_payload(key="valid_user")
        
        # Perform test
        page.login(user["username"], user["password"])
        assert page.is_success_visible()
```

## 🎨 Payload Structure

Payloads can be organized flexibly:

```
payloads/
├── environments/
│   ├── dev/          # Dev-specific payloads
│   ├── qa/           # QA-specific payloads
│   └── common/       # Shared payloads (fallback)
```

## 📦 Utilities

- **Wait Strategies**: Robust waits with retry
- **Locator Strategies**: Multiple locator types
- **Validators**: Data validation utilities
- **Assertions**: Custom assertions
- **File Utils**: JSON/CSV operations
- **Screenshot Manager**: Screenshot handling
- **Test Data Generator**: Dynamic data generation
- **API Validator**: Response validation
- **Report Generator**: Test reporting

## 🤝 Contributing

1. Follow SOLID principles
2. Use Page Object Model
3. Keep payloads in files, not code
4. Write clear test names
5. Update documentation

## 📄 License

Internal QA automation use.

---

**For detailed documentation, see [docs/](docs/) directory.**
