# Test Results Storage Location

## Overview
Test results from the restaurant login automation tests are stored in multiple locations:

## 1. **Console Output** (Primary)
- **Location**: Terminal/Command Prompt output
- **Content**: Real-time test execution results
- **Format**: Text output with pass/fail status
- **Example Output**:
  ```
  ============================ test session starts =============================
  tests/test_restaurant_login.py::TestRestaurantLogin::test_restaurant_login_success_with_valid_credentials[chromium] PASSED
  ============================ 8 passed in 57.74s =============================
  ```

## 2. **HTML Report** (When enabled)
- **Location**: `QAAutomation/reports/report.html`
- **Status**: Currently disabled (using `-o addopts=""`)
- **To Enable**: Run without `-o addopts=""` flag:
  ```bash
  pytest tests/test_restaurant_login.py -v
  ```
- **Content**: Self-contained HTML report with test results, timings, and details

## 3. **Screenshots** (On Failure)
- **Location**: `QAAutomation/reports/screenshots/`
- **Format**: PNG images
- **Naming**: `{test_name}_failure.png`
- **Current Files**:
  - `TestRestaurantLogin_test_restaurant_login_success_with_valid_credentials[chromium]_failure.png`
  - `TestRestaurantLogin_test_restaurant_login_with_invalid_credentials[chromium]_failure.png`
  - `unknown_test_failure.png`

## 4. **Video Recordings** (If enabled)
- **Location**: `QAAutomation/reports/videos/`
- **Format**: WebM video files
- **Status**: Configured in `conftest.py` but may require additional setup

## 5. **Log Files**
- **Location**: `QAAutomation/logs/`
- **Format**: Text log files with timestamp
- **Current File**: `automation_20251122.log`
- **Content**: Detailed execution logs with INFO, DEBUG, ERROR levels

## 6. **JSON Reports** (Using ReportGenerator)
- **Location**: `QAAutomation/reports/`
- **Format**: JSON files
- **Files**:
  - `test_summary_{timestamp}.json` - Test summary
  - `test_report_{timestamp}.json` - Detailed report
- **Status**: Can be generated programmatically using `ReportGenerator` utility

## 7. **Pytest Cache**
- **Location**: `QAAutomation/.pytest_cache/`
- **Content**: Pytest internal cache and metadata

## How to Generate HTML Report

To generate an HTML report with test results:

```bash
cd QAAutomation
$env:ENV = "qa"
$env:BASE_URL = "http://localhost:3000"
pytest tests/test_restaurant_login.py -v --html=reports/report.html --self-contained-html
```

The HTML report will be saved at: `QAAutomation/reports/report.html`

## Directory Structure

```
QAAutomation/
├── reports/
│   ├── report.html              # HTML test report (when generated)
│   ├── screenshots/              # Failure screenshots
│   │   └── *.png
│   ├── videos/                   # Test execution videos (if enabled)
│   └── test_summary_*.json       # JSON reports (if generated)
├── logs/
│   └── automation_*.log          # Execution logs
└── .pytest_cache/                # Pytest cache
```

## Current Test Run Results

**Last Execution:**
- **Total Tests**: 8
- **Passed**: 8
- **Failed**: 0
- **Execution Time**: ~58 seconds
- **Results Location**: Console output (primary)
- **Screenshots**: `reports/screenshots/` (from previous failed runs)
- **Logs**: `logs/automation_20251122.log`

## CI/CD Integration

For CI/CD pipelines (GitHub Actions), test results are uploaded as artifacts:
- **Location**: GitHub Actions artifacts
- **Path**: `reports/` and `logs/` directories
- **Configuration**: `.github/workflows/ci.yml`

