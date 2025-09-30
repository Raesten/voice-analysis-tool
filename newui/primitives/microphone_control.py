"""
Microphone Control Widget

This widget provides a user interface for controlling microphone gain
and accessing system microphone settings.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QSlider, QPushButton, QComboBox, QGroupBox,
                             QSpinBox, QCheckBox, QProgressBar, QFrame)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QPalette, QColor
import sys
import os

# Add core directory to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'core'))

from core.audio.microphone_system import MicrophoneSystemSettings
from core.audio.global_microphone_manager import get_global_microphone_manager


class MicrophoneGainSlider(QWidget):
    """A custom slider widget for microphone gain control."""
    
    gain_changed = pyqtSignal(float)
    
    def __init__(self, min_value=0.0, max_value=1.0, step=0.01, parent=None):
        super().__init__(parent)
        self.min_value = min_value
        self.max_value = max_value
        self.step = step
        
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Value display
        self.value_label = QLabel("0%")
        self.value_label.setAlignment(Qt.AlignCenter)
        self.value_label.setObjectName("GainValueLabel")
        layout.addWidget(self.value_label)
        
        # Slider
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setMinimum(0)
        self.slider.setMaximum(int((self.max_value - self.min_value) / self.step))
        self.slider.setValue(0)
        self.slider.valueChanged.connect(self._on_slider_changed)
        self.slider.setObjectName("GainSlider")
        layout.addWidget(self.slider)
        
        # Min/Max labels
        labels_layout = QHBoxLayout()
        labels_layout.setContentsMargins(0, 0, 0, 0)
        
        min_label = QLabel(f"{int(self.min_value * 100)}%")
        min_label.setObjectName("GainMinLabel")
        labels_layout.addWidget(min_label)
        
        labels_layout.addStretch()
        
        max_label = QLabel(f"{int(self.max_value * 100)}%")
        max_label.setObjectName("GainMaxLabel")
        labels_layout.addWidget(max_label)
        
        layout.addLayout(labels_layout)
        
    def _on_slider_changed(self, value):
        """Handle slider value change."""
        gain = self.min_value + (value * self.step)
        self.value_label.setText(f"{int(gain * 100)}%")
        self.gain_changed.emit(gain)
        
    def set_gain(self, gain):
        """Set the gain value."""
        gain = max(self.min_value, min(self.max_value, gain))
        slider_value = int((gain - self.min_value) / self.step)
        self.slider.setValue(slider_value)
        
    def get_gain(self):
        """Get the current gain value."""
        return self.min_value + (self.slider.value() * self.step)


class MicrophoneLevelMeter(QWidget):
    """A visual level meter for microphone input."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_level = 0.0
        self.peak_level = 0.0
        self.peak_hold_time = 0
        self.peak_hold_duration = 30  # frames
        
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Level meter
        self.level_bar = QProgressBar()
        self.level_bar.setRange(0, 100)
        self.level_bar.setValue(0)
        self.level_bar.setObjectName("LevelMeter")
        self.level_bar.setTextVisible(False)
        layout.addWidget(self.level_bar)
        
        # Peak indicator
        self.peak_label = QLabel("Peak: 0%")
        self.peak_label.setAlignment(Qt.AlignCenter)
        self.peak_label.setObjectName("PeakLabel")
        layout.addWidget(self.peak_label)
        
    def update_level(self, level):
        """Update the level meter with new audio level."""
        self.current_level = level
        
        # Update main level bar
        level_percent = int(level * 100)
        self.level_bar.setValue(level_percent)
        
        # Update peak level
        if level > self.peak_level:
            self.peak_level = level
            self.peak_hold_time = self.peak_hold_duration
        else:
            if self.peak_hold_time > 0:
                self.peak_hold_time -= 1
            else:
                self.peak_level *= 0.95  # Decay peak slowly
                
        self.peak_label.setText(f"Peak: {int(self.peak_level * 100)}%")
        
        # Color coding
        if level > 0.9:
            self.level_bar.setStyleSheet("QProgressBar::chunk { background-color: #dc3545; }")  # Red
        elif level > 0.7:
            self.level_bar.setStyleSheet("QProgressBar::chunk { background-color: #ffc107; }")  # Yellow
        else:
            self.level_bar.setStyleSheet("QProgressBar::chunk { background-color: #28a745; }")  # Green


