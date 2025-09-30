"""
Microphone System Settings Module

This module provides access to system native microphone gain settings
across different platforms (Windows, macOS, Linux).
"""

import platform
import subprocess
import sys
import os
from typing import Dict, List, Optional, Tuple, Any
from PyQt5.QtCore import QObject, pyqtSignal, QTimer
import sounddevice as sd


class MicrophoneSystemSettings(QObject):
    """
    Cross-platform microphone system settings manager.
    
    Provides access to native microphone gain/volume settings
    and microphone device information.
    """
    
    # Signals
    gain_changed = pyqtSignal(float)  # Emitted when system gain changes
    device_changed = pyqtSignal(str)  # Emitted when default device changes
    settings_updated = pyqtSignal(dict)  # Emitted when settings are updated
    
    def __init__(self):
        super().__init__()
        self.platform = platform.system().lower()
        self.current_device = None
        self.current_gain = None
        self.available_devices = []
        self.supported_platforms = ['windows', 'darwin', 'linux']
        
        # Initialize platform-specific settings
        self._init_platform_settings()
        
        # Monitor for changes
        self.monitor_timer = QTimer()
        self.monitor_timer.timeout.connect(self._check_for_changes)
        self.monitor_timer.start(2000)  # Check every 2 seconds
        
    def _init_platform_settings(self):
        """Initialize platform-specific settings and capabilities."""
        if self.platform == 'windows':
            self._init_windows_settings()
        elif self.platform == 'darwin':  # macOS
            self._init_macos_settings()
        elif self.platform == 'linux':
            self._init_linux_settings()
        else:
            print(f"Warning: Unsupported platform {self.platform}")
            
    def _init_windows_settings(self):
        """Initialize Windows-specific microphone settings."""
        self.can_control_gain = True
        self.can_list_devices = True
        self.gain_range = (0.0, 100.0)  # Windows volume is 0-100
        self.gain_step = 1.0
        
    def _init_macos_settings(self):
        """Initialize macOS-specific microphone settings."""
        self.can_control_gain = True
        self.can_list_devices = True
        self.gain_range = (0.0, 1.0)  # macOS volume is 0.0-1.0
        self.gain_step = 0.01
        
    def _init_linux_settings(self):
        """Initialize Linux-specific microphone settings."""
        self.can_control_gain = True
        self.can_list_devices = True
        self.gain_range = (0.0, 100.0)  # ALSA/PulseAudio volume is 0-100
        self.gain_step = 1.0
        
    def get_available_devices(self) -> List[Dict[str, Any]]:
        """
        Get list of available microphone devices.
        
        Returns:
            List of device dictionaries with name, id, and capabilities
        """
        try:
            devices = sd.query_devices()
            mic_devices = []
            
            for i, device in enumerate(devices):
                if device['max_input_channels'] > 0:  # Has input capability
                    mic_devices.append({
                        'id': i,
                        'name': device['name'],
                        'channels': device['max_input_channels'],
                        'sample_rate': device['default_samplerate'],
                        'is_default': i == sd.default.device[0] if sd.default.device else False
                    })
                    
            self.available_devices = mic_devices
            return mic_devices
            
        except Exception as e:
            print(f"Error getting microphone devices: {e}")
            return []
    
    def get_default_device(self) -> Optional[Dict[str, Any]]:
        """Get the default microphone device."""
        try:
            default_input = sd.default.device[0] if sd.default.device else None
            if default_input is not None:
                device_info = sd.query_devices(default_input)
                return {
                    'id': default_input,
                    'name': device_info['name'],
                    'channels': device_info['max_input_channels'],
                    'sample_rate': device_info['default_samplerate']
                }
        except Exception as e:
            print(f"Error getting default device: {e}")
        return None
    
    def set_default_device(self, device_id: int) -> bool:
        """
        Set the default microphone device.
        
        Args:
            device_id: Device ID to set as default
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # This is a read-only operation in most cases
            # The actual device selection happens in the audio library
            print(f"Note: Setting default device to {device_id} (actual selection via sounddevice)")
            return True
        except Exception as e:
            print(f"Error setting default device: {e}")
            return False
    
    def get_microphone_gain(self, device_id: Optional[int] = None) -> Optional[float]:
        """
        Get the current microphone gain/volume.
        
        Args:
            device_id: Specific device ID, or None for default device
            
        Returns:
            Current gain value (0.0-1.0 or 0-100 depending on platform)
        """
        try:
            if self.platform == 'windows':
                return self._get_windows_microphone_gain(device_id)
            elif self.platform == 'darwin':
                return self._get_macos_microphone_gain(device_id)
            elif self.platform == 'linux':
                return self._get_linux_microphone_gain(device_id)
            else:
                print(f"Unsupported platform: {self.platform}")
                return None
                
        except Exception as e:
            print(f"Error getting microphone gain: {e}")
            return None
    
    def set_microphone_gain(self, gain: float, device_id: Optional[int] = None) -> bool:
        """
        Set the microphone gain/volume.
        
        Args:
            gain: Gain value (0.0-1.0 or 0-100 depending on platform)
            device_id: Specific device ID, or None for default device
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Clamp gain to valid range
            min_gain, max_gain = self.gain_range
            gain = max(min_gain, min(max_gain, gain))
            
            if self.platform == 'windows':
                return self._set_windows_microphone_gain(gain, device_id)
            elif self.platform == 'darwin':
                return self._set_macos_microphone_gain(gain, device_id)
            elif self.platform == 'linux':
                return self._set_linux_microphone_gain(gain, device_id)
            else:
                print(f"Unsupported platform: {self.platform}")
                return False
                
        except Exception as e:
            print(f"Error setting microphone gain: {e}")
            return False
    
    def _get_windows_microphone_gain(self, device_id: Optional[int] = None) -> Optional[float]:
        """Get Windows microphone gain using PowerShell."""
        try:
            # Use PowerShell to get microphone volume
            cmd = [
                'powershell', '-Command',
                'Get-AudioDevice -List | Where-Object {$_.Type -eq "Recording"} | Select-Object -First 1 | Get-AudioDevice -Volume'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                # Parse the volume value (0-100)
                volume_str = result.stdout.strip()
                try:
                    volume = float(volume_str)
                    return volume / 100.0  # Convert to 0.0-1.0 range
                except ValueError:
                    pass
                    
            # Fallback: try to get volume using Windows API via Python
            return self._get_windows_volume_fallback()
            
        except Exception as e:
            print(f"Error getting Windows microphone gain: {e}")
            return None
    
    def _set_windows_microphone_gain(self, gain: float, device_id: Optional[int] = None) -> bool:
        """Set Windows microphone gain using PowerShell."""
        try:
            # Convert to 0-100 range
            volume = int(gain * 100)
            
            cmd = [
                'powershell', '-Command',
                f'Get-AudioDevice -List | Where-Object {{$_.Type -eq "Recording"}} | Select-Object -First 1 | Set-AudioDevice -Volume {volume}'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            return result.returncode == 0
            
        except Exception as e:
            print(f"Error setting Windows microphone gain: {e}")
            return False
    
    def _get_windows_volume_fallback(self) -> Optional[float]:
        """Fallback method for Windows volume using ctypes."""
        try:
            import ctypes
            from ctypes import wintypes
            
            # Load Windows API
            winmm = ctypes.windll.winmm
            
            # Get volume for default recording device
            volume = wintypes.DWORD()
            result = winmm.waveOutGetVolume(0, ctypes.byref(volume))
            
            if result == 0:  # MMSYSERR_NOERROR
                # Extract left channel volume (lower 16 bits)
                left_volume = volume.value & 0xFFFF
                return left_volume / 0xFFFF  # Convert to 0.0-1.0
                
        except Exception as e:
            print(f"Windows volume fallback error: {e}")
            
        return None
    
    def _get_macos_microphone_gain(self, device_id: Optional[int] = None) -> Optional[float]:
        """Get macOS microphone gain using osascript."""
        try:
            # Try to get input volume using osascript
            script = '''
            set inputVolume to input volume of (get volume settings)
            return inputVolume
            '''
            
            cmd = ['osascript', '-e', script]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                try:
                    volume = float(result.stdout.strip())
                    return volume / 100.0  # Convert to 0.0-1.0 range
                except ValueError:
                    pass
                    
            # Fallback: return a default value
            print("macOS: Could not get system microphone gain, using default")
            return 0.5  # Default to 50%
            
        except Exception as e:
            print(f"Error getting macOS microphone gain: {e}")
            return 0.5  # Default fallback
    
    def _set_macos_microphone_gain(self, gain: float, device_id: Optional[int] = None) -> bool:
        """Set macOS microphone gain using osascript."""
        try:
            # Convert gain to 0-100 range
            volume_percent = int(gain * 100)
            
            # Use AppleScript to set input volume
            script = f'''
            set volume input volume {volume_percent}
            '''
            
            cmd = ['osascript', '-e', script]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                print(f"macOS: Successfully set microphone gain to {volume_percent}%")
                return True
            else:
                print(f"macOS: Failed to set microphone gain: {result.stderr}")
                return False
            
        except Exception as e:
            print(f"Error setting macOS microphone gain: {e}")
            return False
    
    def _get_macos_volume_fallback(self) -> Optional[float]:
        """Fallback method for macOS volume."""
        try:
            # Try to get volume using system_profiler or other tools
            cmd = ['system_profiler', 'SPAudioDataType']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                # Parse output for volume information
                # This is a simplified approach - real implementation would parse the XML
                return 0.5  # Default fallback
                
        except Exception as e:
            print(f"macOS volume fallback error: {e}")
            
        return None
    
    def _get_linux_microphone_gain(self, device_id: Optional[int] = None) -> Optional[float]:
        """Get Linux microphone gain using ALSA or PulseAudio."""
        try:
            # Try PulseAudio first
            if self._is_pulseaudio_available():
                return self._get_pulseaudio_volume(device_id)
            elif self._is_alsa_available():
                return self._get_alsa_volume(device_id)
            else:
                print("No audio system found (PulseAudio or ALSA)")
                return None
                
        except Exception as e:
            print(f"Error getting Linux microphone gain: {e}")
            return None
    
    def _set_linux_microphone_gain(self, gain: float, device_id: Optional[int] = None) -> bool:
        """Set Linux microphone gain using ALSA or PulseAudio."""
        try:
            # Try PulseAudio first
            if self._is_pulseaudio_available():
                return self._set_pulseaudio_volume(gain, device_id)
            elif self._is_alsa_available():
                return self._set_alsa_volume(gain, device_id)
            else:
                print("No audio system found (PulseAudio or ALSA)")
                return False
                
        except Exception as e:
            print(f"Error setting Linux microphone gain: {e}")
            return False
    
    def _is_pulseaudio_available(self) -> bool:
        """Check if PulseAudio is available."""
        try:
            result = subprocess.run(['pactl', 'info'], capture_output=True, timeout=5)
            return result.returncode == 0
        except:
            return False
    
    def _is_alsa_available(self) -> bool:
        """Check if ALSA is available."""
        try:
            result = subprocess.run(['amixer'], capture_output=True, timeout=5)
            return result.returncode == 0
        except:
            return False
    
    def _get_pulseaudio_volume(self, device_id: Optional[int] = None) -> Optional[float]:
        """Get PulseAudio microphone volume."""
        try:
            cmd = ['pactl', 'get-source-volume', '@DEFAULT_SOURCE@']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                # Parse output like "Volume: front-left: 32768 /  50% / -18.06 dB"
                output = result.stdout.strip()
                if '%' in output:
                    percent_str = output.split('%')[0].split()[-1]
                    try:
                        percent = float(percent_str)
                        return percent / 100.0  # Convert to 0.0-1.0
                    except ValueError:
                        pass
                        
        except Exception as e:
            print(f"PulseAudio volume error: {e}")
            
        return None
    
    def _set_pulseaudio_volume(self, gain: float, device_id: Optional[int] = None) -> bool:
        """Set PulseAudio microphone volume."""
        try:
            volume_percent = int(gain * 100)
            cmd = ['pactl', 'set-source-volume', '@DEFAULT_SOURCE@', f'{volume_percent}%']
            result = subprocess.run(cmd, capture_output=True, timeout=10)
            return result.returncode == 0
            
        except Exception as e:
            print(f"PulseAudio volume setting error: {e}")
            return False
    
    def _get_alsa_volume(self, device_id: Optional[int] = None) -> Optional[float]:
        """Get ALSA microphone volume."""
        try:
            cmd = ['amixer', 'get', 'Capture']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                # Parse output for volume percentage
                lines = result.stdout.split('\n')
                for line in lines:
                    if '[' in line and '%' in line:
                        # Extract percentage value
                        start = line.find('[') + 1
                        end = line.find('%')
                        if start > 0 and end > start:
                            percent_str = line[start:end]
                            try:
                                percent = float(percent_str)
                                return percent / 100.0  # Convert to 0.0-1.0
                            except ValueError:
                                pass
                                
        except Exception as e:
            print(f"ALSA volume error: {e}")
            
        return None
    
    def _set_alsa_volume(self, gain: float, device_id: Optional[int] = None) -> bool:
        """Set ALSA microphone volume."""
        try:
            volume_percent = int(gain * 100)
            cmd = ['amixer', 'set', 'Capture', f'{volume_percent}%']
            result = subprocess.run(cmd, capture_output=True, timeout=10)
            return result.returncode == 0
            
        except Exception as e:
            print(f"ALSA volume setting error: {e}")
            return False
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get comprehensive system microphone information."""
        return {
            'platform': self.platform,
            'can_control_gain': self.can_control_gain,
            'can_list_devices': self.can_list_devices,
            'gain_range': self.gain_range,
            'gain_step': self.gain_step,
            'available_devices': self.get_available_devices(),
            'default_device': self.get_default_device(),
            'current_gain': self.get_microphone_gain()
        }
    
    def _check_for_changes(self):
        """Check for changes in microphone settings."""
        try:
            current_gain = self.get_microphone_gain()
            if current_gain is not None and current_gain != self.current_gain:
                self.current_gain = current_gain
                self.gain_changed.emit(current_gain)
                
            # Check for device changes
            default_device = self.get_default_device()
            if default_device and default_device['id'] != self.current_device:
                self.current_device = default_device['id']
                self.device_changed.emit(default_device['name'])
                
        except Exception as e:
            print(f"Error checking for changes: {e}")
    
    def open_system_audio_settings(self) -> bool:
        """
        Open the system audio settings dialog.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if self.platform == 'windows':
                # Open Windows Sound settings
                subprocess.run(['ms-settings:sound'], shell=True)
                return True
            elif self.platform == 'darwin':
                # Open macOS Sound preferences
                subprocess.run(['open', '/System/Preferences/Sound.prefPane'])
                return True
            elif self.platform == 'linux':
                # Try to open system audio settings
                # This varies by distribution
                commands = [
                    ['gnome-control-center', 'sound'],
                    ['kde5-settings', 'sound'],
                    ['pavucontrol'],
                    ['alsamixer']
                ]
                
                for cmd in commands:
                    try:
                        subprocess.run(cmd, timeout=5)
                        return True
                    except:
                        continue
                        
        except Exception as e:
            print(f"Error opening system audio settings: {e}")
            
        return False
    
    def cleanup(self):
        """Clean up resources."""
        if hasattr(self, 'monitor_timer'):
            self.monitor_timer.stop()


# Convenience functions
def create_microphone_system() -> MicrophoneSystemSettings:
    """Create a new MicrophoneSystemSettings instance."""
    return MicrophoneSystemSettings()


def get_system_microphone_info() -> Dict[str, Any]:
    """Get system microphone information quickly."""
    mic_system = MicrophoneSystemSettings()
    info = mic_system.get_system_info()
    mic_system.cleanup()
    return info
