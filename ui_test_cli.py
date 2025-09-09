#!/usr/bin/env python3
"""
UI Test CLI Tool
A command-line tool for executing UI tests using natural language descriptions.
Uses OpenAI API for parsing test steps and Playwright for browser automation.
"""

import os
import sys
import json
import click
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, Browser, Page, TimeoutError as PlaywrightTimeoutError
from openai import OpenAI

# Load environment variables
load_dotenv()

class UITestExecutor:
    def __init__(self, openai_api_key: str):
        """Initialize the UI Test Executor with OpenAI API key."""
        self.client = OpenAI(api_key=openai_api_key)
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        
    def parse_test_step(self, step: str) -> Dict[str, Any]:
        """
        Parse a natural language test step into structured action data using OpenAI.
        """
        prompt = f"""
        Parse this UI test step into a structured JSON format:
        "{step}"
        
        Return a JSON object with these fields:
        - action: one of ["navigate", "click", "type", "select", "check", "uncheck", "wait", "press_enter", "verify", "assert", "handle_captcha"]
        - target: the element to interact with (text, id, or description)
        - value: the value to type, select, or verify (for type/select/verify actions)
        - selector_type: one of ["text", "id", "css", "xpath", "placeholder", "name"]
        
        Examples:
        - "Open up www.testlogin.com" -> {{"action": "navigate", "target": "www.testlogin.com", "value": null, "selector_type": "url"}}
        - "Enter testuser as a username" -> {{"action": "type", "target": "username", "value": "testuser", "selector_type": "placeholder"}}
        - "Click the login button" -> {{"action": "click", "target": "login button", "value": null, "selector_type": "text"}}
        - "Press Enter to search" -> {{"action": "press_enter", "target": "search input", "value": null, "selector_type": "text"}}
        - "Select option from dropdown" -> {{"action": "select", "target": "dropdown", "value": "option", "selector_type": "text"}}
        - "Verify the welcome message is visible" -> {{"action": "verify", "target": "welcome message", "value": null, "selector_type": "text"}}
        - "Verify the page title contains Dashboard" -> {{"action": "assert", "target": "title_contains", "value": "Dashboard", "selector_type": "text"}}
        - "Assert the URL contains /dashboard" -> {{"action": "assert", "target": "url_contains", "value": "/dashboard", "selector_type": "text"}}
        - "Assert text present Playwright" -> {{"action": "assert", "target": "text_present", "value": "Playwright", "selector_type": "text"}}
        - "Assert element visible search results" -> {{"action": "assert", "target": "element_visible", "value": "search results", "selector_type": "text"}}
        - "Handle CAPTCHA if present" -> {{"action": "handle_captcha", "target": null, "value": null, "selector_type": "text"}}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=200
            )
            
            content = response.choices[0].message.content.strip()
            # Extract JSON from the response
            if content.startswith('```json'):
                content = content[7:-3]
            elif content.startswith('```'):
                content = content[3:-3]
            
            return json.loads(content)
        except Exception as e:
            raise Exception(f"Failed to parse test step '{step}': {str(e)}")
    
    def find_element(self, target: str, selector_type: str) -> str:
        """
        Find an element using various selector strategies.
        """
        selectors = []
        
        if selector_type == "text":
            # Try multiple text-based selectors
            selectors = [
                f"text='{target}'",
                f"text={target}",
                f"[aria-label*='{target}']",
                f"[title*='{target}']",
                f"[placeholder*='{target}']",
                f"[name*='{target}']"
            ]
        elif selector_type == "id":
            selectors = [f"#{target}", f"[id='{target}']"]
        elif selector_type == "css":
            selectors = [target]
        elif selector_type == "xpath":
            selectors = [f"xpath={target}"]
        elif selector_type == "placeholder":
            selectors = [f"[placeholder*='{target}']", f"[name='{target}']"]
        elif selector_type == "name":
            selectors = [f"[name='{target}']", f"[id='{target}']"]
        
        for selector in selectors:
            try:
                if self.page.locator(selector).first.is_visible(timeout=1000):
                    return selector
            except:
                continue
        
        # If no specific selector worked, try a general approach
        general_selectors = [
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
        
        for selector in general_selectors:
            try:
                if self.page.locator(selector).first.is_visible(timeout=1000):
                    return selector
            except:
                continue
        
        # Last resort: try to find any clickable element that might contain the target text
        try:
            # Look for any element that contains the target text and is clickable
            clickable_elements = [
                f"*:has-text('{target}')",
                f"*[class*='{target.lower()}']",
                f"*[data-testid*='{target.lower()}']",
                f"*[aria-label*='{target}']"
            ]
            
            for selector in clickable_elements:
                try:
                    if self.page.locator(selector).first.is_visible(timeout=500):
                        return selector
                except:
                    continue
        except:
            pass
        
        raise Exception(f"Could not find element: {target}")
    
    def verify_element(self, target: str, expected_value: str, selector_type: str) -> None:
        """
        Verify that an element exists and optionally has expected content.
        """
        try:
            selector = self.find_element(target, selector_type)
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
        """
        try:
            if condition.lower() == "url_contains":
                current_url = self.page.url
                if expected_value.lower() not in current_url.lower():
                    raise Exception(f"URL does not contain '{expected_value}'. Current URL: {current_url}")
                print(f"✓ Verified URL contains '{expected_value}'")
                
            elif condition.lower() == "title_contains":
                title = self.page.title()
                if expected_value.lower() not in title.lower():
                    raise Exception(f"Title does not contain '{expected_value}'. Current title: {title}")
                print(f"✓ Verified title contains '{expected_value}'")
                
            elif condition.lower() == "element_visible":
                selector = self.find_element(expected_value, selector_type)
                element = self.page.locator(selector).first
                if not element.is_visible(timeout=2000):
                    raise Exception(f"Element '{expected_value}' is not visible")
                print(f"✓ Verified '{expected_value}' is visible")
                
            elif condition.lower() == "element_not_visible":
                selector = self.find_element(expected_value, selector_type)
                element = self.page.locator(selector).first
                if element.is_visible(timeout=1000):
                    raise Exception(f"Element '{expected_value}' is still visible (should be hidden)")
                print(f"✓ Verified '{expected_value}' is not visible")
                
            elif condition.lower() == "text_present":
                page_text = self.page.text_content()
                if expected_value.lower() not in page_text.lower():
                    raise Exception(f"Text '{expected_value}' not found on page")
                print(f"✓ Verified text '{expected_value}' is present on page")
                
            elif condition.lower() == "text_not_present":
                page_text = self.page.text_content()
                if expected_value.lower() in page_text.lower():
                    raise Exception(f"Text '{expected_value}' is still present on page (should be absent)")
                print(f"✓ Verified text '{expected_value}' is not present on page")
                
            else:
                raise Exception(f"Unknown assertion condition: {condition}")
                
        except Exception as e:
            raise Exception(f"Assertion failed: {str(e)}")
    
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
    
    def execute_action(self, action_data: Dict[str, Any]) -> None:
        """
        Execute a parsed action on the browser page.
        """
        action = action_data.get("action")
        target = action_data.get("target")
        value = action_data.get("value")
        selector_type = action_data.get("selector_type")
        
        if action == "navigate":
            url = target if target.startswith(("http://", "https://")) else f"https://{target}"
            self.page.goto(url)
            print(f"✓ Navigated to {url}")
            
        elif action == "click":
            selector = self.find_element(target, selector_type)
            self.page.locator(selector).first.click()
            print(f"✓ Clicked on {target}")
            
        elif action == "type":
            selector = self.find_element(target, selector_type)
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
            
        elif action == "select":
            selector = self.find_element(target, selector_type)
            self.page.locator(selector).first.select_option(value)
            print(f"✓ Selected '{value}' from {target}")
            
        elif action == "check":
            selector = self.find_element(target, selector_type)
            self.page.locator(selector).first.check()
            print(f"✓ Checked {target}")
            
        elif action == "uncheck":
            selector = self.find_element(target, selector_type)
            self.page.locator(selector).first.uncheck()
            print(f"✓ Unchecked {target}")
            
        elif action == "wait":
            # Extract number from value (e.g., "2 seconds" -> 2)
            wait_time = 2  # default
            if value:
                try:
                    import re
                    numbers = re.findall(r'\d+', str(value))
                    if numbers:
                        wait_time = int(numbers[0])
                except:
                    wait_time = 2
            
            self.page.wait_for_timeout(wait_time * 1000)
            print(f"✓ Waited {wait_time} seconds")
            
        elif action == "handle_captcha":
            self.handle_captcha()
            print(f"✓ Handled CAPTCHA if present")
            
        elif action == "press_enter":
            selector = self.find_element(target, selector_type)
            self.page.locator(selector).first.press("Enter")
            print(f"✓ Pressed Enter on {target}")
            
        elif action == "verify":
            self.verify_element(target, value, selector_type)
            
        elif action == "assert":
            self.assert_condition(target, value, selector_type)
            
        else:
            raise Exception(f"Unknown action: {action}")
    
    def start_browser(self, headless: bool = False) -> None:
        """Start the browser and create a new page."""
        playwright = sync_playwright().start()
        self.browser = playwright.chromium.launch(headless=headless)
        self.page = self.browser.new_page()
        print("✓ Browser started")
    
    def close_browser(self) -> None:
        """Close the browser."""
        if self.browser:
            self.browser.close()
            print("✓ Browser closed")
    
    def keep_browser_open(self) -> None:
        """Keep browser open for inspection."""
        if self.browser:
            print("✓ Browser kept open for inspection")
            print("Press Ctrl+C to close the browser when done")
    
    def execute_test_steps(self, steps: List[str], keep_open: bool = False) -> None:
        """
        Execute a list of test steps.
        """
        self.start_browser(headless=False)
        
        try:
            for i, step in enumerate(steps, 1):
                print(f"\n--- Step {i}: {step} ---")
                action_data = self.parse_test_step(step)
                self.execute_action(action_data)
                
        except Exception as e:
            print(f"\n❌ Test failed at step {i}: {str(e)}")
            raise
        finally:
            if keep_open:
                self.keep_browser_open()
                try:
                    # Keep the script running until user presses Ctrl+C
                    import time
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    print("\nClosing browser...")
                    try:
                        self.close_browser()
                    except:
                        pass  # Ignore connection errors when closing
            else:
                self.close_browser()            

