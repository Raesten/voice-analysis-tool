#!/usr/bin/env python3
"""
Example usage of the CollapsibleSection widget.

This demonstrates how to integrate the CollapsibleSection widget
into your PyQt5 applications.
"""

import sys
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QLineEdit
from PyQt5.QtCore import Qt

from collapsible_section import CollapsibleSection


class ExampleWindow(QWidget):
    """Example window demonstrating CollapsibleSection usage."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("CollapsibleSection Usage Example")
        self.setGeometry(100, 100, 500, 700)
        
        self._setup_ui()
        self._connect_signals()
    
    def _setup_ui(self):
        """Set up the user interface."""
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        # Create collapsible sections
        self._create_user_info_section(layout)
        self._create_settings_section(layout)
        self._create_advanced_section(layout)
        
        # Add some spacing
        layout.addStretch()
    
    def _create_user_info_section(self, parent_layout):
        """Create user information section."""
        # Create content for user info
        user_content = QWidget()
        user_layout = QVBoxLayout(user_content)
        
        # Name field
        name_label = QLabel("Name:")
        name_input = QLineEdit()
        name_input.setPlaceholderText("Enter your name")
        user_layout.addWidget(name_label)
        user_layout.addWidget(name_input)
        
        # Email field
        email_label = QLabel("Email:")
        email_input = QLineEdit()
        email_input.setPlaceholderText("Enter your email")
        user_layout.addWidget(email_label)
        user_layout.addWidget(email_input)
        
        # Create collapsible section
        self.user_section = CollapsibleSection("User Information", start_open=True)
        self.user_section.setContent(user_content)
        self.user_section.apply_dark_mode_styling()
        
        parent_layout.addWidget(self.user_section)
    
    def _create_settings_section(self, parent_layout):
        """Create settings section."""
        # Create content for settings
        settings_content = QWidget()
        settings_layout = QVBoxLayout(settings_content)
        
        # Theme selection
        theme_label = QLabel("Theme:")
        theme_button = QPushButton("Dark Mode")
        settings_layout.addWidget(theme_label)
        settings_layout.addWidget(theme_button)
        
        # Language selection
        lang_label = QLabel("Language:")
        lang_button = QPushButton("English")
        settings_layout.addWidget(lang_label)
        settings_layout.addWidget(lang_button)
        
        # Create collapsible section
        self.settings_section = CollapsibleSection("Settings", start_open=False)
        self.settings_section.setContent(settings_content)
        self.settings_section.apply_dark_mode_styling()
        
        parent_layout.addWidget(self.settings_section)
    
    def _create_advanced_section(self, parent_layout):
        """Create advanced options section."""
        # Create content for advanced options
        advanced_content = QWidget()
        advanced_layout = QVBoxLayout(advanced_content)
        
        # Debug mode
        debug_label = QLabel("Debug Mode:")
        debug_button = QPushButton("Enable Debug")
        advanced_layout.addWidget(debug_label)
        advanced_layout.addWidget(debug_button)
        
        # Logging level
        log_label = QLabel("Logging Level:")
        log_button = QPushButton("Info")
        advanced_layout.addWidget(log_label)
        advanced_layout.addWidget(log_button)
        
        # Create collapsible section
        self.advanced_section = CollapsibleSection("Advanced Options", start_open=False)
        self.advanced_section.setContent(advanced_content)
        self.advanced_section.apply_dark_mode_styling()
        
        parent_layout.addWidget(self.advanced_section)
    
    def _connect_signals(self):
        """Connect widget signals."""
        # Connect section toggle signals
        self.user_section.toggled.connect(self._on_section_toggled)
        self.settings_section.toggled.connect(self._on_section_toggled)
        self.advanced_section.toggled.connect(self._on_section_toggled)
    
    def _on_section_toggled(self, is_open):
        """Handle section toggle events."""
        section_name = self.sender().title_label.text()
        state = "opened" if is_open else "closed"
        print(f"Section '{section_name}' was {state}")


def main():
    """Main function to run the example."""
    app = QApplication(sys.argv)
    
    # Create and show the example window
    window = ExampleWindow()
    window.show()
    
    # Run the application
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
