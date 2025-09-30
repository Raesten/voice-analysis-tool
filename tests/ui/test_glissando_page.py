"""
Tests for GlissandoPage using pytest-qt.

Tests the complete recording workflow, analysis integration,
and UI interactions using object names for reliable testing.
"""

import os
import sys
import pytest
import numpy as np
from unittest.mock import patch, MagicMock
from PyQt5.QtWidgets import QApplication, QPushButton, QComboBox, QProgressBar, QLabel, QSlider
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtTest import QTest
from pytestqt.qtbot import QtBot

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from glissando_page import GlissandoPage


class TestGlissandoPage:
    """Test suite for GlissandoPage functionality."""
    
    @pytest.fixture
    def glissando_page(self, qtbot):
        """Create a GlissandoPage instance for testing."""
        # Set TEST_MODE environment variable
        os.environ['TEST_MODE'] = '1'
        
        page = GlissandoPage()
        qtbot.addWidget(page)
        
        # Wait for initial setup
        qtbot.wait(100)
        
        return page
    
    def test_page_initialization(self, glissando_page):
        """Test that the page initializes correctly with all required widgets."""
        # Check that the page exists
        assert glissando_page is not None
        
        # Check that all main panels exist
        assert glissando_page.recorder_panel is not None
        assert glissando_page.analysis_panel is not None
        assert glissando_page.results_panel is not None
        assert glissando_page.rating_panel is not None
        
        # Check that TEST_MODE is enabled
        assert glissando_page.recorder_panel.test_mode is True
    
    def test_object_names_present(self, glissando_page):
        """Test that all required object names are set for testing."""
        # Recorder panel object names
        device_combo = glissando_page.findChild(QComboBox, "deviceSelect")
        level_meter = glissando_page.findChild(QProgressBar, "levelMeter")
        record_btn = glissando_page.findChild(QPushButton, "recordBtn")
        stop_btn = glissando_page.findChild(QPushButton, "stopBtn")
        play_btn = glissando_page.findChild(QPushButton, "playBtn")
        elapsed_label = glissando_page.findChild(QLabel, "elapsedLabel")
        
        # Analysis panel object names
        plot_canvas = glissando_page.findChild(type(glissando_page.analysis_panel.canvas), "plotCanvas")
        
        # Results panel object name
        results_panel = glissando_page.findChild(type(glissando_page.results_panel), "resultsPanel")
        
        # Clinician rating sliders
        loudness_slider = glissando_page.findChild(QSlider, "clinicianLoudness")
        richness_slider = glissando_page.findChild(QSlider, "clinicianRichness")
        breathy_tense_slider = glissando_page.findChild(QSlider, "clinicianBreathyTense")
        stability_slider = glissando_page.findChild(QSlider, "clinicianStability")
        
        # Assert all widgets exist
        assert device_combo is not None, "Device combo not found"
        assert level_meter is not None, "Level meter not found"
        assert record_btn is not None, "Record button not found"
        assert stop_btn is not None, "Stop button not found"
        assert play_btn is not None, "Play button not found"
        assert elapsed_label is not None, "Elapsed label not found"
        assert plot_canvas is not None, "Plot canvas not found"
        assert results_panel is not None, "Results panel not found"
        assert loudness_slider is not None, "Loudness slider not found"
        assert richness_slider is not None, "Richness slider not found"
        assert breathy_tense_slider is not None, "Breathy/Tense slider not found"
        assert stability_slider is not None, "Stability slider not found"
    
    def test_recording_workflow(self, glissando_page, qtbot):
        """Test the complete recording workflow: Record → Stop → Analysis."""
        # Get widgets by object name
        record_btn = glissando_page.findChild(QPushButton, "recordBtn")
        stop_btn = glissando_page.findChild(QPushButton, "stopBtn")
        level_meter = glissando_page.findChild(QProgressBar, "levelMeter")
        elapsed_label = glissando_page.findChild(QLabel, "elapsedLabel")
        
        # Initially, record button should be enabled, stop button disabled
        assert record_btn.isEnabled()
        assert not stop_btn.isEnabled()
        
        # Click Record button
        qtbot.mouseClick(record_btn, Qt.LeftButton)
        
        # Wait a bit for recording to start
        qtbot.wait(100)
        
        # After recording starts, record button should be disabled, stop button enabled
        assert not record_btn.isEnabled()
        assert stop_btn.isEnabled()
        
        # Check that level meter is updating (should have some value > 0 in TEST_MODE)
        assert level_meter.value() > 0, "Level meter should show activity during recording"
        
        # Check that elapsed time is updating
        initial_time = elapsed_label.text()
        qtbot.wait(200)  # Wait for timer update
        updated_time = elapsed_label.text()
        assert initial_time != updated_time, "Elapsed time should be updating"
        
        # Click Stop button and wait for analysis to complete
        with qtbot.waitSignal(glissando_page.recorder_panel.analysisFinished, timeout=5000) as blocker:
            qtbot.mouseClick(stop_btn, Qt.LeftButton)
        
        # Get the analysis data from the signal
        analysis_data = blocker.args[0]
        assert isinstance(analysis_data, dict), "Analysis data should be a dictionary"
        assert 'duration' in analysis_data, "Analysis data should contain duration"
        
        # After stopping, record button should be enabled again, stop button disabled
        assert record_btn.isEnabled()
        assert not stop_btn.isEnabled()
    
    def test_results_display_after_analysis(self, glissando_page, qtbot):
        """Test that results labels are populated after analysis."""
        # Get widgets
        record_btn = glissando_page.findChild(QPushButton, "recordBtn")
        stop_btn = glissando_page.findChild(QPushButton, "stopBtn")
        
        # Perform recording
        qtbot.mouseClick(record_btn, Qt.LeftButton)
        qtbot.wait(100)
        qtbot.mouseClick(stop_btn, Qt.LeftButton)
        qtbot.wait(1000)  # Wait for analysis
        
        # Check that results panel has been updated
        results_panel = glissando_page.findChild(type(glissando_page.results_panel), "resultsPanel")
        assert results_panel is not None
        
        # Check that glissando_results has been set
        assert glissando_page.glissando_results is not None, "Glissando results should be set after analysis"
        
        # Check that results labels are non-empty
        # The results panel should have labels with actual values
        result_labels = results_panel.findChildren(QLabel)
        non_empty_labels = [label for label in result_labels if label.text().strip() and not label.text().startswith(('Mean F0', 'Pitch Range', 'Max F0', 'Mean dB', 'Duration', 'Spectral Centroid'))]
        
        assert len(non_empty_labels) > 0, "Result labels should contain actual values after analysis"
    
    def test_plot_canvas_after_analysis(self, glissando_page, qtbot):
        """Test that the plot canvas has a figure with at least 1 line after analysis."""
        # Get widgets
        record_btn = glissando_page.findChild(QPushButton, "recordBtn")
        stop_btn = glissando_page.findChild(QPushButton, "stopBtn")
        plot_canvas = glissando_page.findChild(type(glissando_page.analysis_panel.canvas), "plotCanvas")
        
        # Perform recording
        qtbot.mouseClick(record_btn, Qt.LeftButton)
        qtbot.wait(100)
        qtbot.mouseClick(stop_btn, Qt.LeftButton)
        qtbot.wait(1000)  # Wait for analysis
        
        # Check that plot canvas has a figure
        assert plot_canvas.figure is not None, "Plot canvas should have a figure"
        
        # Check that the figure has at least one axes
        axes = plot_canvas.figure.get_axes()
        assert len(axes) > 0, "Figure should have at least one axes"
        
        # Check that the axes has at least one line (waveform or pitch contour)
        lines = axes[0].get_lines()
        assert len(lines) > 0, "Plot should have at least one line (waveform or pitch contour)"
    
    def test_clinician_slider_interaction(self, glissando_page, qtbot):
        """Test that clinician sliders can be adjusted and values change."""
        # Get sliders by object name
        loudness_slider = glissando_page.findChild(QSlider, "clinicianLoudness")
        richness_slider = glissando_page.findChild(QSlider, "clinicianRichness")
        breathy_tense_slider = glissando_page.findChild(QSlider, "clinicianBreathyTense")
        stability_slider = glissando_page.findChild(QSlider, "clinicianStability")
        
        # Test loudness slider
        initial_value = loudness_slider.value()
        loudness_slider.setValue(4)
        qtbot.wait(50)
        assert loudness_slider.value() == 4, "Loudness slider value should change"
        assert loudness_slider.value() != initial_value, "Loudness slider value should be different from initial"
        
        # Test richness slider
        initial_value = richness_slider.value()
        richness_slider.setValue(3)
        qtbot.wait(50)
        assert richness_slider.value() == 3, "Richness slider value should change"
        
        # Test breathy/tense slider
        initial_value = breathy_tense_slider.value()
        breathy_tense_slider.setValue(5)
        qtbot.wait(50)
        assert breathy_tense_slider.value() == 5, "Breathy/Tense slider value should change"
        
        # Test stability slider
        initial_value = stability_slider.value()
        stability_slider.setValue(2)
        qtbot.wait(50)
        assert stability_slider.value() == 2, "Stability slider value should change"
    
    def test_keyboard_shortcuts(self, glissando_page, qtbot):
        """Test keyboard shortcuts for recording and navigation."""
        # Get widgets
        record_btn = glissando_page.findChild(QPushButton, "recordBtn")
        stop_btn = glissando_page.findChild(QPushButton, "stopBtn")
        
        # Test Space key to start recording
        qtbot.keyPress(glissando_page, Qt.Key_Space)
        qtbot.wait(100)
        
        # Should start recording
        assert not record_btn.isEnabled()
        assert stop_btn.isEnabled()
        
        # Test Space key to stop recording
        qtbot.keyPress(glissando_page, Qt.Key_Space)
        qtbot.wait(1000)  # Wait for analysis
        
        # Should stop recording
        assert record_btn.isEnabled()
        assert not stop_btn.isEnabled()
    
    def test_page_completion_signal(self, glissando_page, qtbot):
        """Test that pageCompleteChanged signal is emitted when analysis is complete."""
        # Initially page should not be complete
        assert not glissando_page.is_complete
        
        # Perform recording and analysis
        record_btn = glissando_page.findChild(QPushButton, "recordBtn")
        stop_btn = glissando_page.findChild(QPushButton, "stopBtn")
        
        # Wait for page completion signal after analysis
        with qtbot.waitSignal(glissando_page.pageCompleteChanged, timeout=5000) as blocker:
            qtbot.mouseClick(record_btn, Qt.LeftButton)
            qtbot.wait(100)
            qtbot.mouseClick(stop_btn, Qt.LeftButton)
            qtbot.wait(1000)  # Wait for analysis
        
        # Check that page completion signal was emitted
        assert blocker.args[0] is True, "Page should be marked as complete"
        assert glissando_page.is_complete, "Page should be marked as complete internally"
    
    def test_responsive_layout(self, glissando_page, qtbot):
        """Test that responsive layout works correctly."""
        # Test wide layout (> 900px)
        glissando_page.applyResponsiveLayout(1200)
        
        # Get grid layout positions
        recorder_pos = glissando_page.grid_layout.getItemPosition(
            glissando_page.grid_layout.indexOf(glissando_page.recorder_panel)
        )
        analysis_pos = glissando_page.grid_layout.getItemPosition(
            glissando_page.grid_layout.indexOf(glissando_page.analysis_panel)
        )
        
        # In wide layout, both should be in row 0, different columns
        assert recorder_pos[0] == 0, "Recorder should be in row 0 in wide layout"
        assert analysis_pos[0] == 0, "Analysis should be in row 0 in wide layout"
        assert recorder_pos[1] == 0, "Recorder should be in column 0 in wide layout"
        assert analysis_pos[1] == 1, "Analysis should be in column 1 in wide layout"
        
        # Test narrow layout (< 900px)
        glissando_page.applyResponsiveLayout(800)
        
        # Get updated positions
        recorder_pos = glissando_page.grid_layout.getItemPosition(
            glissando_page.grid_layout.indexOf(glissando_page.recorder_panel)
        )
        analysis_pos = glissando_page.grid_layout.getItemPosition(
            glissando_page.grid_layout.indexOf(glissando_page.analysis_panel)
        )
        
        # In narrow layout, they should be stacked vertically
        assert recorder_pos[0] == 0, "Recorder should be in row 0 in narrow layout"
        assert analysis_pos[0] == 1, "Analysis should be in row 1 in narrow layout"
        assert recorder_pos[1] == 0, "Recorder should be in column 0 in narrow layout"
        assert analysis_pos[1] == 0, "Analysis should be in column 0 in narrow layout"
    
    def test_accessibility_features(self, glissando_page):
        """Test that accessibility features are properly set."""
        # Get widgets
        device_combo = glissando_page.findChild(QComboBox, "deviceSelect")
        level_meter = glissando_page.findChild(QProgressBar, "levelMeter")
        record_btn = glissando_page.findChild(QPushButton, "recordBtn")
        loudness_slider = glissando_page.findChild(QSlider, "clinicianLoudness")
        
        # Check accessible names
        assert device_combo.accessibleName() == "Audio input device selector"
        assert level_meter.accessibleName() == "Audio level meter"
        assert record_btn.accessibleName() == "Record button"
        assert loudness_slider.accessibleName() == "Loudness rating slider"
        
        # Check accessible descriptions
        assert device_combo.accessibleDescription() == "Select the audio input device for recording"
        assert level_meter.accessibleDescription() == "Shows the current audio input level during recording"
        assert record_btn.accessibleDescription() == "Start recording audio. Press Space to toggle recording."
        assert loudness_slider.accessibleDescription() == "Rate the loudness from 1 (low) to 5 (high)"
    
    def test_wizard_integration_methods(self, glissando_page):
        """Test wizard integration methods."""
        # Test isComplete before analysis
        assert not glissando_page.isComplete(), "Page should not be complete before analysis"
        
        # Test validatePage
        assert glissando_page.validatePage(), "validatePage should always return True"
        
        # Test getPayload before analysis
        payload = glissando_page.getPayload()
        assert isinstance(payload, dict), "Payload should be a dictionary"
        assert 'exercise_type' in payload, "Payload should contain exercise_type"
        assert payload['exercise_type'] == 'glissando', "Exercise type should be 'glissando'"
        assert 'clinician_ratings' in payload, "Payload should contain clinician_ratings"
        assert 'page_complete' in payload, "Payload should contain page_complete"
        assert not payload['page_complete'], "Page should not be complete before analysis"
        
        # Simulate analysis completion
        from voicing import GlissandoResults
        glissando_page.glissando_results = GlissandoResults(
            mean_f0=220.5,
            min_f0=100.0,
            max_f0=440.2,
            mean_db=-12.3,
            duration=5.2,
            spectral_centroid=2.1
        )
        glissando_page.is_complete = True
        
        # Test isComplete after analysis
        assert glissando_page.isComplete(), "Page should be complete after analysis"
        
        # Test getPayload after analysis
        payload = glissando_page.getPayload()
        assert payload['page_complete'], "Page should be complete in payload"
        assert 'Mean F0' in payload, "Payload should contain analysis results"
        assert 'clinician_ratings' in payload, "Payload should contain clinician ratings"
        
        # Test clinician ratings in payload
        ratings = payload['clinician_ratings']
        assert 'loudness' in ratings, "Should contain loudness rating"
        assert 'richness' in ratings, "Should contain richness rating"
        assert 'breathy_tense' in ratings, "Should contain breathy_tense rating"
        assert 'stability' in ratings, "Should contain stability rating"
        
        # Test rating values are integers
        for rating in ratings.values():
            assert isinstance(rating, int), "Rating values should be integers"
            assert 1 <= rating <= 5, "Rating values should be between 1 and 5"


if __name__ == "__main__":
    # Run tests if executed directly
    pytest.main([__file__, "-v"])
