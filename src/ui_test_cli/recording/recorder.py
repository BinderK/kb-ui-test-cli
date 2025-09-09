#!/usr/bin/env python3
"""
Test Recorder
Records UI test actions during execution.
"""

import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from .storage import RecordingStorage


class TestRecorder:
    """Records test actions during execution."""
    
    def __init__(self, test_name: str, browser_type: str = "chromium", headless: bool = False):
        """Initialize the test recorder."""
        self.test_name = test_name
        self.browser_type = browser_type
        self.headless = headless
        self.storage = RecordingStorage()
        
        self.actions: List[Dict[str, Any]] = []
        self.start_time = None
        self.original_steps: List[str] = []
        
    def start_recording(self, original_steps: List[str]):
        """Start recording a test session."""
        self.start_time = time.time()
        self.original_steps = original_steps
        self.actions = []
        print(f"🔴 Started recording: {self.test_name}")
    
    def record_action(self, action_data: Dict[str, Any], exact_selector: Optional[str] = None, success: bool = True):
        """
        Record a single action.
        
        Args:
            action_data: The action data from the parser
            exact_selector: The exact selector that was used
            success: Whether the action succeeded
        """
        if self.start_time is None:
            return  # Not recording
        
        current_time = time.time()
        timestamp = current_time - self.start_time
        
        recorded_action = {
            "id": len(self.actions) + 1,
            "timestamp": round(timestamp, 2),
            "action": action_data.get("action"),
            "target": action_data.get("target"),
            "value": action_data.get("value"),
            "selector_type": action_data.get("selector_type"),
            "exact_selector": exact_selector,
            "success": success
        }
        
        self.actions.append(recorded_action)
        
        status = "✓" if success else "❌"
        print(f"🔴 {status} Recorded action {len(self.actions)}: {action_data.get('action')} - {action_data.get('target')}")
    
    def stop_recording(self) -> str:
        """
        Stop recording and save to file.
        
        Returns:
            The filename where the recording was saved
        """
        if self.start_time is None:
            raise Exception("Not currently recording")
        
        end_time = time.time()
        duration = round(end_time - self.start_time, 2)
        
        recording_data = {
            "metadata": {
                "name": self.test_name,
                "created": datetime.now().isoformat(),
                "duration": duration,
                "browser": self.browser_type,
                "headless": self.headless,
                "original_steps": self.original_steps,
                "action_count": len(self.actions)
            },
            "actions": self.actions
        }
        
        filename = self.storage.save_recording(recording_data)
        
        print(f"🔴 Recording saved: {filename}")
        print(f"🔴 Recorded {len(self.actions)} actions in {duration}s")
        
        self.start_time = None
        return filename
    
    def is_recording(self) -> bool:
        """Check if currently recording."""
        return self.start_time is not None