class MicrophoneControlWidget(QGroupBox):
    """
    Main microphone control widget with gain control and system settings access.
    """
    
    # Signals
    gain_changed = pyqtSignal(float)
    device_changed = pyqtSignal(str)
    settings_opened = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__("Microphone Settings", parent)
        self.mic_system = MicrophoneSystemSettings()
        self.global_manager = get_global_microphone_manager()
        self.current_gain = 0.5
        self.current_device = None
        self.fallback_mode = False  # Use internal gain control if system fails
        
        # Audio monitoring
        self.audio_monitor = None
        self.monitor_timer = QTimer()
        self.monitor_timer.timeout.connect(self._update_audio_level)
        self.is_monitoring = False
        
        self.init_ui()
        self.setup_connections()
        self.load_current_settings()
        self.start_audio_monitoring()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Device selection
        device_layout = QHBoxLayout()
        device_layout.addWidget(QLabel("Device:"))
        
        self.device_combo = QComboBox()
        self.device_combo.setObjectName("DeviceCombo")
        self.device_combo.currentTextChanged.connect(self._on_device_changed)
        device_layout.addWidget(self.device_combo)
        
        self.refresh_devices_btn = QPushButton("🔄")
        self.refresh_devices_btn.setToolTip("Refresh device list")
        self.refresh_devices_btn.setMaximumWidth(30)
        self.refresh_devices_btn.clicked.connect(self.refresh_devices)
        device_layout.addWidget(self.refresh_devices_btn)
        
        layout.addLayout(device_layout)
        
        # Gain control
        gain_layout = QVBoxLayout()
        gain_layout.addWidget(QLabel("Microphone Gain:"))
        
        self.gain_slider = MicrophoneGainSlider(
            min_value=self.mic_system.gain_range[0],
            max_value=self.mic_system.gain_range[1],
            step=self.mic_system.gain_step
        )
        self.gain_slider.gain_changed.connect(self._on_gain_changed)
        gain_layout.addWidget(self.gain_slider)
        
        layout.addLayout(gain_layout)
        
        # Level meter
        level_layout = QVBoxLayout()
        level_layout.addWidget(QLabel("Input Level:"))
        
        self.level_meter = MicrophoneLevelMeter()
        level_layout.addWidget(self.level_meter)
        
        layout.addLayout(level_layout)
        
        # AGC (Automatic Gain Control)
        agc_layout = QHBoxLayout()
        self.agc_checkbox = QCheckBox("Automatic Gain Control")
        self.agc_checkbox.setObjectName("AGCCheckbox")
        self.agc_checkbox.toggled.connect(self._on_agc_toggled)
        agc_layout.addWidget(self.agc_checkbox)
        
        agc_layout.addStretch()
        
        layout.addLayout(agc_layout)
        
        # System settings access
        settings_layout = QHBoxLayout()
        
        self.system_settings_btn = QPushButton("⚙️ System Audio Settings")
        self.system_settings_btn.setObjectName("SystemSettingsButton")
        self.system_settings_btn.clicked.connect(self._open_system_settings)
        settings_layout.addWidget(self.system_settings_btn)
        
        self.test_mic_btn = QPushButton("🎤 Test Microphone")
        self.test_mic_btn.setObjectName("TestMicButton")
        self.test_mic_btn.clicked.connect(self._test_microphone)
        settings_layout.addWidget(self.test_mic_btn)
        
        layout.addLayout(settings_layout)
        
        # Status
        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("StatusLabel")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)
        
        # Apply styling
        self.apply_styling()
        
    def apply_styling(self):
        """Apply custom styling to the widget."""
        self.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid rgb(131, 148, 150);
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: rgb(253, 246, 227);
                color: rgb(7, 54, 66);
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                color: rgb(211, 54, 130);
            }
            QLabel[objectName="GainValueLabel"] {
                font-size: 16px;
                font-weight: bold;
                color: rgb(211, 54, 130);
            }
            QSlider[objectName="GainSlider"] {
                height: 20px;
            }
            QSlider[objectName="GainSlider"]::groove:horizontal {
                border: 1px solid rgb(131, 148, 150);
                height: 8px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgb(147, 161, 161), stop:1 rgb(131, 148, 150));
                margin: 2px 0;
                border-radius: 4px;
            }
            QSlider[objectName="GainSlider"]::handle:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgb(211, 54, 130), stop:1 rgb(203, 75, 22));
                border: 1px solid rgb(88, 110, 117);
                width: 18px;
                margin: -2px 0;
                border-radius: 9px;
            }
            QProgressBar[objectName="LevelMeter"] {
                border: 2px solid rgb(131, 148, 150);
                border-radius: 4px;
                text-align: center;
                height: 20px;
                background-color: rgb(253, 246, 227);
            }
            QProgressBar[objectName="LevelMeter"]::chunk {
                background-color: rgb(42, 161, 152);
                border-radius: 2px;
            }
            QPushButton[objectName="SystemSettingsButton"] {
                background-color: rgb(147, 161, 161);
                color: rgb(255, 255, 255);
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton[objectName="SystemSettingsButton"]:hover {
                background-color: rgb(88, 110, 117);
            }
            QPushButton[objectName="TestMicButton"] {
                background-color: rgb(42, 161, 152);
                color: rgb(255, 255, 255);
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton[objectName="TestMicButton"]:hover {
                background-color: rgb(38, 139, 210);
            }
            QLabel[objectName="StatusLabel"] {
                color: rgb(88, 110, 117);
                font-style: italic;
            }
            QComboBox {
                background-color: rgb(253, 246, 227);
                color: rgb(7, 54, 66);
                border: 1px solid rgb(131, 148, 150);
                border-radius: 4px;
                padding: 4px 8px;
            }
            QComboBox:hover {
                border-color: rgb(211, 54, 130);
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid rgb(7, 54, 66);
                margin-right: 5px;
            }
            QCheckBox {
                color: rgb(7, 54, 66);
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border: 1px solid rgb(131, 148, 150);
                border-radius: 3px;
                background-color: rgb(253, 246, 227);
            }
            QCheckBox::indicator:checked {
                background-color: rgb(211, 54, 130);
                border-color: rgb(211, 54, 130);
            }
        """)
        
    def setup_connections(self):
        """Setup signal connections."""
        self.mic_system.gain_changed.connect(self._on_system_gain_changed)
        self.mic_system.device_changed.connect(self._on_system_device_changed)
        
        # Connect to global manager
        self.global_manager.gain_changed.connect(self._on_global_gain_changed)
        self.global_manager.device_changed.connect(self._on_global_device_changed)
        
    def load_current_settings(self):
        """Load current microphone settings."""
        try:
            # Load devices
            self.refresh_devices()
            
            # Load settings from global manager first
            global_settings = self.global_manager.get_settings()
            self.current_gain = global_settings.get('gain', 0.5)
            self.current_device = global_settings.get('device_id')
            
            # Apply global settings to UI
            self.gain_slider.set_gain(self.current_gain)
            
            if self.current_device is not None:
                device_name = global_settings.get('device_name', 'Unknown Device')
                self.device_combo.setCurrentText(device_name)
            else:
                # Fallback to system default
                default_device = self.mic_system.get_default_device()
                if default_device:
                    self.current_device = default_device['id']
                    self.device_combo.setCurrentText(default_device['name'])
            
            # Load AGC setting
            agc_enabled = global_settings.get('agc_enabled', False)
            self.agc_checkbox.setChecked(agc_enabled)
                
            self.update_status("Settings loaded from global manager")
            
        except Exception as e:
            self.update_status(f"Error loading settings: {e}")
            
    def refresh_devices(self):
        """Refresh the list of available devices."""
        try:
            self.device_combo.clear()
            devices = self.mic_system.get_available_devices()
            
            for device in devices:
                self.device_combo.addItem(device['name'], device['id'])
                
            self.update_status(f"Found {len(devices)} microphone devices")
            
        except Exception as e:
            self.update_status(f"Error refreshing devices: {e}")
            
    def _on_device_changed(self, device_name):
        """Handle device selection change."""
        if device_name:
            device_id = self.device_combo.currentData()
            if device_id is not None:
                # Update global manager
                self.global_manager.set_device(device_id, device_name)
                self.current_device = device_id
                self.device_changed.emit(device_name)
                self.update_status(f"Switched to {device_name} (saved globally)")
                
    def _on_gain_changed(self, gain):
        """Handle gain slider change."""
        self.current_gain = gain
        self.gain_changed.emit(gain)
        
        # Update global manager
        self.global_manager.set_gain(gain)
        
        # Apply gain to system
        try:
            if self.mic_system.set_microphone_gain(gain):
                self.update_status(f"System gain set to {int(gain * 100)}% (saved globally)")
                self.fallback_mode = False
            else:
                # Switch to fallback mode
                if not self.fallback_mode:
                    self.fallback_mode = True
                    self.update_status(f"Using internal gain control: {int(gain * 100)}% (saved globally)")
                else:
                    self.update_status(f"Internal gain: {int(gain * 100)}% (saved globally)")
        except Exception as e:
            # Switch to fallback mode on error
            if not self.fallback_mode:
                self.fallback_mode = True
                self.update_status(f"Using internal gain control: {int(gain * 100)}% (saved globally)")
            else:
                self.update_status(f"Internal gain: {int(gain * 100)}% (saved globally)")
        
        # CRITICAL FIX: Also apply gain to any active audio recorder
        # This ensures the UI gain control actually affects recording levels
        self._apply_gain_to_recorder(gain)
            
    def _on_system_gain_changed(self, gain):
        """Handle system gain change."""
        if abs(gain - self.current_gain) > 0.01:  # Only update if significantly different
            self.current_gain = gain
            self.gain_slider.set_gain(gain)
            
    def _on_system_device_changed(self, device_name):
        """Handle system device change."""
        self.device_combo.setCurrentText(device_name)
        
    def _on_agc_toggled(self, enabled):
        """Handle AGC toggle."""
        # Update global manager
        self.global_manager.set_agc(enabled)
        self.update_status("AGC " + ("enabled" if enabled else "disabled") + " (saved globally)")
        
    def _open_system_settings(self):
        """Open system audio settings."""
        if self.mic_system.open_system_audio_settings():
            self.settings_opened.emit()
            self.update_status("System settings opened")
        else:
            self.update_status("Failed to open system settings")
            
    def _test_microphone(self):
        """Test microphone functionality."""
        try:
            if not self.is_monitoring:
                self.start_audio_monitoring()
                self.update_status("Testing microphone... Speak now!")
            else:
                self.update_status("Microphone monitoring already active")
            
        except Exception as e:
            self.update_status(f"Microphone test failed: {e}")
            
    def update_level(self, level):
        """Update the level meter with audio level."""
        self.level_meter.update_level(level)
        
    def update_status(self, message):
        """Update the status label."""
        self.status_label.setText(message)
        
    def get_current_gain(self):
        """Get the current gain value."""
        return self.current_gain
        
    def set_gain(self, gain):
        """Set the gain value."""
        self.gain_slider.set_gain(gain)
        
    def get_current_device(self):
        """Get the current device."""
        return self.current_device
        
    def is_using_fallback_mode(self):
        """Check if using fallback mode."""
        return self.fallback_mode
        
    def get_gain_mode(self):
        """Get current gain control mode."""
        return "Internal" if self.fallback_mode else "System"
    
    def start_audio_monitoring(self):
        """Start monitoring audio input levels."""
        try:
            import sounddevice as sd
            import numpy as np
            
            self.is_monitoring = True
            self.audio_level = 0.0
            
            def audio_callback(indata, frames, time, status):
                if status:
                    print(f"Audio callback status: {status}")
                if self.is_monitoring:
                    # Calculate RMS level
                    rms = np.sqrt(np.mean(indata**2))
                    self.audio_level = float(rms)
            
            # Start audio stream
            self.audio_monitor = sd.InputStream(
                samplerate=44100,
                channels=1,
                dtype=np.float32,
                callback=audio_callback,
                blocksize=512
            )
            self.audio_monitor.start()
            
            # Start timer to update UI
            self.monitor_timer.start(50)  # Update every 50ms
            
            print("Audio monitoring started")
            
        except Exception as e:
            print(f"Failed to start audio monitoring: {e}")
            self.is_monitoring = False
    
    def stop_audio_monitoring(self):
        """Stop monitoring audio input levels."""
        self.is_monitoring = False
        
        if self.audio_monitor:
            self.audio_monitor.stop()
            self.audio_monitor.close()
            self.audio_monitor = None
            
        self.monitor_timer.stop()
        print("Audio monitoring stopped")
    
    def _update_audio_level(self):
        """Update the audio level meter."""
        if self.is_monitoring and hasattr(self, 'audio_level'):
            # Apply gain to the level with much higher sensitivity
            effective_gain = self.current_gain if self.fallback_mode else 1.0
            # Increase sensitivity boost from 2x to 10x for better level detection
            adjusted_level = min(1.0, self.audio_level * effective_gain * 10)  # Much higher sensitivity
            
            # Update level meter
            self.level_meter.update_level(adjusted_level)
            
            # Update status if level is significant
            if adjusted_level > 0.1:
                self.update_status(f"Audio detected: {int(adjusted_level * 100)}%")
        
    def _apply_gain_to_recorder(self, gain):
        """Apply gain setting to any active audio recorder."""
        try:
            # Convert UI gain (0.0-1.0) to recorder gain multiplier (0.1-10.0)
            # Map 0.0-1.0 to 0.1-10.0 with better sensitivity
            if gain <= 0.0:
                recorder_gain = 0.1
            elif gain <= 0.5:
                # Map 0.0-0.5 to 0.1-2.0 (more sensitive for low gains)
                recorder_gain = 0.1 + (gain * 3.8)  # 0.1 + (0.5 * 3.8) = 2.0
            else:
                # Map 0.5-1.0 to 2.0-10.0 (less sensitive for high gains)
                recorder_gain = 2.0 + ((gain - 0.5) * 16.0)  # 2.0 + (0.5 * 16.0) = 10.0
            
            # Try to find and update any active audio recorder
            # This is a bit of a hack, but necessary to connect UI to actual recording
            import sys
            import gc
            
            # Look for AudioRecorder instances in memory
            for obj in gc.get_objects():
                if hasattr(obj, '__class__') and 'AudioRecorder' in str(obj.__class__):
                    if hasattr(obj, 'set_gain'):
                        obj.set_gain(recorder_gain)
                        print(f"DEBUG: Applied gain {recorder_gain:.2f}x to AudioRecorder")
                        break
            
            # Also try to update through the microphone system if it has a recorder reference
            if hasattr(self.mic_system, 'recorder') and self.mic_system.recorder:
                self.mic_system.recorder.set_gain(recorder_gain)
                print(f"DEBUG: Applied gain {recorder_gain:.2f}x via mic_system.recorder")
                
        except Exception as e:
            print(f"DEBUG: Could not apply gain to recorder: {e}")
    
    def _on_global_gain_changed(self, gain):
        """Handle global gain change from other parts of the app."""
        if abs(gain - self.current_gain) > 0.01:  # Only update if significantly different
            self.current_gain = gain
            self.gain_slider.set_gain(gain)
            self.update_status(f"Gain updated from global manager: {int(gain * 100)}%")
    
    def _on_global_device_changed(self, device_name):
        """Handle global device change from other parts of the app."""
        self.device_combo.setCurrentText(device_name)
        self.update_status(f"Device updated from global manager: {device_name}")
    
    def cleanup(self):
        """Clean up resources."""
        self.stop_audio_monitoring()
        if hasattr(self, 'mic_system'):
            self.mic_system.cleanup()
