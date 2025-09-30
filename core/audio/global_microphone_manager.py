"""
Global Microphone Settings Manager

This module provides a centralized way to manage microphone settings
across the entire application, ensuring that settings configured in
one part of the app (like the session wizard) are applied globally.
"""

import json
import os
from typing import Dict, Any, Optional
from PyQt5.QtCore import QObject, pyqtSignal, QTimer
from core.audio.microphone_system import MicrophoneSystemSettings


class GlobalMicrophoneManager(QObject):
    """
    Global microphone settings manager that persists settings
    and applies them across the entire application.
    """
    
    # Signals
    settings_changed = pyqtSignal(dict)  # Emitted when settings change
    gain_changed = pyqtSignal(float)  # Emitted when gain changes
    device_changed = pyqtSignal(str)  # Emitted when device changes
    
    def __init__(self, config_file: str = "config.json"):
        super().__init__()
        self.config_file = config_file
        self.mic_system = MicrophoneSystemSettings()
        self.current_settings = self._load_default_settings()
        
        # Load settings from config file
        self.load_settings()
        
        # Apply loaded settings to system
        self._apply_settings_to_system()
        
        # Monitor for system changes
        self.mic_system.gain_changed.connect(self._on_system_gain_changed)
        self.mic_system.device_changed.connect(self._on_system_device_changed)
        
    def _load_default_settings(self) -> Dict[str, Any]:
        """Load default microphone settings."""
        return {
            'device_id': None,
            'device_name': 'Default Microphone',
            'gain': 0.5,  # 50% gain
            'agc_enabled': False,
            'tested': False,
            'last_updated': None
        }
    
    def load_settings(self) -> bool:
        """
        Load microphone settings from config file.
        
        Returns:
            True if settings were loaded successfully, False otherwise
        """
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                
                # Load microphone settings if they exist
                if 'microphone' in config:
                    mic_config = config['microphone']
                    self.current_settings.update(mic_config)
                    print(f"Loaded microphone settings: {self.current_settings}")
                    return True
            else:
                print("Config file not found, using default settings")
                
        except Exception as e:
            print(f"Error loading microphone settings: {e}")
            
        return False
    
    def save_settings(self) -> bool:
        """
        Save microphone settings to config file.
        
        Returns:
            True if settings were saved successfully, False otherwise
        """
        try:
            # Load existing config
            config = {}
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
            
            # Update microphone settings
            config['microphone'] = self.current_settings
            
            # Save updated config
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
            
            print(f"Saved microphone settings: {self.current_settings}")
            return True
            
        except Exception as e:
            print(f"Error saving microphone settings: {e}")
            return False
    
    def update_settings(self, new_settings: Dict[str, Any]) -> bool:
        """
        Update microphone settings and apply them globally.
        
        Args:
            new_settings: Dictionary of new settings to apply
            
        Returns:
            True if settings were updated successfully, False otherwise
        """
        try:
            # Update current settings
            old_settings = self.current_settings.copy()
            self.current_settings.update(new_settings)
            
            # Apply settings to system
            self._apply_settings_to_system()
            
            # Save settings
            self.save_settings()
            
            # Emit change signal
            self.settings_changed.emit(self.current_settings)
            
            print(f"Updated microphone settings: {new_settings}")
            return True
            
        except Exception as e:
            print(f"Error updating microphone settings: {e}")
            # Restore old settings on error
            self.current_settings = old_settings
            return False
    
    def set_gain(self, gain: float) -> bool:
        """
        Set microphone gain and apply globally.
        
        Args:
            gain: Gain value (0.0-1.0)
            
        Returns:
            True if gain was set successfully, False otherwise
        """
        return self.update_settings({'gain': gain})
    
    def set_device(self, device_id: int, device_name: str) -> bool:
        """
        Set microphone device and apply globally.
        
        Args:
            device_id: Device ID
            device_name: Device name
            
        Returns:
            True if device was set successfully, False otherwise
        """
        return self.update_settings({
            'device_id': device_id,
            'device_name': device_name
        })
    
    def set_agc(self, enabled: bool) -> bool:
        """
        Set automatic gain control and apply globally.
        
        Args:
            enabled: Whether AGC is enabled
            
        Returns:
            True if AGC was set successfully, False otherwise
        """
        return self.update_settings({'agc_enabled': enabled})
    
    def mark_as_tested(self, tested: bool = True) -> bool:
        """
        Mark microphone as tested.
        
        Args:
            tested: Whether microphone has been tested
            
        Returns:
            True if status was updated successfully, False otherwise
        """
        return self.update_settings({'tested': tested})
    
    def get_settings(self) -> Dict[str, Any]:
        """Get current microphone settings."""
        return self.current_settings.copy()
    
    def get_gain(self) -> float:
        """Get current microphone gain."""
        return self.current_settings.get('gain', 0.5)
    
    def get_device(self) -> tuple:
        """Get current microphone device (id, name)."""
        return (
            self.current_settings.get('device_id'),
            self.current_settings.get('device_name', 'Default Microphone')
        )
    
    def is_agc_enabled(self) -> bool:
        """Check if AGC is enabled."""
        return self.current_settings.get('agc_enabled', False)
    
    def is_tested(self) -> bool:
        """Check if microphone has been tested."""
        return self.current_settings.get('tested', False)
    
    def _apply_settings_to_system(self):
        """Apply current settings to the microphone system."""
        try:
            # Apply gain
            gain = self.current_settings.get('gain', 0.5)
            if self.mic_system.set_microphone_gain(gain):
                self.gain_changed.emit(gain)
                print(f"Applied gain to system: {int(gain * 100)}%")
            
            # Apply device
            device_id = self.current_settings.get('device_id')
            if device_id is not None:
                if self.mic_system.set_default_device(device_id):
                    device_name = self.current_settings.get('device_name', 'Unknown')
                    self.device_changed.emit(device_name)
                    print(f"Applied device to system: {device_name}")
            
        except Exception as e:
            print(f"Error applying settings to system: {e}")
    
    def _on_system_gain_changed(self, gain: float):
        """Handle system gain change."""
        if abs(gain - self.current_settings.get('gain', 0.5)) > 0.01:
            self.current_settings['gain'] = gain
            self.gain_changed.emit(gain)
            print(f"System gain changed to: {int(gain * 100)}%")
    
    def _on_system_device_changed(self, device_name: str):
        """Handle system device change."""
        if device_name != self.current_settings.get('device_name', ''):
            self.current_settings['device_name'] = device_name
            self.device_changed.emit(device_name)
            print(f"System device changed to: {device_name}")
    
    def apply_to_recorder(self, recorder_instance) -> bool:
        """
        Apply current microphone settings to a recorder instance.
        
        Args:
            recorder_instance: AudioRecorder instance to apply settings to
            
        Returns:
            True if settings were applied successfully, False otherwise
        """
        try:
            if hasattr(recorder_instance, 'set_gain'):
                gain = self.get_gain()
                # Convert UI gain (0.0-1.0) to recorder gain multiplier (0.1-10.0)
                if gain <= 0.0:
                    recorder_gain = 0.1
                elif gain <= 0.5:
                    recorder_gain = 0.1 + (gain * 3.8)  # 0.1 + (0.5 * 3.8) = 2.0
                else:
                    recorder_gain = 2.0 + ((gain - 0.5) * 16.0)  # 2.0 + (0.5 * 16.0) = 10.0
                
                recorder_instance.set_gain(recorder_gain)
                print(f"Applied gain {recorder_gain:.2f}x to recorder")
                return True
                
        except Exception as e:
            print(f"Error applying settings to recorder: {e}")
            
        return False
    
    def cleanup(self):
        """Clean up resources."""
        if hasattr(self, 'mic_system'):
            self.mic_system.cleanup()


# Global instance
_global_mic_manager = None

def get_global_microphone_manager() -> GlobalMicrophoneManager:
    """Get the global microphone manager instance."""
    global _global_mic_manager
    if _global_mic_manager is None:
        _global_mic_manager = GlobalMicrophoneManager()
    return _global_mic_manager

def cleanup_global_microphone_manager():
    """Clean up the global microphone manager."""
    global _global_mic_manager
    if _global_mic_manager is not None:
        _global_mic_manager.cleanup()
        _global_mic_manager = None
