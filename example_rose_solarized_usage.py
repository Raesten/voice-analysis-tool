#!/usr/bin/env python3
"""
Example demonstrating Rose Solarized theming system usage.

This script shows how to apply CSS classes to widgets for styling
with the Rose Solarized theme in the Voice Analysis Application.
"""

import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QGroupBox, 
                             QLineEdit, QComboBox, QProgressBar, QTabWidget,
                             QScrollArea, QTextEdit)
from PyQt5.QtCore import Qt

# Add the current directory to Python path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from styles.loader import use_rose_solarized
from util.styleclass import (add_class, apply_panel_style, apply_primary_button_style, 
                           apply_ghost_button_style, apply_title_style, apply_subtitle_style)


class RoseSolarizedExamplePage(QMainWindow):
    """Example page showing Rose Solarized theming system usage."""
    
    def __init__(self):
        super().__init__()
        self.is_dark = False
        self.init_ui()
        
    def init_ui(self):
        """Initialize the user interface with Rose Solarized styling."""
        self.setWindowTitle("Rose Solarized Theme Example - Voice Analysis Tool")
        self.setGeometry(100, 100, 1000, 700)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create main layout
        main_layout = QVBoxLayout(central_widget)
        
        # Add title
        title = QLabel("Voice Analysis Application - Rose Solarized Theme Demo")
        apply_title_style(title)
        main_layout.addWidget(title)
        
        # Add subtitle
        subtitle = QLabel("Demonstrating the Rose Solarized theming system with beautiful rose primary colors")
        apply_subtitle_style(subtitle)
        main_layout.addWidget(subtitle)
        
        # Create theme toggle button
        self.theme_toggle = QPushButton("Switch to Dark Theme")
        apply_primary_button_style(self.theme_toggle)
        self.theme_toggle.clicked.connect(self.toggle_theme)
        main_layout.addWidget(self.theme_toggle)
        
        # Create audio recording section
        self.create_audio_section(main_layout)
        
        # Create analysis section
        self.create_analysis_section(main_layout)
        
        # Create controls section
        self.create_controls_section(main_layout)
        
        # Add some spacing
        main_layout.addStretch()
        
    def create_audio_section(self, layout):
        """Create the audio recording section with Rose Solarized styling."""
        # Audio Group Box
        self.audioGroupBox = QGroupBox("Audio Recording")
        apply_panel_style(self.audioGroupBox)  # Apply panel styling
        audio_layout = QVBoxLayout(self.audioGroupBox)
        
        # Recording controls
        controls_layout = QHBoxLayout()
        
        # Record button
        self.recordBtn = QPushButton("🎤 Start Recording")
        apply_primary_button_style(self.recordBtn)  # Apply primary button styling
        controls_layout.addWidget(self.recordBtn)
        
        # Stop button
        self.stopBtn = QPushButton("⏹ Stop Recording")
        apply_ghost_button_style(self.stopBtn)  # Apply ghost button styling
        controls_layout.addWidget(self.stopBtn)
        
        # Playback button
        self.playbackBtn = QPushButton("▶ Playback")
        apply_ghost_button_style(self.playbackBtn)
        controls_layout.addWidget(self.playbackBtn)
        
        audio_layout.addLayout(controls_layout)
        
        # Audio level indicator
        self.audioLevel = QProgressBar()
        self.audioLevel.setValue(45)
        audio_layout.addWidget(self.audioLevel)
        
        # Audio info
        audio_info = QLabel("Ready to record - Click 'Start Recording' to begin")
        add_class(audio_info, 'caption')  # Apply caption styling
        audio_layout.addWidget(audio_info)
        
        layout.addWidget(self.audioGroupBox)
        
    def create_analysis_section(self, layout):
        """Create the analysis section with Rose Solarized styling."""
        # Analysis Group Box
        self.analysisGroupBox = QGroupBox("Voice Analysis")
        apply_panel_style(self.analysisGroupBox)  # Apply panel styling
        analysis_layout = QVBoxLayout(self.analysisGroupBox)
        
        # Analysis controls
        controls_layout = QHBoxLayout()
        
        # Analysis type selection
        analysis_type_label = QLabel("Analysis Type:")
        controls_layout.addWidget(analysis_type_label)
        
        self.analysisCombo = QComboBox()
        self.analysisCombo.addItems(["Basic Analysis", "Advanced Analysis", "Real-time Analysis"])
        controls_layout.addWidget(self.analysisCombo)
        
        # Run analysis button
        self.runAnalysisBtn = QPushButton("🔍 Run Analysis")
        apply_primary_button_style(self.runAnalysisBtn)  # Apply primary button styling
        controls_layout.addWidget(self.runAnalysisBtn)
        
        analysis_layout.addLayout(controls_layout)
        
        # Analysis results area
        self.resultsArea = QTextEdit()
        self.resultsArea.setPlaceholderText("Analysis results will appear here...")
        self.resultsArea.setMaximumHeight(150)
        analysis_layout.addWidget(self.resultsArea)
        
        # Analysis status
        analysis_status = QLabel("No analysis performed yet")
        add_class(analysis_status, 'caption')  # Apply caption styling
        analysis_layout.addWidget(analysis_status)
        
        layout.addWidget(self.analysisGroupBox)
        
    def create_controls_section(self, layout):
        """Create the controls section with Rose Solarized styling."""
        # Controls Group Box
        self.controlsGroupBox = QGroupBox("Session Controls")
        apply_panel_style(self.controlsGroupBox)  # Apply panel styling
        controls_layout = QVBoxLayout(self.controlsGroupBox)
        
        # Session info
        session_info_layout = QHBoxLayout()
        
        session_id_label = QLabel("Session ID:")
        session_info_layout.addWidget(session_id_label)
        
        self.sessionIdInput = QLineEdit()
        self.sessionIdInput.setPlaceholderText("Enter session ID...")
        session_info_layout.addWidget(self.sessionIdInput)
        
        controls_layout.addLayout(session_info_layout)
        
        # Control buttons
        button_layout = QHBoxLayout()
        
        # Save session button
        self.saveSessionBtn = QPushButton("💾 Save Session")
        apply_primary_button_style(self.saveSessionBtn)  # Apply primary button styling
        button_layout.addWidget(self.saveSessionBtn)
        
        # Load session button
        self.loadSessionBtn = QPushButton("📁 Load Session")
        apply_ghost_button_style(self.loadSessionBtn)  # Apply ghost button styling
        button_layout.addWidget(self.loadSessionBtn)
        
        # Export button
        self.exportBtn = QPushButton("📤 Export Results")
        apply_ghost_button_style(self.exportBtn)
        button_layout.addWidget(self.exportBtn)
        
        # Clear button
        self.clearBtn = QPushButton("🗑 Clear All")
        add_class(self.clearBtn, 'destructive')  # Apply destructive button styling
        button_layout.addWidget(self.clearBtn)
        
        controls_layout.addLayout(button_layout)
        
        # Status info
        status_info = QLabel("Session controls ready - Use the buttons above to manage your session")
        add_class(status_info, 'caption')  # Apply caption styling
        controls_layout.addWidget(status_info)
        
        layout.addWidget(self.controlsGroupBox)
        
    def toggle_theme(self):
        """Toggle between light and dark Rose Solarized themes."""
        self.is_dark = not self.is_dark
        
        if self.is_dark:
            use_rose_solarized(QApplication.instance(), dark=True)
            self.theme_toggle.setText("Switch to Light Theme")
            print("🌙 Switched to Rose Solarized dark theme")
        else:
            use_rose_solarized(QApplication.instance(), dark=False)
            self.theme_toggle.setText("Switch to Dark Theme")
            print("🌹 Switched to Rose Solarized light theme")


def main():
    """Main function to run the Rose Solarized theme example."""
    # Enable high DPI scaling
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    # Create application
    app = QApplication(sys.argv)
    app.setApplicationName("Rose Solarized Theme Example")
    app.setStyle('Fusion')
    
    # Apply Rose Solarized light theme by default
    use_rose_solarized(app, dark=False)
    
    # Create and show window
    window = RoseSolarizedExamplePage()
    window.show()
    
    # Start event loop
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
