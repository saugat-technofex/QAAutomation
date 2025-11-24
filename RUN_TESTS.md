# How to Run All Tests

## Quick Start

### Run All Tests (Recommended)
```bash
cd QAAutomation
$env:ENV = "qa"
$env:BASE_URL = "http://localhost:3000"
pytest tests/ -v --html=reports/report.html --self-contained-html --tb=short -o addopts=""
```

### Run All Tests (Simple)
```bash
cd QAAutomation
pytest tests/ -v
```

## Different Ways to Run Tests

### 1. Run All Tests in Tests Directory
```bash
pytest tests/ -v
```
This will discover and run all test files matching `test_*.py` pattern in the `tests/` directory.

### 2. Run Specific Test Files
```bash
# Run only restaurant login tests
pytest tests/test_restaurant_login.py -v

# Run only customer login tests
pytest tests/test_customer_login.py -v

# Run both login test files
pytest tests/test_restaurant_login.py tests/test_customer_login.py -v
```

### 3. Run Specific Test Classes
```bash
# Run only TestRestaurantLogin class
pytest tests/test_restaurant_login.py::TestRestaurantLogin -v

# Run only TestCustomerLogin class
pytest tests/test_customer_login.py::TestCustomerLogin -v
```

### 4. Run Specific Test Methods
```bash
# Run a specific test method
pytest tests/test_restaurant_login.py::TestRestaurantLogin::test_restaurant_login_success_with_valid_credentials -v

# Run multiple specific tests
pytest tests/test_restaurant_login.py::TestRestaurantLogin::test_restaurant_login_success_with_valid_credentials tests/test_customer_login.py::TestCustomerLogin::test_customer_login_success_with_valid_credentials -v
```

### 5. Run Tests with Markers
```bash
# Run tests marked with @pytest.mark.smoke
pytest -m smoke -v

# Run tests marked with @pytest.mark.regression
pytest -m regression -v

# Run tests excluding slow tests
pytest -m "not slow" -v
```

### 6. Run Tests in Parallel (if pytest-xdist is installed)
```bash
# Run tests in parallel with 4 workers
pytest tests/ -v -n 4

# Auto-detect number of CPUs
pytest tests/ -v -n auto
```

## Environment Setup

### Set Environment Variables (PowerShell)
```powershell
$env:ENV = "qa"                    # or "dev", "uat", "prod"
$env:BASE_URL = "http://localhost:3000"
```

### Set Environment Variables (Command Prompt)
```cmd
set ENV=qa
set BASE_URL=http://localhost:3000
```

### Set Environment Variables (Linux/Mac)
```bash
export ENV=qa
export BASE_URL=http://localhost:3000
```

## Output Options

### Verbose Output
```bash
pytest tests/ -v                    # Verbose
pytest tests/ -vv                   # More verbose
pytest tests/ -vvv                  # Maximum verbosity
```

### Generate HTML Report
```bash
pytest tests/ -v --html=reports/report.html --self-contained-html
```

### Show Test Output
```bash
pytest tests/ -v -s                # Show print statements
pytest tests/ -v --capture=no       # Don't capture output
```

### Stop on First Failure
```bash
pytest tests/ -v -x                # Stop on first failure
pytest tests/ -v --maxfail=3       # Stop after 3 failures
```

## Test Summary

### Current Test Suite
- **Total Tests**: 16
  - Restaurant Login Tests: 8
  - Customer Login Tests: 8

### Test Files
- `tests/test_restaurant_login.py` - Restaurant login automation
- `tests/test_customer_login.py` - Customer login automation

## Complete Command Example

```bash
# Full command with all options
cd QAAutomation
$env:ENV = "qa"
$env:BASE_URL = "http://localhost:3000"
pytest tests/ -v \
  --html=reports/report.html \
  --self-contained-html \
  --tb=short \
  -o addopts="" \
  --maxfail=5
```

## View Test Results

After running tests, view the HTML report:
```bash
# Windows
start reports/report.html

# Linux/Mac
open reports/report.html
# or
xdg-open reports/report.html
```

## Troubleshooting

### If HTML report generation fails
```bash
# Install pytest-html
pip install pytest-html

# Or run without HTML report
pytest tests/ -v -o addopts=""
```

### If tests timeout
```bash
# Increase timeout
pytest tests/ -v --timeout=300
```

### Run tests in headless mode
The browser runs in headless mode by default (configured in `conftest.py`). To run in headed mode, modify the configuration.

