"""
UI Test CLI Package
A modular command-line tool for executing UI tests using natural language descriptions.
"""

from .test_parser import TestStepParser
from .element_finder import ElementFinder
from .verification import VerificationManager
from .browser_manager import BrowserManager
from .action_executor import ActionExecutor
from .cli import UITestExecutor

__version__ = "1.0.0"
__author__ = "UI Test CLI Team"

__all__ = [
    "TestStepParser",
    "ElementFinder", 
    "VerificationManager",
    "BrowserManager",
    "ActionExecutor",
    "UITestExecutor"
]
