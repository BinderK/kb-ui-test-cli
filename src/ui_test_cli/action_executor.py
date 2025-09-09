#!/usr/bin/env python3
"""
Action Executor
Handles execution of parsed test actions on the browser page.
"""

import re
from typing import Dict, Any
from playwright.sync_api import Page
from .element_finder import ElementFinder
from .verification import VerificationManager


class ActionExecutor:
    """Executes parsed test actions on the browser page."""
    
    def __init__(self, page: Page):
        """Initialize with a Playwright page object."""
        self.page = page
        self.element_finder = ElementFinder(page)
        self.verification_manager = VerificationManager(page)
    
    def execute_action(self, action_data: Dict[str, Any]) -> None:
        """
        Execute a parsed action on the browser page.
        
        Args:
            action_data: Dictionary containing action, target, value, and selector_type
            
        Raises:
            Exception: If action execution fails
        """
        action = action_data.get("action")
        target = action_data.get("target")
        value = action_data.get("value")
        selector_type = action_data.get("selector_type")
        
        if action == "navigate":
            self._execute_navigate(target)
        elif action == "click":
            self._execute_click(target, selector_type)
        elif action == "type":
            self._execute_type(target, value, selector_type)
        elif action == "select":
            self._execute_select(target, value, selector_type)
        elif action == "check":
            self._execute_check(target, selector_type)
        elif action == "uncheck":
            self._execute_uncheck(target, selector_type)
        elif action == "wait":
            self._execute_wait(value)
        elif action == "press_enter":
            self._execute_press_enter(target, selector_type)
        elif action == "verify":
            self._execute_verify(target, value, selector_type)
        elif action == "assert":
            self._execute_assert(target, value, selector_type)
        elif action == "handle_captcha":
            self._execute_handle_captcha()
        else:
            raise Exception(f"Unknown action: {action}")
    
    def _execute_navigate(self, target: str) -> None:
        """Execute navigate action."""
        url = target if target.startswith(("http://", "https://")) else f"https://{target}"
        self.page.goto(url)
        print(f"✓ Navigated to {url}")
    
    def _execute_click(self, target: str, selector_type: str) -> None:
        """Execute click action."""
        selector = self.element_finder.find_element(target, selector_type)
        self.page.locator(selector).first.click()
        print(f"✓ Clicked on {target}")
    
    def _execute_type(self, target: str, value: str, selector_type: str) -> None:
        """Execute type action."""
        selector = self.element_finder.find_element(target, selector_type)
        element = self.page.locator(selector).first
        
        # Check if it's a contenteditable div or regular input
        if element.get_attribute("contenteditable") == "true":
            element.click()  # Focus the element first
            element.fill(str(value) if value else "")
        else:
            # Try to click first to open any search dialogs or focus the element
            try:
                element.click()
                # Wait a moment for any dialogs to open
                self.page.wait_for_timeout(500)
            except:
                pass
            
            # Now try to find the actual input field that might have appeared
            input_selectors = [
                "input[type='search']",
                "input[type='text']",
                "input[placeholder*='Search']",
                "input[aria-label*='Search']",
                "input[name='q']",
                "input[class*='search']",
                "input[class*='input']",
                "textarea[placeholder*='Search']",
                "div[contenteditable='true']"
            ]
            
            input_found = False
            for input_selector in input_selectors:
                try:
                    input_element = self.page.locator(input_selector).first
                    if input_element.is_visible(timeout=1000):
                        input_element.fill(str(value) if value else "")
                        input_found = True
                        break
                except:
                    continue
            
            if not input_found:
                # Fallback to original element
                element.fill(str(value) if value else "")
        
        print(f"✓ Typed '{value}' into {target}")
    
    def _execute_select(self, target: str, value: str, selector_type: str) -> None:
        """Execute select action."""
        selector = self.element_finder.find_element(target, selector_type)
        self.page.locator(selector).first.select_option(value)
        print(f"✓ Selected '{value}' from {target}")
    
    def _execute_check(self, target: str, selector_type: str) -> None:
        """Execute check action."""
        selector = self.element_finder.find_element(target, selector_type)
        self.page.locator(selector).first.check()
        print(f"✓ Checked {target}")
    
    def _execute_uncheck(self, target: str, selector_type: str) -> None:
        """Execute uncheck action."""
        selector = self.element_finder.find_element(target, selector_type)
        self.page.locator(selector).first.uncheck()
        print(f"✓ Unchecked {target}")
    
    def _execute_wait(self, value: str) -> None:
        """Execute wait action."""
        # Extract number from value (e.g., "2 seconds" -> 2)
        wait_time = 2  # default
        if value:
            try:
                numbers = re.findall(r'\d+', str(value))
                if numbers:
                    wait_time = int(numbers[0])
            except:
                wait_time = 2
        
        self.page.wait_for_timeout(wait_time * 1000)
        print(f"✓ Waited {wait_time} seconds")
    
    def _execute_press_enter(self, target: str, selector_type: str) -> None:
        """Execute press enter action."""
        selector = self.element_finder.find_element(target, selector_type)
        self.page.locator(selector).first.press("Enter")
        print(f"✓ Pressed Enter on {target}")
    
    def _execute_verify(self, target: str, value: str, selector_type: str) -> None:
        """Execute verify action."""
        self.verification_manager.verify_element(target, value, selector_type)
    
    def _execute_assert(self, target: str, value: str, selector_type: str) -> None:
        """Execute assert action."""
        self.verification_manager.assert_condition(target, value, selector_type)
    
    def _execute_handle_captcha(self) -> None:
        """Execute handle captcha action."""
        self.verification_manager.handle_captcha()
        print(f"✓ Handled CAPTCHA if present")
