"""
Microphone Setup Step for Session Wizard

This step allows users to configure microphone settings before starting
a voice therapy session.
"""

import sys
import os
from PyQt5.QtWidgets import (QWizardPage, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QGroupBox, QMessageBox, QWidget)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QPixmap

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from ..primitives.microphone_control import MicrophoneControlWidget
from ..primitives import Header, PrimaryButton, SecondaryButton, Panel
from newui.theme_tokens import get_theme_tokens
from styles.effects import apply_shadow
from core.audio.global_microphone_manager import get_global_microphone_manager


class MicrophoneSetupStep(QWizardPage):
    """
    Microphone setup step for the session wizard.
    
    Allows users to:
    - Select microphone device
    - Adjust microphone gain
    - Test microphone functionality
    - Configure AGC settings
    """
    
    # Signals
    microphone_configured = pyqtSignal(dict)  # configuration data
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.mic_control = None
        self.test_timer = None
        self.is_testing = False
        self.global_manager = get_global_microphone_manager()
        
        self.init_ui()
        self.setup_connections()
        
    def init_ui(self):
        """Initialize the user interface."""
        self.setTitle("Microphone Setup")
        self.setSubTitle("Configure your microphone settings for optimal recording quality")
        
        # Main layout
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 20, 40, 20)
        
        # Header
        header = Header("🎤 Microphone Configuration")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)
        
        # Description
        desc_label = QLabel(
            "Before starting your voice therapy session, please configure your microphone settings. "
            "This ensures optimal recording quality and accurate analysis results."
        )
        desc_label.setObjectName("DescriptionText")
        desc_label.setWordWrap(True)
        desc_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(desc_label)
        
        # Microphone control widget
        self.mic_control = MicrophoneControlWidget()
        self.mic_control.setObjectName("MicrophoneControl")
        layout.addWidget(self.mic_control)
        
        # Test section
        test_group = QGroupBox("Microphone Test")
        test_group.setObjectName("TestGroup")
        test_layout = QVBoxLayout(test_group)
        
        # Test instructions
        test_instructions = QLabel(
            "Click 'Test Microphone' and speak into your microphone. "
            "The level meter should show activity when you speak."
        )
        test_instructions.setObjectName("TestInstructions")
        test_instructions.setWordWrap(True)
        test_layout.addWidget(test_instructions)
        
        # Test button
        test_layout_buttons = QHBoxLayout()
        test_layout_buttons.addStretch()
        
        self.test_btn = PrimaryButton("🎤 Test Microphone")
        self.test_btn.setObjectName("TestButton")
        self.test_btn.clicked.connect(self._test_microphone)
        test_layout_buttons.addWidget(self.test_btn)
        
        self.stop_test_btn = SecondaryButton("⏹️ Stop Test")
        self.stop_test_btn.setObjectName("StopTestButton")
        self.stop_test_btn.clicked.connect(self._stop_test)
        self.stop_test_btn.setEnabled(False)
        test_layout_buttons.addWidget(self.stop_test_btn)
        
        test_layout_buttons.addStretch()
        test_layout.addLayout(test_layout_buttons)
        
        # Test status
        self.test_status = QLabel("Ready to test")
        self.test_status.setObjectName("TestStatus")
        self.test_status.setAlignment(Qt.AlignCenter)
        test_layout.addWidget(self.test_status)
        
        layout.addWidget(test_group)
        
        # Instructions panel
        instructions_panel = Panel()
        instructions_layout = QVBoxLayout(instructions_panel)
        
        instructions_title = QLabel("💡 Tips for Best Results")
        instructions_title.setObjectName("InstructionsTitle")
        instructions_title.setFont(QFont("Arial", 12, QFont.Bold))
        instructions_layout.addWidget(instructions_title)
        
        tips = [
            "• Position yourself 6-12 inches from the microphone",
            "• Speak at a normal volume level",
            "• Ensure the microphone gain is set appropriately (not too high or low)",
            "• Test in a quiet environment for best results",
            "• Use a good quality microphone if possible"
        ]
        
        for tip in tips:
            tip_label = QLabel(tip)
            tip_label.setObjectName("TipText")
            tip_label.setWordWrap(True)
            instructions_layout.addWidget(tip_label)
            
        layout.addWidget(instructions_panel)
        
        # Apply styling
        self.apply_styling()
        
    def apply_styling(self):
        """Apply custom styling to the step."""
        self.setStyleSheet("""
            QLabel[objectName="DescriptionText"] {
                font-size: 14px;
                color: #6c757d;
                margin: 10px 0;
            }
            QGroupBox[objectName="TestGroup"] {
                font-weight: bold;
                border: 2px solid #dee2e6;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox[objectName="TestGroup"]::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QLabel[objectName="TestInstructions"] {
                font-size: 13px;
                color: #495057;
                margin: 5px 0;
            }
            QLabel[objectName="TestStatus"] {
                font-size: 12px;
                color: #6c757d;
                font-style: italic;
                margin: 5px 0;
            }
            QLabel[objectName="InstructionsTitle"] {
                color: #007bff;
                margin-bottom: 10px;
            }
            QLabel[objectName="TipText"] {
                font-size: 12px;
                color: #495057;
                margin: 2px 0;
            }
        """)
        
    def setup_connections(self):
        """Setup signal connections."""
        if self.mic_control:
            self.mic_control.gain_changed.connect(self._on_gain_changed)
            self.mic_control.device_changed.connect(self._on_device_changed)
            
    def _test_microphone(self):
        """Start microphone testing."""
        if self.is_testing:
            return
            
        try:
            self.is_testing = True
            self.test_btn.setEnabled(False)
            self.stop_test_btn.setEnabled(True)
            self.test_status.setText("Testing microphone... Speak now!")
            
            # Use real audio monitoring from the microphone control widget
            if self.mic_control:
                self.mic_control.start_audio_monitoring()
                # Connect to the microphone control's level updates
                self.mic_control.level_meter.level_bar.valueChanged.connect(self._on_real_level_changed)
            
        except Exception as e:
            self.test_status.setText(f"Test failed: {e}")
            self._stop_test()
            
    def _stop_test(self):
        """Stop microphone testing."""
        self.is_testing = False
        self.test_btn.setEnabled(True)
        self.stop_test_btn.setEnabled(False)
        
        # Stop real audio monitoring
        if self.mic_control:
            self.mic_control.stop_audio_monitoring()
            # Disconnect from level updates
            try:
                self.mic_control.level_meter.level_bar.valueChanged.disconnect(self._on_real_level_changed)
            except:
                pass  # Ignore if not connected
            
        self.test_status.setText("Test completed")
        
    def _on_real_level_changed(self, level_value):
        """Handle real level changes from the microphone control widget."""
        if self.is_testing:
            # Update status with real level
            level_percent = int(level_value)
            self.test_status.setText(f"Level: {level_percent}% - Keep speaking!")
            
            # Provide feedback based on level
            if level_percent > 80:
                self.test_status.setText(f"Level: {level_percent}% - Too loud! Lower your voice")
            elif level_percent > 50:
                self.test_status.setText(f"Level: {level_percent}% - Good level! Keep speaking")
            elif level_percent > 10:
                self.test_status.setText(f"Level: {level_percent}% - Speak louder")
            else:
                self.test_status.setText(f"Level: {level_percent}% - Speak into the microphone")
    
    def _update_test_status(self):
        """Update test status during microphone testing."""
        # This method is now replaced by _on_real_level_changed
        # but kept for compatibility
        pass
        
    def _on_gain_changed(self, gain):
        """Handle microphone gain change."""
        print(f"Microphone gain changed to: {int(gain * 100)}%")
        
    def _on_device_changed(self, device_name):
        """Handle microphone device change."""
        print(f"Microphone device changed to: {device_name}")
        
    def validatePage(self):
        """Validate the page before proceeding."""
        try:
            # Get current microphone configuration
            config = {
                'device_id': self.mic_control.get_current_device(),
                'gain': self.mic_control.get_current_gain(),
                'tested': not self.is_testing  # Only valid if not currently testing
            }
            
            # Update global manager with the configuration
            self.global_manager.update_settings(config)
            
            # Mark as tested if not currently testing
            if not self.is_testing:
                self.global_manager.mark_as_tested(True)
            
            # Emit configuration
            self.microphone_configured.emit(config)
            
            # Show confirmation
            QMessageBox.information(
                self, 
                "Microphone Configured", 
                "Microphone settings have been saved globally and will apply to all sessions. You can now proceed to the next step."
            )
            
            return True
            
        except Exception as e:
            QMessageBox.warning(
                self, 
                "Configuration Error", 
                f"Failed to save microphone configuration: {e}"
            )
            return False
            
    def cleanup(self):
        """Clean up resources."""
        if self.is_testing:
            self._stop_test()
            
        if self.mic_control:
            # Stop audio monitoring before cleanup
            self.mic_control.stop_audio_monitoring()
            self.mic_control.cleanup()
            
    def nextId(self):
        """Return the next page ID."""
        # This would typically be the first exercise step
        return 1  # Assuming the next step is the first exercise
