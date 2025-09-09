#!/usr/bin/env python3
"""
Verification Manager
Handles element verification and page state assertions.
"""

from typing import Optional
from playwright.sync_api import Page
from .element_finder import ElementFinder


class VerificationManager:
    """Manages element verification and page state assertions."""
    
    def __init__(self, page: Page):
        """Initialize with a Playwright page object and element finder."""
        self.page = page
        self.element_finder = ElementFinder(page)
    
    def verify_element(self, target: str, expected_value: str, selector_type: str) -> None:
        """
        Verify that an element exists and optionally has expected content.
        
        Args:
            target: Element identifier
            expected_value: Expected content or state
            selector_type: Type of selector to use
            
        Raises:
            Exception: If verification fails
        """
        try:
            selector = self.element_finder.find_element(target, selector_type)
            element = self.page.locator(selector).first
            
            if not element.is_visible(timeout=2000):
                raise Exception(f"Element '{target}' is not visible")
            
            if expected_value and expected_value.lower() not in ["visible", "present"]:
                # Check if element contains expected text
                actual_text = element.text_content() or ""
                if expected_value.lower() not in actual_text.lower():
                    raise Exception(f"Expected '{expected_value}' but found '{actual_text}' in {target}")
                print(f"✓ Verified '{target}' contains '{expected_value}'")
            else:
                print(f"✓ Verified '{target}' is present and visible")
                
        except Exception as e:
            raise Exception(f"Verification failed for '{target}': {str(e)}")
    
    def assert_condition(self, condition: str, expected_value: str, selector_type: str) -> None:
        """
        Assert various conditions about the page state.
        
        Args:
            condition: Type of condition to assert
            expected_value: Expected value for the condition
            selector_type: Type of selector to use for element-based assertions
            
        Raises:
            Exception: If assertion fails
        """
        try:
            if condition.lower() == "url_contains":
                self._assert_url_contains(expected_value)
            elif condition.lower() == "title_contains":
                self._assert_title_contains(expected_value)
            elif condition.lower() == "element_visible":
                self._assert_element_visible(expected_value, selector_type)
            elif condition.lower() == "element_not_visible":
                self._assert_element_not_visible(expected_value, selector_type)
            elif condition.lower() == "text_present":
                self._assert_text_present(expected_value)
            elif condition.lower() == "text_not_present":
                self._assert_text_not_present(expected_value)
            else:
                raise Exception(f"Unknown assertion condition: {condition}")
                
        except Exception as e:
            raise Exception(f"Assertion failed: {str(e)}")
    
    def _assert_url_contains(self, expected_value: str) -> None:
        """Assert that the current URL contains the expected value."""
        current_url = self.page.url
        if expected_value.lower() not in current_url.lower():
            raise Exception(f"URL does not contain '{expected_value}'. Current URL: {current_url}")
        print(f"✓ Verified URL contains '{expected_value}'")
    
    def _assert_title_contains(self, expected_value: str) -> None:
        """Assert that the page title contains the expected value."""
        title = self.page.title()
        if expected_value.lower() not in title.lower():
            raise Exception(f"Title does not contain '{expected_value}'. Current title: {title}")
        print(f"✓ Verified title contains '{expected_value}'")
    
    def _assert_element_visible(self, expected_value: str, selector_type: str) -> None:
        """Assert that an element is visible."""
        selector = self.element_finder.find_element(expected_value, selector_type)
        element = self.page.locator(selector).first
        if not element.is_visible(timeout=2000):
            raise Exception(f"Element '{expected_value}' is not visible")
        print(f"✓ Verified '{expected_value}' is visible")
    
    def _assert_element_not_visible(self, expected_value: str, selector_type: str) -> None:
        """Assert that an element is not visible."""
        selector = self.element_finder.find_element(expected_value, selector_type)
        element = self.page.locator(selector).first
        if element.is_visible(timeout=1000):
            raise Exception(f"Element '{expected_value}' is still visible (should be hidden)")
        print(f"✓ Verified '{expected_value}' is not visible")
    
    def _assert_text_present(self, expected_value: str) -> None:
        """Assert that text is present on the page."""
        page_text = self.page.text_content()
        if expected_value.lower() not in page_text.lower():
            raise Exception(f"Text '{expected_value}' not found on page")
        print(f"✓ Verified text '{expected_value}' is present on page")
    
    def _assert_text_not_present(self, expected_value: str) -> None:
        """Assert that text is not present on the page."""
        page_text = self.page.text_content()
        if expected_value.lower() in page_text.lower():
            raise Exception(f"Text '{expected_value}' is still present on page (should be absent)")
        print(f"✓ Verified text '{expected_value}' is not present on page")
    
    def handle_captcha(self) -> None:
        """
        Handle CAPTCHA if present by waiting for user interaction.
        """
        captcha_selectors = [
            "iframe[src*='recaptcha']",
            "div[class*='recaptcha']",
            "div[class*='captcha']",
            "iframe[title*='reCAPTCHA']",
            "div[id*='recaptcha']",
            "div[class*='g-recaptcha']"
        ]
        
        captcha_found = False
        for selector in captcha_selectors:
            try:
                if self.page.locator(selector).first.is_visible(timeout=2000):
                    captcha_found = True
                    break
            except:
                continue
        
        if captcha_found:
            print("⚠️  CAPTCHA detected! Please solve it manually in the browser.")
            print("   The test will continue after you complete the CAPTCHA...")
            # Wait for user to solve CAPTCHA
            self.page.wait_for_timeout(30000)  # Wait up to 30 seconds
        else:
            print("✓ No CAPTCHA detected")
