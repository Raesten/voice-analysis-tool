"""
Simple Audio Recording Utilities

This module provides simple functions for recording audio that can be easily
integrated with the GUI. It wraps the AudioRecorder class for convenience.
"""

import os
import time
from datetime import datetime
from audio.recorder import AudioRecorder


class SimpleRecorder:
    """Simple audio recorder for GUI integration."""
    
    def __init__(self, sample_rate=44100, channels=1):
        """
        Initialize the simple recorder.
        
        Args:
            sample_rate (int): Sample rate in Hz (default: 44100)
            channels (int): Number of channels (default: 1 for mono)
        """
        self.recorder = AudioRecorder(sample_rate, channels)
        self.is_recording = False
        self.current_filename = None
        
    def start_recording(self, filename):
        """
        Start recording audio to a file.
        
        Args:
            filename (str): Path where to save the WAV file
            
        Returns:
            bool: True if recording started successfully
        """
        if self.is_recording:
            print("Already recording!")
            return False
            
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            # Start recording
            self.recorder.start_recording()
            self.is_recording = True
            self.current_filename = filename
            
            print(f"Started recording to: {filename}")
            return True
            
        except Exception as e:
            print(f"Error starting recording: {e}")
            return False
            
    def stop_recording(self):
        """
        Stop recording and save to file.
        
        Returns:
            bool: True if recording stopped and saved successfully
        """
        if not self.is_recording:
            print("Not currently recording!")
            return False
            
        try:
            # Stop recording
            self.recorder.stop_recording()
            self.is_recording = False
            
            # Save to file
            if self.current_filename and self.recorder.has_recording():
                self.recorder.save_recording(self.current_filename)
                print(f"Recording saved to: {self.current_filename}")
                return True
            else:
                print("No recording data to save")
                return False
                
        except Exception as e:
            print(f"Error stopping recording: {e}")
            return False
            
    def is_currently_recording(self):
        """Check if currently recording."""
        return self.is_recording
        
    def get_recording_duration(self):
        """Get current recording duration in seconds."""
        return self.recorder.get_recording_duration()
        
    def get_audio_data(self):
        """Get the recorded audio data."""
        return self.recorder.get_audio_data()


def start_recording(filename, duration=None):
    """
    Simple function to start recording audio.
    
    Args:
        filename (str): Path where to save the WAV file
        duration (float, optional): Maximum duration in seconds
        
    Returns:
        SimpleRecorder: Recorder instance
    """
    recorder = SimpleRecorder()
    
    if recorder.start_recording(filename):
        return recorder
    else:
        return None


def stop_recording(recorder):
    """
    Simple function to stop recording.
    
    Args:
        recorder (SimpleRecorder): Recorder instance to stop
        
    Returns:
        bool: True if stopped successfully
    """
    if recorder:
        return recorder.stop_recording()
    return False


def generate_filename(exercise_name, session_id=None):
    """
    Generate a unique filename for recording.
    
    Args:
        exercise_name (str): Name of the exercise (e.g., 'glissando')
        session_id (str, optional): Session identifier
        
    Returns:
        str: Generated filename with timestamp
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if session_id:
        filename = f"recordings/{session_id}_{exercise_name}_{timestamp}.wav"
    else:
        filename = f"recordings/{exercise_name}_{timestamp}.wav"
        
    return filename
