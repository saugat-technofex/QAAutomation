"""
Pytest Configuration and Fixtures
Follows Single Responsibility Principle - handles test configuration only
"""
import pytest
from dotenv import load_dotenv
from playwright.sync_api import Browser, BrowserType
from config.environment_config import EnvironmentConfig

load_dotenv()


def pytest_configure(config):
    for line in (
        "smoke: quick smoke tests",
        "login: login flow tests",
        "slow: tests that need extra time or manual steps",
        "moneyfex_uat: Moneyfex UAT portal (staff login UI)",
    ):
        config.addinivalue_line("markers", line)


@pytest.fixture(scope="session")
def browser_type_launch_args():
    """
    Browser launch arguments fixture.
    Configure browser launch options here.
    """
    return {
        "headless": False,  # Can be overridden by environment config
        "slow_mo": 0,  # Slow down operations for debugging
    }


@pytest.fixture(scope="session")
def browser_context_args():
    """
    Browser context arguments fixture.
    Configure context options here.
    """
    config = EnvironmentConfig()
    viewport = config.get('browser.viewport', {})
    
    return {
        "viewport": {
            "width": viewport.get('width', 1536),
            "height": viewport.get('height', 864)
        },
        "ignore_https_errors": True,
        "record_video_dir": "reports/videos/",
        "record_video_size": {"width": 1536, "height": 864}
    }


@pytest.fixture(scope="session")
def env_config():
    """
    Environment configuration fixture.
    Provides access to environment config in tests.
    """
    return EnvironmentConfig()


@pytest.fixture(scope="session")
def environment():
    """
    Environment name fixture.
    """
    import os
    return os.getenv('ENV', 'dev')


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Hook to capture test results for screenshots.
    """
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)
    
    # Store test name and failure status
    if rep.when == "call":
        pytest.test_failed = rep.failed
        pytest.current_test_name = f"{item.cls.__name__}::{item.name}" if item.cls else item.name

