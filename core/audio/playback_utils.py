"""
Audio Playback Utilities

This module provides simple functions for playing back audio files
using sounddevice directly, as requested.
"""

import os
import numpy as np
import sounddevice as sd
import soundfile as sf
from PyQt5.QtCore import QObject, pyqtSignal, QThread


class PlaybackWorker(QThread):
    """Worker thread for audio playback to avoid blocking the GUI."""
    
    finished = pyqtSignal()
    error = pyqtSignal(str)
    
    def __init__(self, audio_data, sample_rate):
        super().__init__()
        self.audio_data = audio_data
        self.sample_rate = sample_rate
        
    def run(self):
        """Run the playback in a separate thread."""
        try:
            # Play audio using sounddevice
            sd.play(self.audio_data, self.sample_rate)
            sd.wait()  # Wait for playback to complete
            self.finished.emit()
        except Exception as e:
            self.error.emit(str(e))


class SimplePlayback(QObject):
    """Simple audio playback using sounddevice."""
    
    # Signals
    playback_started = pyqtSignal()
    playback_finished = pyqtSignal()
    playback_error = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.current_worker = None
        self.is_playing = False
        
    def play_file(self, filename):
        """
        Play an audio file using sounddevice.
        
        Args:
            filename (str): Path to the audio file
            
        Returns:
            bool: True if playback started successfully
        """
        if not os.path.exists(filename):
            self.playback_error.emit(f"File not found: {filename}")
            return False
            
        try:
            # Load audio file using soundfile
            audio_data, sample_rate = sf.read(filename)
            
            # Ensure mono audio
            if len(audio_data.shape) > 1:
                audio_data = np.mean(audio_data, axis=1)
                
            # Start playback in worker thread
            self.current_worker = PlaybackWorker(audio_data, sample_rate)
            self.current_worker.finished.connect(self.on_playback_finished)
            self.current_worker.error.connect(self.on_playback_error)
            self.current_worker.start()
            
            self.is_playing = True
            self.playback_started.emit()
            return True
            
        except Exception as e:
            self.playback_error.emit(f"Error loading file: {str(e)}")
            return False
            
    def play_audio_data(self, audio_data, sample_rate=44100):
        """
        Play audio data directly.
        
        Args:
            audio_data (np.ndarray): Audio data to play
            sample_rate (int): Sample rate in Hz
            
        Returns:
            bool: True if playback started successfully
        """
        try:
            # Start playback in worker thread
            self.current_worker = PlaybackWorker(audio_data, sample_rate)
            self.current_worker.finished.connect(self.on_playback_finished)
            self.current_worker.error.connect(self.on_playback_error)
            self.current_worker.start()
            
            self.is_playing = True
            self.playback_started.emit()
            return True
            
        except Exception as e:
            self.playback_error.emit(f"Error playing audio: {str(e)}")
            return False
            
    def stop(self):
        """Stop current playback."""
        try:
            if self.current_worker and self.current_worker.isRunning():
                self.current_worker.terminate()
                self.current_worker.wait()
                
            self.is_playing = False
            
            # Stop any playing audio safely
            try:
                sd.stop()
            except Exception as e:
                print(f"Error stopping sounddevice: {e}")
                
        except Exception as e:
            print(f"Error in playback stop: {e}")
            self.is_playing = False
        
    def on_playback_finished(self):
        """Handle playback finished signal."""
        self.is_playing = False
        self.playback_finished.emit()
        
    def on_playback_error(self, error_message):
        """Handle playback error signal."""
        self.is_playing = False
        self.playback_error.emit(error_message)


def play_wav_file(filename):
    """
    Simple function to play a WAV file using sounddevice.
    
    Args:
        filename (str): Path to the WAV file
        
    Returns:
        bool: True if playback started successfully
    """
    try:
        # Load audio file
        audio_data, sample_rate = sf.read(filename)
        
        # Ensure mono audio
        if len(audio_data.shape) > 1:
            audio_data = np.mean(audio_data, axis=1)
            
        # Play audio
        sd.play(audio_data, sample_rate)
        sd.wait()  # Wait for playback to complete
        
        return True
        
    except Exception as e:
        print(f"Error playing file {filename}: {e}")
        return False


def play_audio_data(audio_data, sample_rate=44100):
    """
    Simple function to play audio data using sounddevice.
    
    Args:
        audio_data (np.ndarray): Audio data to play
        sample_rate (int): Sample rate in Hz
        
    Returns:
        bool: True if playback started successfully
    """
    try:
        # Play audio
        sd.play(audio_data, sample_rate)
        sd.wait()  # Wait for playback to complete
        
        return True
        
    except Exception as e:
        print(f"Error playing audio data: {e}")
        return False
