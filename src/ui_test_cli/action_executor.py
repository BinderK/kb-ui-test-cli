#!/usr/bin/env python3
"""
Action Executor
Handles execution of parsed test actions on the browser page.
"""

import re
import time
from typing import Dict, Any, Optional
from playwright.sync_api import Page
from .element_finder import ElementFinder
from .verification import VerificationManager


class ActionExecutor:
    """Executes parsed test actions on the browser page."""
    
    def __init__(self, page: Page, recorder=None):
        """Initialize with a Playwright page object and optional recorder."""
        self.page = page
        self.element_finder = ElementFinder(page)
        self.verification_manager = VerificationManager(page)
        self.recorder = recorder
    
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
        
        success = True
        exact_selector = None
        
        try:
            if action == "navigate":
                self._execute_navigate(target)
            elif action == "click":
                exact_selector = self._execute_click(target, selector_type)
            elif action == "type":
                exact_selector = self._execute_type(target, value, selector_type)
            elif action == "select":
                exact_selector = self._execute_select(target, value, selector_type)
            elif action == "check":
                exact_selector = self._execute_check(target, selector_type)
            elif action == "uncheck":
                exact_selector = self._execute_uncheck(target, selector_type)
            elif action == "wait":
                self._execute_wait(value)
            elif action == "press_enter":
                exact_selector = self._execute_press_enter(target, selector_type)
            elif action == "verify":
                self._execute_verify(target, value, selector_type)
            elif action == "assert":
                self._execute_assert(target, value, selector_type)
            elif action == "handle_captcha":
                self._execute_handle_captcha()
            else:
                raise Exception(f"Unknown action: {action}")
        except Exception as e:
            success = False
            raise
        finally:
            # Record the action if recorder is available
            if self.recorder and self.recorder.is_recording():
                self.recorder.record_action(action_data, exact_selector, success)
    
    def execute_recorded_action(self, recorded_action: Dict[str, Any]) -> None:
        """
        Execute a recorded action using the exact selector.
        
        Args:
            recorded_action: Dictionary containing recorded action data
            
        Raises:
            Exception: If action execution fails
        """
        action = recorded_action.get("action")
        target = recorded_action.get("target")
        value = recorded_action.get("value")
        exact_selector = recorded_action.get("exact_selector")
        
        if action == "navigate":
            self._execute_navigate(target)
        elif action == "click":
            self._execute_click_with_selector(target, exact_selector)
        elif action == "type":
            self._execute_type_with_selector(target, value, exact_selector)
        elif action == "select":
            self._execute_select_with_selector(target, value, exact_selector)
        elif action == "check":
            self._execute_check_with_selector(target, exact_selector)
        elif action == "uncheck":
            self._execute_uncheck_with_selector(target, exact_selector)
        elif action == "wait":
            self._execute_wait(value)
        elif action == "press_enter":
            self._execute_press_enter_with_selector(target, exact_selector)
        elif action == "verify":
            self._execute_verify(target, value, "exact")
        elif action == "assert":
            self._execute_assert(target, value, "exact")
        elif action == "handle_captcha":
            self._execute_handle_captcha()
        else:
            raise Exception(f"Unknown action: {action}")
    
    def _execute_navigate(self, target: str) -> None:
        """Execute navigate action."""
        url = target if target.startswith(("http://", "https://")) else f"https://{target}"
        self.page.goto(url)
        print(f"✓ Navigated to {url}")
    
    def _execute_click(self, target: str, selector_type: str) -> str:
        """Execute click action and return the exact selector used."""
        selector = self.element_finder.find_element(target, selector_type)
        self.page.locator(selector).first.click()
        print(f"✓ Clicked on {target}")
        return selector
    
    def _execute_click_with_selector(self, target: str, exact_selector: str) -> None:
        """Execute click action using exact selector."""
        if exact_selector:
            self.page.locator(exact_selector).first.click()
            print(f"✓ Clicked on {target} (using exact selector)")
        else:
            # Fallback to element finding
            selector = self.element_finder.find_element(target, "text")
            self.page.locator(selector).first.click()
            print(f"✓ Clicked on {target} (fallback)")
    
    def _execute_type(self, target: str, value: str, selector_type: str) -> str:
        """Execute type action and return the exact selector used."""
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
                        selector = input_selector  # Use the found input selector
                        break
                except:
                    continue
            
            if not input_found:
                # Fallback to original element
                element.fill(str(value) if value else "")
        
        print(f"✓ Typed '{value}' into {target}")
        return selector
    
    def _execute_type_with_selector(self, target: str, value: str, exact_selector: str) -> None:
        """Execute type action using exact selector."""
        if exact_selector:
            element = self.page.locator(exact_selector).first
            element.fill(str(value) if value else "")
            print(f"✓ Typed '{value}' into {target} (using exact selector)")
        else:
            # Fallback to element finding
            selector = self.element_finder.find_element(target, "text")
            element = self.page.locator(selector).first
            element.fill(str(value) if value else "")
            print(f"✓ Typed '{value}' into {target} (fallback)")
    
    def _execute_select(self, target: str, value: str, selector_type: str) -> str:
        """Execute select action and return the exact selector used."""
        selector = self.element_finder.find_element(target, selector_type)
        self.page.locator(selector).first.select_option(value)
        print(f"✓ Selected '{value}' from {target}")
        return selector
    
    def _execute_select_with_selector(self, target: str, value: str, exact_selector: str) -> None:
        """Execute select action using exact selector."""
        if exact_selector:
            self.page.locator(exact_selector).first.select_option(value)
            print(f"✓ Selected '{value}' from {target} (using exact selector)")
        else:
            selector = self.element_finder.find_element(target, "text")
            self.page.locator(selector).first.select_option(value)
            print(f"✓ Selected '{value}' from {target} (fallback)")
    
    def _execute_check(self, target: str, selector_type: str) -> str:
        """Execute check action and return the exact selector used."""
        selector = self.element_finder.find_element(target, selector_type)
        self.page.locator(selector).first.check()
        print(f"✓ Checked {target}")
        return selector
    
    def _execute_check_with_selector(self, target: str, exact_selector: str) -> None:
        """Execute check action using exact selector."""
        if exact_selector:
            self.page.locator(exact_selector).first.check()
            print(f"✓ Checked {target} (using exact selector)")
        else:
            selector = self.element_finder.find_element(target, "text")
            self.page.locator(selector).first.check()
            print(f"✓ Checked {target} (fallback)")
    
    def _execute_uncheck(self, target: str, selector_type: str) -> str:
        """Execute uncheck action and return the exact selector used."""
        selector = self.element_finder.find_element(target, selector_type)
        self.page.locator(selector).first.uncheck()
        print(f"✓ Unchecked {target}")
        return selector
    
    def _execute_uncheck_with_selector(self, target: str, exact_selector: str) -> None:
        """Execute uncheck action using exact selector."""
        if exact_selector:
            self.page.locator(exact_selector).first.uncheck()
            print(f"✓ Unchecked {target} (using exact selector)")
        else:
            selector = self.element_finder.find_element(target, "text")
            self.page.locator(selector).first.uncheck()
            print(f"✓ Unchecked {target} (fallback)")
    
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
    
    def _execute_press_enter(self, target: str, selector_type: str) -> str:
        """Execute press enter action and return the exact selector used."""
        selector = self.element_finder.find_element(target, selector_type)
        self.page.locator(selector).first.press("Enter")
        print(f"✓ Pressed Enter on {target}")
        return selector
    
    def _execute_press_enter_with_selector(self, target: str, exact_selector: str) -> None:
        """Execute press enter action using exact selector."""
        if exact_selector:
            self.page.locator(exact_selector).first.press("Enter")
            print(f"✓ Pressed Enter on {target} (using exact selector)")
        else:
            selector = self.element_finder.find_element(target, "text")
            self.page.locator(selector).first.press("Enter")
            print(f"✓ Pressed Enter on {target} (fallback)")
    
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
