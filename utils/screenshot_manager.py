"""
Screenshot Manager
Follows Single Responsibility Principle - handles screenshot operations only
"""
from pathlib import Path
from datetime import datetime
from typing import Optional
from playwright.sync_api import Page
from utils.logger import Logger
from utils.file_utils import FileUtils


class ScreenshotManager:
    """
    Screenshot management utility.
    Follows Single Responsibility Principle - handles screenshots only.
    """
    
    def __init__(self, base_dir: str = "reports/screenshots"):
        """
        Initialize screenshot manager.
        
        Args:
            base_dir: Base directory for screenshots
        """
        self.base_dir = Path(base_dir)
        self.file_utils = FileUtils()
        self.logger = Logger().get_logger()
        self.file_utils.create_directory(str(self.base_dir))
    
    def take_screenshot(
        self,
        page: Page,
        name: str,
        full_page: bool = False,
        timeout: Optional[int] = None
    ) -> str:
        """
        Take a screenshot.
        
        Args:
            page: Playwright Page object
            name: Screenshot name (without extension)
            full_page: Whether to capture full page
            timeout: Optional timeout in milliseconds
            
        Returns:
            Path to saved screenshot
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{name}_{timestamp}.png"
        file_path = self.base_dir / filename
        
        try:
            page.screenshot(
                path=str(file_path),
                full_page=full_page,
                timeout=timeout
            )
            self.logger.info(f"Screenshot saved: {file_path}")
            return str(file_path)
        except Exception as e:
            self.logger.error(f"Error taking screenshot: {str(e)}")
            raise
    
    def take_element_screenshot(
        self,
        page: Page,
        selector: str,
        name: str,
        timeout: Optional[int] = None
    ) -> str:
        """
        Take screenshot of a specific element.
        
        Args:
            page: Playwright Page object
            selector: Element selector
            name: Screenshot name (without extension)
            timeout: Optional timeout in milliseconds
            
        Returns:
            Path to saved screenshot
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{name}_{timestamp}.png"
        file_path = self.base_dir / filename
        
        try:
            element = page.locator(selector)
            element.screenshot(path=str(file_path), timeout=timeout)
            self.logger.info(f"Element screenshot saved: {file_path}")
            return str(file_path)
        except Exception as e:
            self.logger.error(f"Error taking element screenshot: {str(e)}")
            raise
    
    def cleanup_old_screenshots(self, days: int = 30):
        """
        Clean up screenshots older than specified days.
        
        Args:
            days: Number of days to keep screenshots
        """
        from datetime import timedelta
        cutoff_date = datetime.now() - timedelta(days=days)
        
        deleted_count = 0
        for file_path in self.base_dir.glob("*.png"):
            file_time = datetime.fromtimestamp(file_path.stat().st_mtime)
            if file_time < cutoff_date:
                try:
                    self.file_utils.delete_file(str(file_path))
                    deleted_count += 1
                except Exception:
                    pass
        
        if deleted_count > 0:
            self.logger.info(f"Cleaned up {deleted_count} old screenshots")

