"""
Audio Recording Module

This module handles audio recording functionality using sounddevice.
Provides real-time recording with level monitoring and configurable parameters.
"""

import numpy as np
import sounddevice as sd
import threading
import time
from PyQt5.QtCore import QObject, pyqtSignal
from datetime import datetime
from .microphone_system import MicrophoneSystemSettings


class AudioRecorder(QObject):
    """Audio recorder with real-time level monitoring."""
    
    # Signals
    recording_started = pyqtSignal()
    recording_stopped = pyqtSignal()
    level_changed = pyqtSignal(float)
    
    def __init__(self, sample_rate=44100, channels=1, dtype=np.float32):
        """
        Initialize the audio recorder.
        
        Args:
            sample_rate (int): Sample rate in Hz (default: 44100)
            channels (int): Number of channels (default: 1 for mono)
            dtype: NumPy data type for audio samples
        """
        super().__init__()
        self.sample_rate = sample_rate
        self.channels = channels
        self.dtype = dtype
        
        self.is_recording = False
        self.audio_data = None
        self.recording_thread = None
        self.start_time = None
        
        # Level monitoring
        self.level_callback = None
        self.level_stream = None
        
        # Gain control - use default values
        self.gain_multiplier = 1.0
        self.min_gain = 0.1
        self.max_gain = 10.0
        
        # System microphone settings integration
        self.mic_system = MicrophoneSystemSettings()
        self.use_system_gain = True
        self.system_gain = 0.5
        
        # Automatic Gain Control (AGC) - use default values
        self.agc_enabled = True
        self.target_level = 0.7
        self.agc_sensitivity = 0.1
        self.agc_min_gain = 0.1
        self.agc_max_gain = 10.0
        self.agc_history = []  # Keep history of recent levels for smoothing
        self.agc_history_size = 10
        
    def start_recording(self):
        """Start audio recording."""
        # Always stop any existing recording first
        if self.is_recording:
            print("DEBUG: Stopping existing recording before starting new one")
            self.stop_recording()
            
        try:
            # Start level monitoring
            self.start_level_monitoring()
            
            # Start recording
            self.is_recording = True
            self.audio_data = []
            self.start_time = time.time()
            
            # Start recording in a separate thread
            self.recording_thread = threading.Thread(target=self._record_audio)
            self.recording_thread.daemon = True
            self.recording_thread.start()
            
            self.recording_started.emit()
            
        except Exception as e:
            self.is_recording = False
            raise e
            
    def stop_recording(self):
        """Stop audio recording."""
        if not self.is_recording:
            return
            
        self.is_recording = False
        
        # Wait for recording thread to finish
        if self.recording_thread and self.recording_thread.is_alive():
            self.recording_thread.join(timeout=1.0)
            
        # Stop level monitoring
        self.stop_level_monitoring()
        
        # Convert audio data to numpy array
        if self.audio_data:
            self.audio_data = np.concatenate(self.audio_data)
        else:
            self.audio_data = np.array([])
            
        self.recording_stopped.emit()
        
    def _record_audio(self):
        """Internal method to record audio in a separate thread."""
        try:
            def audio_callback(indata, frames, time, status):
                if status:
                    print(f"Audio callback status: {status}")
                if self.is_recording:
                    self.audio_data.append(indata.copy())
                    
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype=self.dtype,
                callback=audio_callback,
                blocksize=1024
            ):
                while self.is_recording:
                    time.sleep(0.1)
                    
        except Exception as e:
            print(f"Recording error: {e}")
            self.is_recording = False
            
    def start_level_monitoring(self):
        """Start monitoring input level for real-time display with smoothing."""
        print("DEBUG: Starting level monitoring with smoothing")
        
        # Initialize smoothing variables
        self.level_history = []
        self.level_history_size = 20  # Average over 20 samples
        self.last_emitted_level = 0.0
        self.level_emit_threshold = 0.02  # Only emit if change is significant
        
        try:
            def level_callback(indata, frames, time, status):
                try:
                    if status:
                        print(f"Level callback status: {status}")
                    # Calculate RMS level with better sensitivity
                    rms = np.sqrt(np.mean(indata**2))
                    
                    # Update AGC if enabled
                    self._update_agc(rms)
                    
                    # Apply gain boost for better sensitivity
                    # Use system gain if enabled, otherwise use internal gain
                    effective_gain = self.system_gain if self.use_system_gain else self.gain_multiplier
                    # Increase sensitivity by applying higher gain boost
                    boosted_rms = min(1.0, rms * effective_gain * 5)  # 5x sensitivity boost
                    
                    # Add to smoothing history
                    self.level_history.append(boosted_rms)
                    if len(self.level_history) > self.level_history_size:
                        self.level_history.pop(0)
                    
                    # Calculate smoothed level (exponential moving average)
                    if len(self.level_history) >= 5:  # Need at least 5 samples
                        # Use exponential moving average for ultra smooth response
                        alpha = 0.15  # Ultra smooth factor (0.1 = very smooth, 0.5 = less smooth)
                        smoothed_level = alpha * boosted_rms + (1 - alpha) * self.last_emitted_level
                        
                        # Only emit if change is significant enough
                        if abs(smoothed_level - self.last_emitted_level) > self.level_emit_threshold:
                            self.last_emitted_level = smoothed_level
                            
                            # Only print level updates every 20th callback to reduce noise
                            if hasattr(self, '_level_callback_count'):
                                self._level_callback_count += 1
                            else:
                                self._level_callback_count = 0

                            if self._level_callback_count % 20 == 0:
                                agc_status = "AGC" if self.agc_enabled else "Manual"
                                print(f"DEBUG: Level callback - RMS: {rms:.4f} -> Boosted: {boosted_rms:.4f} -> Smoothed: {smoothed_level:.4f} ({agc_status})")

                            # Check if the object still exists before emitting
                            if hasattr(self, 'level_changed') and self.level_changed is not None:
                                self.level_changed.emit(float(smoothed_level))
                        
                except RuntimeError as e:
                    # Object has been deleted, stop the callback
                    print(f"DEBUG: Level callback stopped - object deleted: {e}")
                    return
                except Exception as e:
                    print(f"DEBUG: Level callback error: {e}")
                    return
                
            self.level_stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype=self.dtype,
                callback=level_callback,
                blocksize=512
            )
            self.level_stream.start()
            
        except Exception as e:
            print(f"Level monitoring error: {e}")
            
    def stop_level_monitoring(self):
        """Stop monitoring input level."""
        if self.level_stream:
            self.level_stream.stop()
            self.level_stream.close()
            self.level_stream = None
            
    def get_audio_data(self):
        """Get the recorded audio data."""
        return self.audio_data.copy() if self.audio_data is not None else None
        
    def has_recording(self):
        """Check if there is recorded audio data."""
        return self.audio_data is not None and len(self.audio_data) > 0
        
    def get_recording_duration(self):
        """Get the duration of the current recording in seconds."""
        if self.audio_data is not None and len(self.audio_data) > 0:
            duration = len(self.audio_data) / self.sample_rate
            # Debug: print duration every 10 calls to reduce spam
            if not hasattr(self, '_duration_debug_count'):
                self._duration_debug_count = 0
            self._duration_debug_count += 1
            
            # Debug output removed for cleaner logs
            return duration
        return 0.0
    
    def set_gain(self, gain_multiplier):
        """Set the microphone gain multiplier."""
        self.gain_multiplier = max(self.min_gain, min(self.max_gain, gain_multiplier))
        print(f"DEBUG: Gain set to {self.gain_multiplier}x")
    
    def get_gain(self):
        """Get the current gain multiplier."""
        return self.gain_multiplier
    
    def set_agc_enabled(self, enabled):
        """Enable or disable automatic gain control."""
        self.agc_enabled = enabled
        if enabled:
            print(f"DEBUG: AGC enabled - target level: {self.target_level:.1%}")
        else:
            print(f"DEBUG: AGC disabled")
    
    def set_agc_target_level(self, target_level):
        """Set the target level for AGC (0.0 to 1.0)."""
        self.target_level = max(0.1, min(0.9, target_level))
        print(f"DEBUG: AGC target level set to {self.target_level:.1%}")
    
    def set_agc_sensitivity(self, sensitivity):
        """Set AGC sensitivity (0.1 = slow, 1.0 = fast)."""
        self.agc_sensitivity = max(0.05, min(1.0, sensitivity))
        print(f"DEBUG: AGC sensitivity set to {self.agc_sensitivity:.2f}")
    
    def set_use_system_gain(self, use_system):
        """Enable or disable using system microphone gain."""
        self.use_system_gain = use_system
        if use_system:
            # Get current system gain
            self.system_gain = self.mic_system.get_microphone_gain() or 0.5
            print(f"DEBUG: Using system microphone gain: {self.system_gain:.2f}")
        else:
            print(f"DEBUG: Using internal gain: {self.gain_multiplier:.2f}")
    
    def get_system_microphone_gain(self):
        """Get the current system microphone gain."""
        return self.mic_system.get_microphone_gain()
    
    def set_system_microphone_gain(self, gain):
        """Set the system microphone gain."""
        if self.mic_system.set_microphone_gain(gain):
            self.system_gain = gain
            print(f"DEBUG: System microphone gain set to {gain:.2f}")
            return True
        return False
    
    def get_available_microphones(self):
        """Get list of available microphone devices."""
        return self.mic_system.get_available_devices()
    
    def set_microphone_device(self, device_id):
        """Set the microphone device."""
        return self.mic_system.set_default_device(device_id)
    
    def get_microphone_system_info(self):
        """Get comprehensive microphone system information."""
        return self.mic_system.get_system_info()
    
    def open_system_audio_settings(self):
        """Open system audio settings."""
        return self.mic_system.open_system_audio_settings()
    
    def _update_agc(self, current_level):
        """Update automatic gain control based on current level."""
        if not self.agc_enabled:
            return
        
        # Add current level to history
        self.agc_history.append(current_level)
        if len(self.agc_history) > self.agc_history_size:
            self.agc_history.pop(0)
        
        # Calculate average level for smoothing
        if len(self.agc_history) < 3:
            return  # Need at least 3 samples
        
        avg_level = sum(self.agc_history) / len(self.agc_history)
        
        # Convert target level to raw audio level scale (0.001-0.1 range)
        # Target level 0.3 means we want boosted level to be 0.3, so raw level should be 0.3/gain
        target_raw_level = self.target_level / self.gain_multiplier
        
        # Calculate gain adjustment based on raw level comparison
        if avg_level < target_raw_level * 0.5:
            # Level is too low, increase gain
            gain_adjustment = 1.0 + (target_raw_level - avg_level) * self.agc_sensitivity * 10
        elif avg_level > target_raw_level * 1.5:
            # Level is too high, decrease gain
            gain_adjustment = 1.0 - (avg_level - target_raw_level) * self.agc_sensitivity * 10
        else:
            # Level is acceptable, no adjustment needed
            return
        
        # Apply gain adjustment
        new_gain = self.gain_multiplier * gain_adjustment
        new_gain = max(self.agc_min_gain, min(self.agc_max_gain, new_gain))
        
        # Only update if change is significant
        if abs(new_gain - self.gain_multiplier) > 0.1:
            old_gain = self.gain_multiplier
            self.gain_multiplier = new_gain
            print(f"DEBUG: AGC adjusted gain from {old_gain:.1f}x to {new_gain:.1f}x (raw level: {avg_level:.4f}, target raw: {target_raw_level:.4f})")
    
    def cleanup(self):
        """Clean up audio streams and resources."""
        print("DEBUG: Cleaning up audio recorder...")
        try:
            # Stop level monitoring
            if self.level_stream is not None:
                self.level_stream.stop()
                self.level_stream.close()
                self.level_stream = None
                print("DEBUG: Level stream stopped and closed")
            
            # Stop recording if active
            if self.is_recording:
                self.stop_recording()
            
            # Clean up microphone system
            if hasattr(self, 'mic_system'):
                self.mic_system.cleanup()
                
        except Exception as e:
            print(f"DEBUG: Error during cleanup: {e}")
        
        print("DEBUG: Audio recorder cleanup completed")
        
    def save_recording(self, filepath):
        """Save the current recording to a WAV file."""
        if not self.has_recording():
            raise ValueError("No audio data to save")
            
        try:
            import soundfile as sf
            sf.write(filepath, self.audio_data, self.sample_rate)
            return True
        except ImportError:
            # Fallback to scipy if soundfile is not available
            from scipy.io import wavfile
            wavfile.write(filepath, self.sample_rate, 
                         (self.audio_data * 32767).astype(np.int16))
            return True
        except Exception as e:
            raise e
            
    def load_recording(self, filepath):
        """Load audio data from a WAV file."""
        try:
            import soundfile as sf
            self.audio_data, self.sample_rate = sf.read(filepath)
            if len(self.audio_data.shape) > 1:
                # Convert stereo to mono
                self.audio_data = np.mean(self.audio_data, axis=1)
            return True
        except ImportError:
            # Fallback to scipy if soundfile is not available
            from scipy.io import wavfile
            self.sample_rate, self.audio_data = wavfile.read(filepath)
            if len(self.audio_data.shape) > 1:
                # Convert stereo to mono
                self.audio_data = np.mean(self.audio_data, axis=1)
            # Convert to float32
            self.audio_data = self.audio_data.astype(np.float32) / 32767.0
            return True
        except Exception as e:
            raise e
            
    def clear_recording(self):
        """Clear the current recording."""
        self.audio_data = None
        self.start_time = None
        
    def get_recording_info(self):
        """Get information about the current recording."""
        if not self.has_recording():
            return None
            
        return {
            'duration': self.get_recording_duration(),
            'sample_rate': self.sample_rate,
            'channels': self.channels,
            'samples': len(self.audio_data),
            'data_type': str(self.audio_data.dtype)
        }
