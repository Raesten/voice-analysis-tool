"""
Microphone Settings Button Component

A reusable button component that opens the global microphone settings dialog
from any exercise page.
"""

import sys
import os
from PyQt5.QtWidgets import (QPushButton, QDialog, QVBoxLayout, QHBoxLayout, 
                             QLabel, QDialogButtonBox, QWidget)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

# Add core directory to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'core'))

from .microphone_control import MicrophoneControlWidget
from core.audio.global_microphone_manager import get_global_microphone_manager


class MicrophoneSettingsDialog(QDialog):
    """
    Dialog for accessing global microphone settings.
    
    This dialog provides access to the full microphone control widget
    and applies changes globally across the application.
    """
    
    # Signals
    settings_changed = pyqtSignal(dict)  # Emitted when settings change
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.global_manager = get_global_microphone_manager()
        self.mic_control = None
        
        self.init_ui()
        self.setup_connections()
        
    def init_ui(self):
        """Initialize the dialog UI."""
        self.setWindowTitle("Microphone Settings")
        self.setModal(True)
        self.resize(500, 600)
        
        # Main layout
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header = QLabel("🎤 Global Microphone Settings")
        header.setAlignment(Qt.AlignCenter)
        header.setFont(QFont("Arial", 16, QFont.Bold))
        header.setObjectName("DialogHeader")
        layout.addWidget(header)
        
        # Description
        desc = QLabel(
            "Configure your microphone settings here. Changes will apply globally "
            "to all exercise pages and recording sessions."
        )
        desc.setWordWrap(True)
        desc.setAlignment(Qt.AlignCenter)
        desc.setObjectName("DialogDescription")
        layout.addWidget(desc)
        
        # Microphone control widget
        self.mic_control = MicrophoneControlWidget()
        self.mic_control.setObjectName("MicrophoneControl")
        layout.addWidget(self.mic_control)
        
        # Button box
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        # Apply styling
        self.apply_styling()
        
    def apply_styling(self):
        """Apply custom styling to the dialog."""
        self.setStyleSheet("""
            QDialog {
                background-color: rgb(253, 246, 227);
                color: rgb(7, 54, 66);
            }
            QLabel[objectName="DialogHeader"] {
                color: rgb(211, 54, 130);
                margin-bottom: 10px;
                font-weight: bold;
            }
            QLabel[objectName="DialogDescription"] {
                color: rgb(88, 110, 117);
                font-size: 12px;
                margin-bottom: 15px;
            }
            QDialogButtonBox {
                margin-top: 20px;
            }
            QDialogButtonBox QPushButton {
                background-color: rgb(42, 161, 152);
                color: rgb(255, 255, 255);
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                min-width: 80px;
            }
            QDialogButtonBox QPushButton:hover {
                background-color: rgb(38, 139, 210);
            }
            QDialogButtonBox QPushButton:pressed {
                background-color: rgb(7, 54, 66);
            }
            QDialogButtonBox QPushButton[text="Cancel"] {
                background-color: rgb(147, 161, 161);
            }
            QDialogButtonBox QPushButton[text="Cancel"]:hover {
                background-color: rgb(88, 110, 117);
            }
        """)
        
    def setup_connections(self):
        """Setup signal connections."""
        if self.mic_control:
            self.mic_control.gain_changed.connect(self._on_gain_changed)
            self.mic_control.device_changed.connect(self._on_device_changed)
            self.mic_control.settings_opened.connect(self._on_settings_opened)
            
    def _on_gain_changed(self, gain):
        """Handle gain change."""
        print(f"Microphone gain changed to: {int(gain * 100)}%")
        
    def _on_device_changed(self, device_name):
        """Handle device change."""
        print(f"Microphone device changed to: {device_name}")
        
    def _on_settings_opened(self):
        """Handle system settings opened."""
        print("System microphone settings opened")
        
    def accept(self):
        """Handle dialog acceptance."""
        # Settings are already applied globally through the microphone control widget
        # Just emit the change signal
        current_settings = self.global_manager.get_settings()
        self.settings_changed.emit(current_settings)
        super().accept()
        
    def cleanup(self):
        """Clean up resources."""
        if self.mic_control:
            self.mic_control.cleanup()


