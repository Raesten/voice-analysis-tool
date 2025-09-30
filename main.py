#!/usr/bin/env python3
"""
Voice Analysis Application - Main Entry Point

This application provides comprehensive voice analysis capabilities including:
- Real-time audio recording and playback
- Acoustic analysis using Praat and librosa
- Session management and comparison
- PDF and CSV report generation
- Interactive GUI built with PyQt5

New UI Features (when NEW_UI=true):
- Modern authentication dialog
- Guided session wizard
- Enhanced accessibility
- Improved user experience

Author: Voice Analysis Tool
Version: 1.0.0
"""

import sys
import os
import warnings
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QMenuBar, QAction, QMessageBox
from PyQt5.QtCore import Qt, pyqtSignal, QCoreApplication
from PyQt5.QtGui import QIcon

# Suppress deprecation warnings from audio libraries
warnings.filterwarnings('ignore', category=DeprecationWarning)
warnings.filterwarnings('ignore', category=FutureWarning)

# Add the current directory to Python path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Check for USE_NEW_UI flag
USE_NEW_UI = os.getenv('USE_NEW_UI', 'false').lower() == 'true'

if USE_NEW_UI:
    # Import new UI components
    from newui.app import NewUIMainWindow
    from newui.theme_tokens import apply_theme_to_app
    print("🚀 New UI enabled - Loading modern interface")
else:
    # Legacy UI has been removed - redirect to new UI
    print("⚠️  Legacy UI has been removed - redirecting to New UI")
    from newui.app import NewUIMainWindow
    from newui.theme_tokens import apply_theme_to_app
    USE_NEW_UI = True

# Import the Rose Solarized theming system
from styles.loader import use_rose_solarized, set_app_fonts
from styles.theme_tokens import ROSE_SOLAR_LIGHT




def main():
    """Main application entry point."""
    # Check if application is already running
    app = QApplication.instance()
    if app is None:
        # Enable high DPI scaling for better display on modern screens
        QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
        QCoreApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
        
        # Create the application
        app = QApplication(sys.argv)
        app.setApplicationName("Voice Analysis Tool")
        app.setApplicationVersion("1.0.0")
        app.setOrganizationName("Voice Analysis Lab")
        
        # Set Fusion style for better cross-platform consistency
        app.setStyle('Fusion')
    
    # Check for dark theme preference (can be set via environment variable)
    use_dark_theme = os.getenv('USE_DARK_THEME', 'false').lower() == 'true'
    
    # Apply the Rose Solarized theming system
    try:
        if use_dark_theme:
            print("🌙 Applying Rose Solarized dark theme")
            use_rose_solarized(app, dark=True)
        else:
            print("🌹 Applying Rose Solarized light theme")
            use_rose_solarized(app, dark=False)
    except Exception as e:
        print(f"⚠️  Warning: Failed to apply Rose Solarized theme: {e}")
        print("   Falling back to default system theme")
    
    # Create and show the new UI window
    window = NewUIMainWindow()
    window.show()
    
    # Start the event loop
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
