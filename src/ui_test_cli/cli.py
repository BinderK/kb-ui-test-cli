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
from .recording import TestRecorder, RecordingLoader

# Load environment variables
load_dotenv()


class UITestExecutor:
    """Main orchestrator for UI test execution."""
    
    def __init__(self, openai_api_key: str):
        """Initialize the UI Test Executor with OpenAI API key."""
        self.test_parser = TestStepParser(openai_api_key)
        self.browser_manager = BrowserManager()
        self.action_executor = None
        
    def execute_test_steps(self, steps: List[str], keep_open: bool = False, record: bool = False) -> None:
        """
        Execute a list of test steps.
        
        Args:
            steps: List of natural language test steps
            keep_open: Whether to keep browser open after completion
            record: Whether to record the test execution
        """
        self.browser_manager.start_browser(headless=False)
        
        # Initialize recorder if recording
        recorder = None
        if record:
            test_name = f"test_{int(time.time())}"
            recorder = TestRecorder(test_name, "chromium", False)
            recorder.start_recording(steps)
        
        self.action_executor = ActionExecutor(self.browser_manager.get_page(), recorder)
        
        try:
            for i, step in enumerate(steps, 1):
                print(f"\n--- Step {i}: {step} ---")
                action_data = self.test_parser.parse_test_step(step)
                self.action_executor.execute_action(action_data)
                
        except Exception as e:
            print(f"\n❌ Test failed at step {i}: {str(e)}")
            raise
        finally:
            if record and recorder:
                try:
                    filename = recorder.stop_recording()
                    print(f"\n🔴 Recording saved: {filename}")
                except Exception as e:
                    print(f"\n⚠️  Failed to save recording: {str(e)}")
            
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
    
    def execute_recorded_test(self, recording_file: str, keep_open: bool = False) -> None:
        """
        Execute a recorded test.
        
        Args:
            recording_file: Path to the recording file
            keep_open: Whether to keep browser open after completion
        """
        loader = RecordingLoader()
        
        try:
            recording_data = loader.load_recording(recording_file)
        except FileNotFoundError:
            print(f"❌ Recording file not found: {recording_file}")
            return
        except Exception as e:
            print(f"❌ Failed to load recording: {str(e)}")
            return
        
        metadata = recording_data.get("metadata", {})
        actions = recording_data.get("actions", [])
        
        print(f"🔄 Replaying: {metadata.get('name', 'Unnamed Test')}")
        print(f"📅 Created: {metadata.get('created', 'Unknown')}")
        print(f"⏱️  Duration: {metadata.get('duration', 0)}s")
        print(f"🎬 Actions: {len(actions)}")
        
        self.browser_manager.start_browser(headless=False)
        self.action_executor = ActionExecutor(self.browser_manager.get_page())
        
        try:
            for i, action in enumerate(actions, 1):
                print(f"\n--- Step {i}: {action.get('action')} - {action.get('target')} ---")
                self.action_executor.execute_recorded_action(action)
                
        except Exception as e:
            print(f"\n❌ Replay failed at step {i}: {str(e)}")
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


@click.group()
def cli():
    """UI Test CLI Tool - Execute UI tests using natural language descriptions."""
    pass

@cli.command()
@click.argument('test_file', type=click.Path(exists=True))
@click.option('--headless', is_flag=True, help='Run browser in headless mode')
@click.option('--keep-open', is_flag=True, help='Keep browser open after test completion for inspection')
@click.option('--record', is_flag=True, help='Record the test execution for later replay')
def run(test_file: str, headless: bool, keep_open: bool, record: bool):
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
        if record:
            click.echo(f"🔴 Recording UI tests from {test_file}")
        else:
            click.echo(f"🚀 Starting UI tests from {test_file}")
        click.echo(f"📋 Found {len(steps)} test steps")
        executor.execute_test_steps(steps, keep_open=keep_open, record=record)
        if not keep_open:
            click.echo("\n✅ All tests completed successfully!")
        else:
            click.echo("\n✅ All tests completed successfully! Browser kept open for inspection.")
        
    except Exception as e:
        click.echo(f"\n❌ Test execution failed: {str(e)}")
        sys.exit(1)

@cli.command()
@click.argument('recording_file')
@click.option('--keep-open', is_flag=True, help='Keep browser open after test completion for inspection')
def replay(recording_file: str, keep_open: bool):
    """
    Replay a recorded test.
    
    RECORDING_FILE should be a JSON file created by the --record option.
    """
    # Check for OpenAI API key (needed for UITestExecutor initialization)
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        click.echo("❌ Error: OPENAI_API_KEY environment variable not set")
        click.echo("Please set your OpenAI API key in a .env file or environment variable")
        sys.exit(1)
    
    # Execute recorded test
    executor = UITestExecutor(api_key)
    
    try:
        executor.execute_recorded_test(recording_file, keep_open=keep_open)
        if not keep_open:
            click.echo("\n✅ Replay completed successfully!")
        else:
            click.echo("\n✅ Replay completed successfully! Browser kept open for inspection.")
        
    except Exception as e:
        click.echo(f"\n❌ Replay failed: {str(e)}")
        sys.exit(1)

@cli.command()
def list_recordings():
    """List all available recordings."""
    loader = RecordingLoader()
    
    try:
        recordings_list = loader.format_recording_list()
        click.echo(recordings_list)
    except Exception as e:
        click.echo(f"❌ Failed to list recordings: {str(e)}")
        sys.exit(1)

# Backward compatibility
def run_tests(test_file: str, headless: bool, keep_open: bool):
    """Backward compatibility function."""
    run.callback(test_file, headless, keep_open, False)


if __name__ == '__main__':
    cli()