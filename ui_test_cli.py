#!/usr/bin/env python3
"""
UI Test CLI Tool - Main Entry Point
A command-line tool for executing UI tests using natural language descriptions.
"""

import sys
import os

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import and run the CLI
from ui_test_cli.cli import run_tests

if __name__ == '__main__':
    run_tests()