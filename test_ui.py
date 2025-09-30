#!/usr/bin/env python3
"""
Test script to run the UI without authentication dialog
"""

import sys
import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt

# Add the current directory to Python path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from newui.app import NewUIMainWindow

def main():
    """Main function to test the UI."""
    # Enable high DPI scaling for better display on modern screens
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    # Create the application
    app = QApplication(sys.argv)
    app.setApplicationName("Voice Analysis Tool")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Voice Analysis Lab")
    
    # Create the main window
    window = NewUIMainWindow()
    
    # Skip authentication and go directly to demo mode
    window.is_authenticated = True
    window.update_status("Demo mode")
    window.show()
    
    # Start the event loop
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
