#!/usr/bin/env python3
"""
Recording Loader
Loads and manages recorded test actions for replay.
"""

from typing import Dict, List, Any, Optional
from .storage import RecordingStorage


class RecordingLoader:
    """Loads and manages recorded test actions."""
    
    def __init__(self):
        """Initialize the recording loader."""
        self.storage = RecordingStorage()
    
    def load_recording(self, filename: str) -> Dict[str, Any]:
        """
        Load a recording from file.
        
        Args:
            filename: The filename to load
            
        Returns:
            The recording data
        """
        # Handle both relative and absolute paths
        if not filename.startswith('/') and not filename.startswith('recordings/'):
            filename = f"recordings/{filename}"
        
        # Extract just the filename for storage lookup
        import os
        actual_filename = os.path.basename(filename)
        return self.storage.load_recording(actual_filename)
    
    def list_recordings(self) -> List[Dict[str, Any]]:
        """
        List all available recordings.
        
        Returns:
            List of recording metadata
        """
        return self.storage.list_recordings()
    
    def get_recording_info(self, filename: str) -> Optional[Dict[str, Any]]:
        """
        Get metadata for a specific recording.
        
        Args:
            filename: The filename to get info for
            
        Returns:
            Recording metadata or None if not found
        """
        return self.storage.get_recording_info(filename)
    
    def format_recording_list(self) -> str:
        """
        Format the list of recordings for display.
        
        Returns:
            Formatted string of recordings
        """
        recordings = self.list_recordings()
        
        if not recordings:
            return "No recordings found."
        
        output = ["Available recordings:"]
        output.append("=" * 50)
        
        for i, recording in enumerate(recordings, 1):
            name = recording.get("name", "Unnamed Test")
            created = recording.get("created", "Unknown date")
            duration = recording.get("duration", 0)
            action_count = recording.get("action_count", 0)
            filename = recording.get("filename", "unknown")
            
            output.append(f"{i:2d}. {name}")
            output.append(f"    File: {filename}")
            output.append(f"    Created: {created}")
            output.append(f"    Duration: {duration}s")
            output.append(f"    Actions: {action_count}")
            output.append("")
        
        return "\n".join(output)
