#!/usr/bin/env python3
"""
Test script to verify the song exercise analysis summary expansion fix.
"""

import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton
from PyQt5.QtCore import QTimer

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import the song step
from newui.session_wizard.song_step import SongStep


class TestWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Song Exercise Analysis Summary Expansion Test")
        self.setGeometry(100, 100, 800, 600)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Create song step
        self.song_step = SongStep()
        layout.addWidget(self.song_step)
        
        # Add test button
        test_button = QPushButton("Test Analysis Summary Expansion")
        test_button.clicked.connect(self.test_expansion)
        layout.addWidget(test_button)
        
        # Simulate recording and analysis to populate the analysis summary
        QTimer.singleShot(1000, self.simulate_recording)
    
    def simulate_recording(self):
        """Simulate recording and analysis to populate the analysis summary."""
        print("Simulating recording and analysis...")
        
        # Simulate some audio data
        import numpy as np
        self.song_step.audio_data = np.random.randn(44100 * 3)  # 3 seconds of audio
        
        # Simulate analysis results
        self.song_step.analysis_results = {
            'duration': 3.0,
            'rms_level': 0.15,
            'peak_level': 0.8,
            'musical_expression_score': 75.5,
            'diction_clarity_score': 82.3,
            'emotional_expression_score': 68.7,
            'phrasing_quality_score': 79.2,
            'song_performance_quality': 'Good'
        }
        
        # Update the analysis display
        self.song_step.update_song_analysis_display()
        
        print("Analysis completed. You can now test the expansion by clicking the analysis summary section.")
    
    def test_expansion(self):
        """Test the analysis summary expansion."""
        print("Testing analysis summary expansion...")
        
        # Get the analysis section
        analysis_section = self.song_step.analysis_section
        
        if analysis_section:
            print(f"Analysis section found: {analysis_section}")
            print(f"Currently open: {analysis_section.isOpen()}")
            
            # Toggle the section
            analysis_section.setOpen(not analysis_section.isOpen())
            print(f"Toggled to: {analysis_section.isOpen()}")
            
            # Wait a moment and toggle again
            QTimer.singleShot(2000, lambda: analysis_section.setOpen(not analysis_section.isOpen()))
        else:
            print("Analysis section not found!")


def main():
    app = QApplication(sys.argv)
    
    # Create and show test window
    window = TestWindow()
    window.show()
    
    print("Test window opened. The analysis summary should expand fully when clicked.")
    print("Check the console for expansion test results.")
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
