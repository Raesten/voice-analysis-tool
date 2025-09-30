#!/usr/bin/env python3
"""
Test script for microphone gain functionality

This script demonstrates the microphone system settings and gain control features.
"""

import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton, QLabel, QMessageBox
from PyQt5.QtCore import QTimer, Qt

# Add core directory to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'core'))

from core.audio.microphone_system import MicrophoneSystemSettings
from newui.primitives.microphone_control import MicrophoneControlWidget


class MicrophoneTestWindow(QMainWindow):
    """Test window for microphone gain functionality."""
    
    def __init__(self):
        super().__init__()
        self.mic_system = MicrophoneSystemSettings()
        self.init_ui()
        
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Microphone Gain Test")
        self.setGeometry(100, 100, 600, 500)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("🎤 Microphone Gain Control Test")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #007bff;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Description
        desc = QLabel(
            "This test demonstrates the microphone gain control functionality. "
            "You can adjust the system microphone gain and test different devices."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #6c757d; margin: 10px 0;")
        layout.addWidget(desc)
        
        # Microphone control widget
        self.mic_control = MicrophoneControlWidget()
        layout.addWidget(self.mic_control)
        
        # Test buttons
        button_layout = QVBoxLayout()
        
        # System info button
        info_btn = QPushButton("📊 Show System Info")
        info_btn.clicked.connect(self.show_system_info)
        button_layout.addWidget(info_btn)
        
        # Test gain button
        test_gain_btn = QPushButton("🔊 Test Gain Control")
        test_gain_btn.clicked.connect(self.test_gain_control)
        button_layout.addWidget(test_gain_btn)
        
        # Open system settings button
        settings_btn = QPushButton("⚙️ Open System Settings")
        settings_btn.clicked.connect(self.open_system_settings)
        button_layout.addWidget(settings_btn)
        
        layout.addLayout(button_layout)
        
        # Status label
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("color: #28a745; font-style: italic;")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)
        
        # Connect signals
        self.mic_control.gain_changed.connect(self.on_gain_changed)
        self.mic_control.device_changed.connect(self.on_device_changed)
        
    def show_system_info(self):
        """Show system microphone information."""
        try:
            info = self.mic_system.get_system_info()
            
            info_text = "System Microphone Information:\n\n"
            for key, value in info.items():
                if key == 'available_devices':
                    info_text += f"{key}: {len(value)} devices\n"
                    for i, device in enumerate(value):
                        info_text += f"  {i+1}. {device['name']} (ID: {device['id']})\n"
                else:
                    info_text += f"{key}: {value}\n"
            
            QMessageBox.information(self, "System Info", info_text)
            
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to get system info: {e}")
            
    def test_gain_control(self):
        """Test gain control functionality."""
        try:
            # Get current gain
            current_gain = self.mic_system.get_microphone_gain()
            if current_gain is not None:
                self.status_label.setText(f"Current gain: {int(current_gain * 100)}%")
                
                # Test setting different gain values
                test_gains = [0.25, 0.5, 0.75, 1.0]
                for gain in test_gains:
                    if self.mic_system.set_microphone_gain(gain):
                        self.status_label.setText(f"Set gain to {int(gain * 100)}%")
                        QApplication.processEvents()  # Update UI
                        QTimer.singleShot(1000, lambda: None)  # Wait 1 second
                    else:
                        self.status_label.setText(f"Failed to set gain to {int(gain * 100)}%")
                        break
                        
                # Restore original gain
                if current_gain is not None:
                    self.mic_system.set_microphone_gain(current_gain)
                    self.status_label.setText(f"Restored gain to {int(current_gain * 100)}%")
            else:
                self.status_label.setText("Could not get current gain")
                
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Gain test failed: {e}")
            
    def open_system_settings(self):
        """Open system audio settings."""
        if self.mic_system.open_system_audio_settings():
            self.status_label.setText("System settings opened")
        else:
            self.status_label.setText("Failed to open system settings")
            
    def on_gain_changed(self, gain):
        """Handle gain change."""
        self.status_label.setText(f"Gain changed to {int(gain * 100)}%")
        
    def on_device_changed(self, device_name):
        """Handle device change."""
        self.status_label.setText(f"Device changed to {device_name}")
        
    def closeEvent(self, event):
        """Handle window close event."""
        if hasattr(self, 'mic_control'):
            self.mic_control.cleanup()
        if hasattr(self, 'mic_system'):
            self.mic_system.cleanup()
        event.accept()


def main():
    """Main function to run the test."""
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName("Microphone Gain Test")
    app.setApplicationVersion("1.0")
    
    # Create and show window
    window = MicrophoneTestWindow()
    window.show()
    
    # Run application
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
