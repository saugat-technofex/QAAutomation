"""
Additional Test Fixtures
Follows Single Responsibility Principle - provides test fixtures only
"""
import pytest
from playwright.sync_api import Page
from config.environment_config import EnvironmentConfig
from payloads.payload_manager import PayloadManager
from utils.api_client import APIClient
from utils.screenshot_manager import ScreenshotManager
from utils.wait_strategies import WaitStrategies
from utils.locator_strategies import LocatorStrategies
from utils.assertions import CustomAssertions


@pytest.fixture(scope="function")
def payload_manager(env_config):
    """
    Payload manager fixture.
    
    Args:
        env_config: Environment configuration fixture
        
    Yields:
        PayloadManager instance
    """
    manager = PayloadManager(env_config.get_environment())
    yield manager
    manager.clear_cache()


@pytest.fixture(scope="function")
def api_client(env_config):
    """
    API client fixture.
    
    Args:
        env_config: Environment configuration fixture
        
    Yields:
        APIClient instance
    """
    client = APIClient(env_config)
    yield client
    client.clear_auth()


@pytest.fixture(scope="function")
def screenshot_manager():
    """
    Screenshot manager fixture.
    
    Yields:
        ScreenshotManager instance
    """
    manager = ScreenshotManager()
    yield manager


@pytest.fixture(scope="function")
def wait_strategies(page):
    """
    Wait strategies fixture.
    
    Args:
        page: Playwright Page fixture
        
    Yields:
        WaitStrategies instance
    """
    strategies = WaitStrategies(page)
    yield strategies


@pytest.fixture(scope="function")
def locator_strategies(page):
    """
    Locator strategies fixture.
    
    Args:
        page: Playwright Page fixture
        
    Yields:
        LocatorStrategies instance
    """
    strategies = LocatorStrategies(page)
    yield strategies


@pytest.fixture(scope="function")
def assertions(page):
    """
    Custom assertions fixture.
    
    Args:
        page: Playwright Page fixture
        
    Yields:
        CustomAssertions instance
    """
    assertions = CustomAssertions(page)
    yield assertions


@pytest.fixture(scope="function", autouse=True)
def test_setup_teardown(page: Page, screenshot_manager: ScreenshotManager):
    """
    Automatic test setup and teardown fixture.
    Takes screenshot on test failure.
    
    Args:
        page: Playwright Page fixture
        screenshot_manager: Screenshot manager fixture
    """
    # Setup
    yield
    
    # Teardown - take screenshot on failure
    if hasattr(pytest, 'test_failed') and pytest.test_failed:
        try:
            test_name = getattr(pytest, 'current_test_name', 'unknown_test')
            screenshot_manager.take_screenshot(
                page,
                f"failure_{test_name}",
                full_page=True
            )
        except Exception as e:
            # Log error but don't fail test
            import logging
            logging.getLogger().error(f"Failed to take screenshot: {str(e)}")

