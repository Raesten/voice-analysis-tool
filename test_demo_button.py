#!/usr/bin/env python3
"""
Test script to verify demo button ghost pill styling.
"""

import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel
from PyQt5.QtCore import Qt

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from newui.primitives.buttons import LinkButton

class DemoButtonTest(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Demo Button Ghost Pill Test")
        self.setGeometry(100, 100, 400, 200)
        
        # Load global stylesheet
        self.load_global_styles()
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Add instructions
        layout.addWidget(QLabel("Hover over the demo button below to see the ghost pill effect:"))
        
        # Create demo button with ghost pill styling
        self.demo_button = LinkButton("Try Demo Mode")
        self.demo_button.setObjectName("demoModeButton")
        layout.addWidget(self.demo_button)
        
        # Add regular link button for comparison
        layout.addWidget(QLabel("Regular link button for comparison:"))
        regular_link = LinkButton("Regular Link")
        layout.addWidget(regular_link)
        
        layout.addStretch()
    
    def load_global_styles(self):
        """Load global stylesheet with hover effects."""
        app = QApplication.instance()
        if app:
            hover_qss_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "styles", "hover_effects_only.qss")
            if os.path.exists(hover_qss_path):
                with open(hover_qss_path, 'r', encoding='utf-8') as f:
                    hover_qss = f.read()
                app.setStyleSheet(hover_qss)

def main():
    app = QApplication(sys.argv)
    window = DemoButtonTest()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