@click.command()
@click.argument('test_file', type=click.Path(exists=True))
@click.option('--headless', is_flag=True, help='Run browser in headless mode')
@click.option('--keep-open', is_flag=True, help='Keep browser open after test completion for inspection')
def run_tests(test_file: str, headless: bool, keep_open: bool):
    """
    Run UI tests from a text file.
    
    Each line in the test file should contain a natural language test step.
    """
    # Check for OpenAI API key
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        click.echo("❌ Error: OPENAI_API_KEY environment variable not set")
        click.echo("Please set your OpenAI API key in a .env file or environment variable")
        sys.exit(1)
    
    # Read test steps from file
    try:
        with open(test_file, 'r') as f:
            steps = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    except Exception as e:
        click.echo(f"❌ Error reading test file: {str(e)}")
        sys.exit(1)
    
    if not steps:
        click.echo("❌ No test steps found in file")
        sys.exit(1)
    
    # Execute tests
    executor = UITestExecutor(api_key)
    
    try:
        click.echo(f"🚀 Starting UI tests from {test_file}")
        click.echo(f"📋 Found {len(steps)} test steps")
        executor.execute_test_steps(steps, keep_open=keep_open)
        if not keep_open:
            click.echo("\n✅ All tests completed successfully!")
        else:
            click.echo("\n✅ All tests completed successfully! Browser kept open for inspection.")
        
    except Exception as e:
        click.echo(f"\n❌ Test execution failed: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    run_tests()
