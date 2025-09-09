#!/usr/bin/env python3
"""
Element Finder
Handles finding UI elements using various selector strategies.
"""

from typing import Optional
from playwright.sync_api import Page


class ElementFinder:
    """Finds UI elements using multiple selector strategies."""
    
    def __init__(self, page: Page):
        """Initialize with a Playwright page object."""
        self.page = page
    
    def find_element(self, target: str, selector_type: str) -> str:
        """
        Find an element using various selector strategies.
        
        Args:
            target: The element identifier (text, id, etc.)
            selector_type: Type of selector to use
            
        Returns:
            CSS selector string for the found element
            
        Raises:
            Exception: If element cannot be found
        """
        selectors = self._get_primary_selectors(target, selector_type)
        
        # Try primary selectors first
        for selector in selectors:
            if self._is_element_visible(selector):
                return selector
        
        # If no specific selector worked, try general approach
        general_selectors = self._get_general_selectors(target)
        
        for selector in general_selectors:
            if self._is_element_visible(selector):
                return selector
        
        # Last resort: try to find any clickable element that might contain the target text
        fallback_selectors = self._get_fallback_selectors(target)
        
        for selector in fallback_selectors:
            if self._is_element_visible(selector):
                return selector
        
        raise Exception(f"Could not find element: {target}")
    
    def _get_primary_selectors(self, target: str, selector_type: str) -> list:
        """Get primary selectors based on selector type."""
        if selector_type == "text":
            return [
                f"text='{target}'",
                f"text={target}",
                f"[aria-label*='{target}']",
                f"[title*='{target}']",
                f"[placeholder*='{target}']",
                f"[name*='{target}']"
            ]
        elif selector_type == "id":
            return [f"#{target}", f"[id='{target}']"]
        elif selector_type == "css":
            return [target]
        elif selector_type == "xpath":
            return [f"xpath={target}"]
        elif selector_type == "placeholder":
            return [f"[placeholder*='{target}']", f"[name='{target}']"]
        elif selector_type == "name":
            return [f"[name='{target}']", f"[id='{target}']"]
        else:
            return []
    
    def _get_general_selectors(self, target: str) -> list:
        """Get general selectors for broader element detection."""
        return [
            f"text='{target}'",
            f"[placeholder*='{target}']",
            f"[name='{target}']",
            f"[id='{target}']",
            f"[aria-label*='{target}']",
            f"[title*='{target}']",
            # Common search box selectors
            "input[type='search']",
            "input[name='q']",
            "input[aria-label*='search']",
            "input[placeholder*='search']",
            "textarea[name='q']",
            # Clickable divs and other interactive elements
            f"div[role='search']",
            f"div[role='textbox']",
            f"div[contenteditable='true']",
            f"div[aria-label*='{target}']",
            f"div[title*='{target}']",
            f"div[data-testid*='{target}']",
            f"div[class*='{target}']",
            f"div[class*='search']",
            f"div[class*='input']",
            f"div[class*='textbox']",
            # GitHub-specific selectors
            "div[data-testid='search-input']",
            "div[aria-label='Search GitHub']",
            "div[placeholder*='Search']",
            # Other common patterns
            f"*[role='search']",
            f"*[role='textbox']",
            f"*[contenteditable='true']",
            # Image and logo selectors
            f"img[alt*='{target}']",
            f"img[title*='{target}']",
            f"img[class*='{target}']",
            f"img[src*='{target}']",
            f"*[class*='logo']",
            f"*[class*='brand']",
            f"*[data-testid*='logo']",
            # Google-specific selectors
            "img[alt='Google']",
            "img[src*='googlelogo']",
            "div[class*='logo']",
            "div[id*='logo']"
        ]
    
    def _get_fallback_selectors(self, target: str) -> list:
        """Get fallback selectors for last-resort element detection."""
        return [
            f"*:has-text('{target}')",
            f"*[class*='{target.lower()}']",
            f"*[data-testid*='{target.lower()}']",
            f"*[aria-label*='{target}']"
        ]
    
    def _is_element_visible(self, selector: str, timeout: int = 1000) -> bool:
        """Check if an element is visible with the given selector."""
        try:
            return self.page.locator(selector).first.is_visible(timeout=timeout)
        except:
            return False
