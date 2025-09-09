#!/usr/bin/env python3
"""
Test Step Parser
Handles parsing natural language test steps into structured actions using OpenAI API.
"""

import json
from typing import Dict, Any
from openai import OpenAI


class TestStepParser:
    """Parses natural language test steps into structured action data using OpenAI."""
    
    def __init__(self, openai_api_key: str):
        """Initialize the parser with OpenAI API key."""
        self.client = OpenAI(api_key=openai_api_key)
    
    def parse_test_step(self, step: str) -> Dict[str, Any]:
        """
        Parse a natural language test step into structured action data using OpenAI.
        
        Args:
            step: Natural language description of the test step
            
        Returns:
            Dictionary containing action, target, value, and selector_type
            
        Raises:
            Exception: If parsing fails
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
