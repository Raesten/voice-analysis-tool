#!/usr/bin/env python3
"""
Test script to demonstrate soft shadows and rounded corners on panels and buttons.
"""

import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, QLabel
from PyQt5.QtCore import Qt

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from newui.primitives import Panel, PrimaryButton, SecondaryButton, LinkButton
from newui.theme_tokens import apply_theme_to_app


class ShadowTestWindow(QMainWindow):
    """Test window to demonstrate shadows and rounded corners."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Shadow & Rounded Corners Test")
        self.setGeometry(100, 100, 800, 600)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(30)
        
        # Title
        title = QLabel("Shadow & Rounded Corners Demo")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50; margin: 20px 0;")
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)
        
        # Create panels with different variants
        self.create_panel_demo(main_layout)
        
        # Create buttons demo
        self.create_button_demo(main_layout)
        
        # Add stretch
        main_layout.addStretch()
    
    def create_panel_demo(self, parent_layout):
        """Create panels with different shadow variants."""
        # Panel demo section
        panel_section = QLabel("Panel Variants with Shadows:")
        panel_section.setStyleSheet("font-size: 18px; font-weight: bold; color: #34495e; margin: 20px 0 10px 0;")
        parent_layout.addWidget(panel_section)
        
        # Create horizontal layout for panels
        panels_layout = QHBoxLayout()
        panels_layout.setSpacing(20)
        
        # Default panel
        default_panel = Panel("Default Panel", variant="default")
        default_panel.add_widget(QLabel("This is a default panel\nwith subtle shadow"))
        panels_layout.addWidget(default_panel)
        
        # Elevated panel
        elevated_panel = Panel("Elevated Panel", variant="elevated")
        elevated_panel.add_widget(QLabel("This is an elevated panel\nwith stronger shadow"))
        panels_layout.addWidget(elevated_panel)
        
        # Outlined panel
        outlined_panel = Panel("Outlined Panel", variant="outlined")
        outlined_panel.add_widget(QLabel("This is an outlined panel\nwith border and shadow"))
        panels_layout.addWidget(outlined_panel)
        
        # Filled panel
        filled_panel = Panel("Filled Panel", variant="filled")
        filled_panel.add_widget(QLabel("This is a filled panel\nwith background and shadow"))
        panels_layout.addWidget(filled_panel)
        
        parent_layout.addLayout(panels_layout)
    
    def create_button_demo(self, parent_layout):
        """Create buttons with shadows and rounded corners."""
        # Button demo section
        button_section = QLabel("Button Variants with Shadows & Rounded Corners:")
        button_section.setStyleSheet("font-size: 18px; font-weight: bold; color: #34495e; margin: 20px 0 10px 0;")
        parent_layout.addWidget(button_section)
        
        # Create horizontal layout for buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(20)
        
        # Primary button
        primary_btn = PrimaryButton("Primary Button", size="medium")
        buttons_layout.addWidget(primary_btn)
        
        # Secondary button
        secondary_btn = SecondaryButton("Secondary Button", size="medium")
        buttons_layout.addWidget(secondary_btn)
        
        # Link button
        link_btn = LinkButton("Link Button", size="medium")
        buttons_layout.addWidget(link_btn)
        
        parent_layout.addLayout(buttons_layout)
        
        # Add another row of buttons with different sizes
        buttons_layout2 = QHBoxLayout()
        buttons_layout2.setSpacing(20)
        
        # Small button
        small_btn = PrimaryButton("Small", size="small")
        buttons_layout2.addWidget(small_btn)
        
        # Large button
        large_btn = PrimaryButton("Large Button", size="large")
        buttons_layout2.addWidget(large_btn)
        
        parent_layout.addLayout(buttons_layout2)


def main():
    """Main function to run the test."""
    # Enable high DPI scaling
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    # Create application
    app = QApplication(sys.argv)
    app.setApplicationName("Shadow & Rounded Corners Test")
    
    # Apply theme
    apply_theme_to_app(app)
    
    # Create and show window
    window = ShadowTestWindow()
    window.show()
    
    # Run application
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
