#!/usr/bin/env python3
"""
Browser Manager
Handles browser lifecycle and operations.
"""

from typing import Optional
from playwright.sync_api import sync_playwright, Browser, Page


class BrowserManager:
    """Manages browser lifecycle and operations."""
    
    def __init__(self):
        """Initialize the browser manager."""
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.playwright = None
    
    def start_browser(self, headless: bool = False) -> None:
        """
        Start the browser and create a new page.
        
        Args:
            headless: Whether to run browser in headless mode
        """
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=headless)
        self.page = self.browser.new_page()
        print("✓ Browser started")
    
    def close_browser(self) -> None:
        """Close the browser and cleanup resources."""
        if self.browser:
            try:
                self.browser.close()
                print("✓ Browser closed")
            except:
                pass  # Ignore connection errors when closing
        
        if self.playwright:
            try:
                self.playwright.stop()
            except:
                pass  # Ignore cleanup errors
    
    def keep_browser_open(self) -> None:
        """Keep browser open for inspection."""
        if self.browser:
            print("✓ Browser kept open for inspection")
            print("Press Ctrl+C to close the browser when done")
    
    def get_page(self) -> Page:
        """
        Get the current page object.
        
        Returns:
            Playwright Page object
            
        Raises:
            Exception: If browser is not started
        """
        if not self.page:
            raise Exception("Browser not started. Call start_browser() first.")
        return self.page
    
    def is_browser_running(self) -> bool:
        """
        Check if browser is currently running.
        
        Returns:
            True if browser is running, False otherwise
        """
        return self.browser is not None and self.page is not None
