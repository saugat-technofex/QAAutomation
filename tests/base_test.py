"""
Base Test Class
Follows Single Responsibility Principle - handles test setup, teardown, and provides access to common test utilities
"""
import os
import pytest
from typing import Dict, Any
from pathlib import Path
from playwright.sync_api import Page, Browser, BrowserContext
from config.environment_config import EnvironmentConfig
from utils.logger import Logger


class BaseTest:
    """
    Base class for all test cases.
    Follows Open/Closed Principle - open for extension, closed for modification.
    """
    
    @pytest.fixture(scope="class", autouse=True)
    def setup_class(self, browser: Browser):
        """
        Class-level setup fixture.
        Runs once per test class.
        
        Args:
            browser: Playwright Browser instance
        """
        self.config = EnvironmentConfig()
        from payloads.payload_manager import PayloadManager
        self.payload_manager = PayloadManager(self.config.get_environment())
        self.logger = Logger().get_logger()
        self.browser = browser
        
        # Set browser context options
        viewport = self.config.get('browser.viewport', {})
        self.context_options = {
            'viewport': {
                'width': viewport.get('width', 1536),
                'height': viewport.get('height', 864)
            },
            'ignore_https_errors': True
        }
        
        yield
        
        # Class-level teardown
        self.logger.info("Class-level teardown completed")
    
    @pytest.fixture(scope="function", autouse=True)
    def setup_test(self, browser: Browser, setup_class, request):
        """
        Test-level setup fixture.
        Runs before each test method.
        
        Args:
            browser: Playwright Browser instance
            setup_class: Class-level setup fixture (dependency)
            request: Pytest request object for accessing test information
        """
        # Ensure all required attributes are initialized (fallback if setup_class didn't run)
        if not hasattr(self, 'config'):
            self.config = EnvironmentConfig()
        if not hasattr(self, 'logger'):
            self.logger = Logger().get_logger()
        if not hasattr(self, 'payload_manager'):
            from payloads.payload_manager import PayloadManager
            self.payload_manager = PayloadManager(self.config.get_environment())
        if not hasattr(self, 'browser'):
            self.browser = browser
        if not hasattr(self, 'context_options'):
            viewport = self.config.get('browser.viewport', {})
            self.context_options = {
                'viewport': {
                    'width': viewport.get('width', 1536) if isinstance(viewport, dict) else 1536,
                    'height': viewport.get('height', 864) if isinstance(viewport, dict) else 864
                },
                'ignore_https_errors': True
            }
        
        # Get test name for video file naming
        test_name = 'unknown_test'
        feature_name = 'unknown'
        try:
            # Get test name from pytest request
            if request and hasattr(request, 'node'):
                # Format: ClassName::test_method_name
                if request.cls:
                    test_name = f"{request.cls.__name__}::{request.node.name}"
                else:
                    test_name = request.node.name
                
                # Extract feature name from test file path
                if hasattr(request, 'fspath') and request.fspath:
                    # Get file path: tests/test_login.py -> login
                    file_path = str(request.fspath)
                    file_name = Path(file_path).stem  # test_login
                    # Remove 'test_' prefix if present
                    if file_name.startswith('test_'):
                        feature_name = file_name[5:]  # login
                    else:
                        feature_name = file_name
                elif hasattr(request.node, 'fspath') and request.node.fspath:
                    file_path = str(request.node.fspath)
                    file_name = Path(file_path).stem
                    if file_name.startswith('test_'):
                        feature_name = file_name[5:]
                    else:
                        feature_name = file_name
            # Fallback to pytest current_test_name if available
            elif hasattr(pytest, 'current_test_name') and pytest.current_test_name:
                test_name = pytest.current_test_name
        except Exception as e:
            self.logger.warning(f"Could not determine test name or feature: {str(e)}")
        
        # Sanitize test name and feature name for file paths (remove invalid characters)
        safe_test_name = test_name.replace("::", "_").replace(":", "_").replace("/", "_").replace("\\", "_").replace("[", "_").replace("]", "_")
        safe_feature_name = feature_name.replace("::", "_").replace(":", "_").replace("/", "_").replace("\\", "_").replace("[", "_").replace("]", "_")
        
        # Create feature-based directory structure
        # reports/login/screenshots, reports/login/videos
        screenshots_dir = Path(f"reports/{safe_feature_name}/screenshots")
        videos_dir = Path(f"reports/{safe_feature_name}/videos")
        screenshots_dir.mkdir(parents=True, exist_ok=True)
        videos_dir.mkdir(parents=True, exist_ok=True)
        
        # Optional Playwright storage state (e.g. MONEYFEX_UAT_STORAGE_STATE from QAAutomationBrowser)
        context_opts = dict(self.context_options)
        storage_raw = os.getenv('MONEYFEX_UAT_STORAGE_STATE') or os.getenv('PLAYWRIGHT_STORAGE_STATE')
        if storage_raw:
            storage_path = Path(storage_raw.strip())
            if storage_path.is_file():
                context_opts['storage_state'] = str(storage_path.resolve())

        # Add video recording to context options
        # Playwright uses record_video_dir and automatically names files
        # We'll rename the video file after context closes
        context_options_with_video = {
            **context_opts,
            'record_video_dir': str(videos_dir),
            'record_video_size': {
                'width': context_opts['viewport']['width'],
                'height': context_opts['viewport']['height']
            }
        }
        
        # Create browser context with video recording
        context = browser.new_context(**context_options_with_video)
        
        # Store context, test name, feature name, and paths for cleanup
        self._test_context = context
        self._test_name = test_name
        self._safe_test_name = safe_test_name
        self._safe_feature_name = safe_feature_name
        self._screenshots_dir = screenshots_dir
        self._videos_dir = videos_dir
        
        # Create page
        self.page = context.new_page()
        
        # Set default timeout
        self.page.set_default_timeout(self.config.get('timeouts.default', 30000))
        
        self.logger.info(f"Starting test: {test_name}")
        self.logger.info(f"Feature: {safe_feature_name}")
        self.logger.info(f"Screenshots will be saved to: {screenshots_dir}")
        self.logger.info(f"Video will be saved to: {videos_dir}/{safe_test_name}.webm")
        
        yield
        
        # Test-level teardown - use stored values
        stored_test_name = getattr(self, '_test_name', 'unknown_test')
        stored_safe_name = getattr(self, '_safe_test_name', 'unknown_test')
        stored_feature_name = getattr(self, '_safe_feature_name', 'unknown')
        stored_context = getattr(self, '_test_context', None)
        stored_screenshots_dir = getattr(self, '_screenshots_dir', Path(f"reports/{stored_feature_name}/screenshots"))
        stored_videos_dir = getattr(self, '_videos_dir', Path(f"reports/{stored_feature_name}/videos"))
        
        self.logger.info(f"Completing test: {stored_test_name}")
        
        # Take screenshot on failure - save to feature-based folder
        if hasattr(pytest, 'test_failed') and pytest.test_failed:
            screenshot_path = stored_screenshots_dir / f"{stored_safe_name}_failure.png"
            try:
                # Ensure directory exists
                screenshot_path.parent.mkdir(parents=True, exist_ok=True)
                self.page.screenshot(path=str(screenshot_path))
                self.logger.error(f"Screenshot saved: {screenshot_path}")
            except Exception as e:
                self.logger.warning(f"Failed to save screenshot: {str(e)}")
        
        # Close page
        self.page.close()
        
        # Close context (this will finalize and save the video)
        if stored_context:
            try:
                # Get video path before closing if available
                video_path_before_close = None
                try:
                    # In Playwright, video path is available via context.video.path()
                    if hasattr(stored_context, 'video') and stored_context.video:
                        video_path_before_close = stored_context.video.path()
                except:
                    pass
                
                stored_context.close()
                
                # Playwright saves videos with auto-generated names in the record_video_dir
                # Wait a moment for Playwright to save the video
                import time
                time.sleep(0.5)
                
                # Look for the most recently created video file in the directory
                video_files = list(stored_videos_dir.glob("*.webm"))
                if video_files:
                    # Get the most recent video file
                    latest_video = max(video_files, key=lambda p: p.stat().st_mtime)
                    target_video_path = stored_videos_dir / f"{stored_safe_name}.webm"
                    
                    # Rename to our desired name
                    if latest_video != target_video_path:
                        try:
                            # If target exists, remove it first
                            if target_video_path.exists():
                                target_video_path.unlink()
                            latest_video.rename(target_video_path)
                            self.logger.info(f"Video renamed to: {target_video_path}")
                        except Exception as rename_error:
                            self.logger.warning(f"Could not rename video file: {str(rename_error)}")
                            target_video_path = latest_video
                    
                    if target_video_path.exists():
                        file_size = target_video_path.stat().st_size
                        self.logger.info(f"Video saved successfully: {target_video_path} ({file_size} bytes)")
                    else:
                        self.logger.warning(f"Video file not found at expected path: {target_video_path}")
                else:
                    self.logger.warning(f"No video files found in {stored_videos_dir}")
            except Exception as e:
                self.logger.error(f"Error closing context or saving video: {str(e)}")
        
        # Clean up references
        for attr in ['_test_context', '_test_name', '_safe_test_name', '_safe_feature_name', '_screenshots_dir', '_videos_dir']:
            if hasattr(self, attr):
                delattr(self, attr)
    
    def navigate_to(self, path: str = ""):
        """
        Navigate to a URL.
        
        Args:
            path: URL path to navigate to
        """
        base_url = self.config.get('app.base_url')
        url = f"{base_url}/{path.lstrip('/')}" if path else base_url
        self.logger.info(f"Navigating to: {url}")
        self.page.goto(url, wait_until='networkidle')

