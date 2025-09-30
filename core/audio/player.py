"""
Audio Playback Module

This module handles audio playback functionality using sounddevice.
Provides playback controls and real-time audio streaming.
"""

import numpy as np
import sounddevice as sd
import threading
import time
from PyQt5.QtCore import QObject, pyqtSignal


class AudioPlayer(QObject):
    """Audio player with playback controls."""
    
    # Signals
    playback_started = pyqtSignal()
    playback_stopped = pyqtSignal()
    playback_paused = pyqtSignal()
    playback_resumed = pyqtSignal()
    
    def __init__(self, sample_rate=44100):
        """
        Initialize the audio player.
        
        Args:
            sample_rate (int): Sample rate in Hz (default: 44100)
        """
        super().__init__()
        self.sample_rate = sample_rate
        
        self.is_playing = False
        self.is_paused = False
        self.audio_data = None
        self.playback_thread = None
        self.playback_position = 0
        
    def play_audio(self, audio_data, start_position=0):
        """
        Play audio data.
        
        Args:
            audio_data (np.ndarray): Audio data to play
            start_position (int): Starting position in samples
        """
        if self.is_playing:
            self.stop()
            
        self.audio_data = audio_data
        self.playback_position = start_position
        self.is_playing = True
        self.is_paused = False
        
        # Start playback in a separate thread
        self.playback_thread = threading.Thread(target=self._play_audio)
        self.playback_thread.daemon = True
        self.playback_thread.start()
        
        self.playback_started.emit()
        
    def pause(self):
        """Pause audio playback."""
        if self.is_playing and not self.is_paused:
            self.is_paused = True
            self.playback_paused.emit()
            
    def resume(self):
        """Resume audio playback."""
        if self.is_playing and self.is_paused:
            self.is_paused = False
            self.playback_resumed.emit()
            
    def stop(self):
        """Stop audio playback."""
        self.is_playing = False
        self.is_paused = False
        self.playback_position = 0
        
        # Wait for playback thread to finish
        if self.playback_thread and self.playback_thread.is_alive():
            self.playback_thread.join(timeout=1.0)
            
        self.playback_stopped.emit()
        
    def _play_audio(self):
        """Internal method to play audio in a separate thread."""
        try:
            if self.audio_data is None or len(self.audio_data) == 0:
                return
                
            # Ensure audio data is in the correct format
            if self.audio_data.dtype != np.float32:
                audio_data = self.audio_data.astype(np.float32)
            else:
                audio_data = self.audio_data
                
            # Reshape for sounddevice (add channel dimension if needed)
            if len(audio_data.shape) == 1:
                audio_data = audio_data.reshape(-1, 1)
                
            # Play from current position
            start_sample = self.playback_position
            end_sample = len(audio_data)
            
            with sd.OutputStream(
                samplerate=self.sample_rate,
                channels=audio_data.shape[1],
                dtype=np.float32,
                blocksize=1024
            ) as stream:
                current_pos = start_sample
                while self.is_playing and current_pos < end_sample:
                    if not self.is_paused:
                        # Calculate how many samples to play in this chunk
                        chunk_size = min(1024, end_sample - current_pos)
                        chunk = audio_data[current_pos:current_pos + chunk_size]
                        
                        if len(chunk) > 0:
                            stream.write(chunk)
                            current_pos += len(chunk)
                            self.playback_position = current_pos
                        else:
                            break
                    else:
                        time.sleep(0.01)  # Small delay when paused
                        
        except Exception as e:
            print(f"Playback error: {e}")
        finally:
            self.is_playing = False
            self.is_paused = False
            
    def get_playback_position(self):
        """Get current playback position in samples."""
        return self.playback_position
        
    def get_playback_time(self):
        """Get current playback position in seconds."""
        return self.playback_position / self.sample_rate
        
    def get_duration(self):
        """Get total duration of loaded audio in seconds."""
        if self.audio_data is not None:
            return len(self.audio_data) / self.sample_rate
        return 0.0
        
    def seek(self, position):
        """
        Seek to a specific position.
        
        Args:
            position (float): Position in seconds
        """
        if self.audio_data is not None:
            sample_position = int(position * self.sample_rate)
            self.playback_position = max(0, min(sample_position, len(self.audio_data)))
            
    def is_playing_audio(self):
        """Check if audio is currently playing."""
        return self.is_playing and not self.is_paused
        
    def is_paused_audio(self):
        """Check if audio playback is paused."""
        return self.is_playing and self.is_paused
