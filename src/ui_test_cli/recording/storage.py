#!/usr/bin/env python3
"""
Recording Storage
Handles saving and loading of recorded test actions.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path


class RecordingStorage:
    """Manages recording file storage and metadata."""
    
    def __init__(self, recordings_dir: str = "recordings"):
        """Initialize with recordings directory."""
        self.recordings_dir = Path(recordings_dir)
        self.recordings_dir.mkdir(exist_ok=True)
        self.metadata_file = self.recordings_dir / "index.json"
    
    def save_recording(self, recording_data: Dict[str, Any], filename: Optional[str] = None) -> str:
        """
        Save a recording to file.
        
        Args:
            recording_data: The recording data to save
            filename: Optional custom filename
            
        Returns:
            The filename where the recording was saved
        """
        if not filename:
            # Generate filename from test name and timestamp
            test_name = recording_data.get("metadata", {}).get("name", "unnamed_test")
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            filename = f"{test_name}_{timestamp}.json"
            # Clean filename for filesystem
            filename = "".join(c for c in filename if c.isalnum() or c in (' ', '-', '_')).rstrip()
            filename = filename.replace(' ', '_') + ".json"
        
        filepath = self.recordings_dir / filename
        
        # Save recording data
        with open(filepath, 'w') as f:
            json.dump(recording_data, f, indent=2)
        
        # Update metadata index
        self._update_metadata_index(filename, recording_data.get("metadata", {}))
        
        return str(filepath)
    
    def load_recording(self, filename: str) -> Dict[str, Any]:
        """
        Load a recording from file.
        
        Args:
            filename: The filename to load
            
        Returns:
            The recording data
        """
        filepath = self.recordings_dir / filename
        
        if not filepath.exists():
            raise FileNotFoundError(f"Recording file not found: {filename}")
        
        with open(filepath, 'r') as f:
            return json.load(f)
    
    def list_recordings(self) -> List[Dict[str, Any]]:
        """
        List all available recordings.
        
        Returns:
            List of recording metadata
        """
        if not self.metadata_file.exists():
            return []
        
        with open(self.metadata_file, 'r') as f:
            return json.load(f)
    
    def get_recording_info(self, filename: str) -> Optional[Dict[str, Any]]:
        """
        Get metadata for a specific recording.
        
        Args:
            filename: The filename to get info for
            
        Returns:
            Recording metadata or None if not found
        """
        recordings = self.list_recordings()
        for recording in recordings:
            if recording.get("filename") == filename:
                return recording
        return None
    
    def delete_recording(self, filename: str) -> bool:
        """
        Delete a recording file.
        
        Args:
            filename: The filename to delete
            
        Returns:
            True if deleted, False if not found
        """
        filepath = self.recordings_dir / filename
        
        if not filepath.exists():
            return False
        
        filepath.unlink()
        
        # Update metadata index
        self._update_metadata_index(filename, None)
        
        return True
    
    def _update_metadata_index(self, filename: str, metadata: Optional[Dict[str, Any]]):
        """Update the metadata index file."""
        recordings = self.list_recordings()
        
        if metadata is None:
            # Remove from index
            recordings = [r for r in recordings if r.get("filename") != filename]
        else:
            # Add or update in index
            recording_info = {
                "filename": filename,
                "name": metadata.get("name", "Unnamed Test"),
                "created": metadata.get("created", ""),
                "duration": metadata.get("duration", 0),
                "browser": metadata.get("browser", "unknown"),
                "headless": metadata.get("headless", False),
                "action_count": metadata.get("action_count", 0)
            }
            
            # Remove existing entry if it exists
            recordings = [r for r in recordings if r.get("filename") != filename]
            recordings.append(recording_info)
        
        # Sort by creation date (newest first)
        recordings.sort(key=lambda x: x.get("created", ""), reverse=True)
        
        # Save updated index
        with open(self.metadata_file, 'w') as f:
            json.dump(recordings, f, indent=2)
