#!/usr/bin/env python3
"""
Test script to verify wizard button hover effects.
"""

import sys
import os
from PyQt5.QtWidgets import QApplication, QWizard, QWizardPage, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from newui.session_wizard.session_wizard import SessionWizard

class SimpleWizardTest(QWizard):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Wizard Button Hover Test")
        self.setGeometry(100, 100, 600, 400)
        
        # Load global button styles
        self.load_global_button_styles()
        
        # Add pages
        page1 = QWizardPage()
        page1.setTitle("Page 1")
        page1.setSubTitle("Test Back/Next button hover effects")
        layout1 = QVBoxLayout(page1)
        layout1.addWidget(QLabel("Hover over the Back/Next buttons below to see the effect"))
        self.addPage(page1)
        
        page2 = QWizardPage()
        page2.setTitle("Page 2")
        page2.setSubTitle("Continue testing button hover effects")
        layout2 = QVBoxLayout(page2)
        layout2.addWidget(QLabel("You can navigate between pages to test all buttons"))
        self.addPage(page2)
        
        page3 = QWizardPage()
        page3.setTitle("Page 3")
        page3.setSubTitle("Final page - test Finish button")
        layout3 = QVBoxLayout(page3)
        layout3.addWidget(QLabel("Test the Finish button hover effect"))
        self.addPage(page3)
    
    def load_global_button_styles(self):
        """Load global button hover effects."""
        app = QApplication.instance()
        if app:
            hover_qss_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "styles", "hover_effects_only.qss")
            if os.path.exists(hover_qss_path):
                with open(hover_qss_path, 'r', encoding='utf-8') as f:
                    hover_qss = f.read()
                # Append to existing stylesheet instead of replacing
                current_style = app.styleSheet()
                app.setStyleSheet(current_style + "\n" + hover_qss)

def main():
    app = QApplication(sys.argv)
    wizard = SimpleWizardTest()
    wizard.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
