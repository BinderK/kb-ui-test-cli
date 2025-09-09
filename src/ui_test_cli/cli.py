#!/usr/bin/env python3
"""
UI Test CLI Tool
A command-line tool for executing UI tests using natural language descriptions.
Uses OpenAI API for parsing test steps and Playwright for browser automation.
"""

import os
import sys
import time
import click
from typing import List
from dotenv import load_dotenv

from .test_parser import TestStepParser
from .browser_manager import BrowserManager
from .action_executor import ActionExecutor

# Load environment variables
load_dotenv()


class UITestExecutor:
    """Main orchestrator for UI test execution."""
    
    def __init__(self, openai_api_key: str):
        """Initialize the UI Test Executor with OpenAI API key."""
        self.test_parser = TestStepParser(openai_api_key)
        self.browser_manager = BrowserManager()
        self.action_executor = None
        
    def execute_test_steps(self, steps: List[str], keep_open: bool = False) -> None:
        """
        Execute a list of test steps.
        
        Args:
            steps: List of natural language test steps
            keep_open: Whether to keep browser open after completion
        """
        self.browser_manager.start_browser(headless=False)
        self.action_executor = ActionExecutor(self.browser_manager.get_page())
        
        try:
            for i, step in enumerate(steps, 1):
                print(f"\n--- Step {i}: {step} ---")
                action_data = self.test_parser.parse_test_step(step)
                self.action_executor.execute_action(action_data)
                
        except Exception as e:
            print(f"\n❌ Test failed at step {i}: {str(e)}")
            raise
        finally:
            if keep_open:
                self.browser_manager.keep_browser_open()
                try:
                    # Keep the script running until user presses Ctrl+C
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    print("\nClosing browser...")
                    self.browser_manager.close_browser()
            else:
                self.browser_manager.close_browser()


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