class MicrophoneSettingsButton(QPushButton):
    """
    A reusable button component for accessing microphone settings.
    
    This button opens the microphone settings dialog and provides
    visual feedback about the current microphone status.
    """
    
    # Signals
    settings_opened = pyqtSignal()  # Emitted when settings dialog is opened
    settings_changed = pyqtSignal(dict)  # Emitted when settings change
    
    def __init__(self, parent=None, button_text="🎤 Mic Settings"):
        super().__init__(button_text, parent)
        self.global_manager = get_global_microphone_manager()
        self.settings_dialog = None
        
        self.init_ui()
        self.setup_connections()
        self.update_button_status()
        
    def init_ui(self):
        """Initialize the button UI."""
        self.setObjectName("MicrophoneSettingsButton")
        self.setToolTip("Open microphone settings (applies globally)")
        self.clicked.connect(self.open_settings)
        
        # Apply styling
        self.apply_styling()
        
    def apply_styling(self):
        """Apply custom styling to the button."""
        self.setStyleSheet("""
            QPushButton[objectName="MicrophoneSettingsButton"] {
                background-color: rgb(147, 161, 161);
                color: rgb(255, 255, 255);
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 12px;
                min-width: 120px;
            }
            QPushButton[objectName="MicrophoneSettingsButton"]:hover {
                background-color: rgb(88, 110, 117);
            }
            QPushButton[objectName="MicrophoneSettingsButton"]:pressed {
                background-color: rgb(7, 54, 66);
            }
            QPushButton[objectName="MicrophoneSettingsButton"]:disabled {
                background-color: rgb(147, 161, 161);
                color: rgb(88, 110, 117);
            }
        """)
        
    def setup_connections(self):
        """Setup signal connections."""
        # Connect to global manager changes
        self.global_manager.gain_changed.connect(self._on_global_gain_changed)
        self.global_manager.device_changed.connect(self._on_global_device_changed)
        
    def open_settings(self):
        """Open the microphone settings dialog."""
        try:
            if self.settings_dialog is None:
                self.settings_dialog = MicrophoneSettingsDialog(self)
                self.settings_dialog.settings_changed.connect(self._on_settings_changed)
                self.settings_dialog.finished.connect(self._on_dialog_finished)
            
            # Show the dialog
            self.settings_dialog.show()
            self.settings_dialog.raise_()
            self.settings_dialog.activateWindow()
            
            self.settings_opened.emit()
            
        except Exception as e:
            print(f"Error opening microphone settings: {e}")
            
    def _on_settings_changed(self, settings):
        """Handle settings change from dialog."""
        self.settings_changed.emit(settings)
        self.update_button_status()
        
    def _on_dialog_finished(self, result):
        """Handle dialog finished."""
        if result == QDialog.Accepted:
            print("Microphone settings saved")
        else:
            print("Microphone settings cancelled")
            
    def _on_global_gain_changed(self, gain):
        """Handle global gain change."""
        self.update_button_status()
        
    def _on_global_device_changed(self, device_name):
        """Handle global device change."""
        self.update_button_status()
        
    def update_button_status(self):
        """Update button status based on current settings."""
        try:
            settings = self.global_manager.get_settings()
            device_name = settings.get('device_name', 'Unknown')
            gain = settings.get('gain', 0.5)
            tested = settings.get('tested', False)
            
            # Update tooltip with current status
            status_text = f"Current: {device_name} ({int(gain * 100)}% gain)"
            if tested:
                status_text += " ✓ Tested"
            else:
                status_text += " ⚠ Not tested"
                
            self.setToolTip(f"Open microphone settings (applies globally)\n{status_text}")
            
            # Update button text to show current gain
            self.setText(f"🎤 Mic ({int(gain * 100)}%)")
            
        except Exception as e:
            print(f"Error updating button status: {e}")
            self.setToolTip("Open microphone settings (applies globally)")
            self.setText("🎤 Mic Settings")
            
    def cleanup(self):
        """Clean up resources."""
        if self.settings_dialog:
            self.settings_dialog.cleanup()
            self.settings_dialog = None
