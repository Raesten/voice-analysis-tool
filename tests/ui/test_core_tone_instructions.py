#!/usr/bin/env python3
"""
Tests for CoreTonePage instructions functionality.

Tests the CollapsibleSection integration, toggle functionality,
and QSettings persistence for the core tone exercise instructions.
"""

import pytest
import sys
import os
from unittest.mock import patch
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QSettings, Qt
from PyQt5.QtTest import QTest

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from newui.session_wizard.core_tone_step import CoreToneStep


@pytest.fixture
def qtbot(qtbot):
    """Provide qtbot fixture for PyQt testing."""
    return qtbot


@pytest.fixture
def core_tone_page(qtbot):
    """Create a CoreToneStep instance for testing."""
    # Clear any existing QSettings
    QSettings().clear()
    
    page = CoreToneStep()
    qtbot.addWidget(page)
    return page


@pytest.fixture
def core_tone_page_with_open_settings(qtbot):
    """Create a CoreToneStep with instructions set to open in QSettings."""
    # Clear any existing QSettings
    QSettings().clear()
    
    # Set instructions to open
    settings = QSettings()
    settings.setValue("ui/coretone/instructions_open", True)
    
    page = CoreToneStep()
    qtbot.addWidget(page)
    return page


class TestCoreToneInstructions:
    """Test class for CoreTonePage instructions functionality."""
    
    def test_find_collapsible_by_object_name(self, core_tone_page):
        """Test that the collapsible section can be found by objectName."""
        # Find the collapsible section by objectName
        collapsible = core_tone_page.findChild(type(core_tone_page.instructions_section), "coreToneInstructions")
        
        assert collapsible is not None
        assert collapsible.objectName() == "coreToneInstructions"
    
    
    def test_find_instructions_content_by_object_name(self, core_tone_page):
        """Test that the instructions content can be found by objectName."""
        # Find the instructions content by objectName
        content = core_tone_page.findChild(type(core_tone_page.instructions_section.content_container), "instructionsContent")
        
        assert content is not None
        assert content.objectName() == "instructionsContent"
    
    def test_initial_closed_state(self, core_tone_page):
        """Test that the instructions start closed by default."""
        # Check that the collapsible section starts closed
        assert not core_tone_page.instructions_section.isOpen()
        
        # Check that the content area is not visible when closed
        assert not core_tone_page.instructions_section.content_area.isVisible()
    
    def test_initial_open_state_with_settings(self, core_tone_page_with_open_settings):
        """Test that the instructions start open when QSettings says so."""
        # Check that the collapsible section starts open
        assert core_tone_page_with_open_settings.instructions_section.isOpen()
        
        # Check that the content area has the correct maximum height (indicating it's expanded)
        # When open, the content area should have a positive maximum height
        assert core_tone_page_with_open_settings.instructions_section.content_area.maximumHeight() > 0
    
    def test_header_click_toggles_instructions(self, core_tone_page, qtbot):
        """Test that clicking the header toggles the instructions."""
        # Initially closed
        assert not core_tone_page.instructions_section.isOpen()
        assert core_tone_page.instructions_section.content_area.maximumHeight() == 0
        
        # Click the header (toggle button)
        header_button = core_tone_page.instructions_section.toggle_button
        qtbot.mouseClick(header_button, Qt.LeftButton)
        
        # Should now be open
        assert core_tone_page.instructions_section.isOpen()
        # Wait for animation to complete and check height
        qtbot.wait(200)  # Wait for 150ms animation + buffer
        assert core_tone_page.instructions_section.content_area.maximumHeight() > 0
        
        # Click again to close
        qtbot.mouseClick(header_button, Qt.LeftButton)
        
        # Should be closed again
        assert not core_tone_page.instructions_section.isOpen()
        # Wait for animation to complete and check height
        qtbot.wait(200)  # Wait for 150ms animation + buffer
        assert core_tone_page.instructions_section.content_area.maximumHeight() == 0
    
    def test_header_text_click_toggles_instructions(self, core_tone_page, qtbot):
        """Test that clicking the header text (not just the arrow) toggles the instructions."""
        # Initially closed
        assert not core_tone_page.instructions_section.isOpen()
        assert core_tone_page.instructions_section.content_area.maximumHeight() == 0
        
        # Click the header frame (text area)
        header_frame = core_tone_page.instructions_section.header_frame
        qtbot.mouseClick(header_frame, Qt.LeftButton)
        
        # Should now be open
        assert core_tone_page.instructions_section.isOpen()
        # Wait for animation to complete and check height
        qtbot.wait(200)  # Wait for 150ms animation + buffer
        assert core_tone_page.instructions_section.content_area.maximumHeight() > 0
        
        # Click again to close
        qtbot.mouseClick(header_frame, Qt.LeftButton)
        
        # Should be closed again
        assert not core_tone_page.instructions_section.isOpen()
        # Wait for animation to complete and check height
        qtbot.wait(200)  # Wait for 150ms animation + buffer
        assert core_tone_page.instructions_section.content_area.maximumHeight() == 0
    
    
    def test_toggled_signal_fires(self, core_tone_page, qtbot):
        """Test that the toggled signal fires when instructions are toggled."""
        # Track signal emissions
        signal_calls = []
        
        def on_toggled(is_open):
            signal_calls.append(is_open)
        
        # Connect to the signal
        core_tone_page.instructions_section.toggled.connect(on_toggled)
        
        # Initially closed, so no signals yet
        assert len(signal_calls) == 0
        
        # Click the header to open
        qtbot.mouseClick(core_tone_page.instructions_section.toggle_button, Qt.LeftButton)
        
        # Should have fired signal with True
        assert len(signal_calls) == 1
        assert signal_calls[0] is True
        
        # Click again to close
        qtbot.mouseClick(core_tone_page.instructions_section.toggle_button, Qt.LeftButton)
        
        # Should have fired another signal with False
        assert len(signal_calls) == 2
        assert signal_calls[1] is False
    
    def test_content_visibility_matches_state(self, core_tone_page, qtbot):
        """Test that content height matches the open/closed state."""
        # Initially closed
        assert not core_tone_page.instructions_section.isOpen()
        assert core_tone_page.instructions_section.content_area.maximumHeight() == 0
        
        # Open the instructions
        qtbot.mouseClick(core_tone_page.instructions_section.toggle_button, Qt.LeftButton)
        
        # Should be open with positive height
        assert core_tone_page.instructions_section.isOpen()
        # Wait for animation to complete
        qtbot.wait(200)  # Wait for 150ms animation + buffer
        assert core_tone_page.instructions_section.content_area.maximumHeight() > 0
        
        # Close the instructions
        qtbot.mouseClick(core_tone_page.instructions_section.toggle_button, Qt.LeftButton)
        
        # Should be closed with zero height
        assert not core_tone_page.instructions_section.isOpen()
        # Wait for animation to complete
        qtbot.wait(200)  # Wait for 150ms animation + buffer
        assert core_tone_page.instructions_section.content_area.maximumHeight() == 0
    
    def test_qsettings_state_restoration(self, qtbot):
        """Test that QSettings state is properly restored on page creation."""
        # Clear any existing settings
        QSettings().clear()
        
        # Set instructions to open in QSettings
        settings = QSettings()
        settings.setValue("ui/coretone/instructions_open", True)
        
        # Create a new page - should restore the open state
        page = CoreToneStep()
        qtbot.addWidget(page)
        
        # Should be open due to QSettings
        assert page.instructions_section.isOpen()
        # Wait for animation to complete and check height
        qtbot.wait(200)  # Wait for 150ms animation + buffer
        assert page.instructions_section.content_area.maximumHeight() > 0
        
        # Test with closed state
        settings.setValue("ui/coretone/instructions_open", False)
        
        # Create another new page
        page2 = CoreToneStep()
        qtbot.addWidget(page2)
        
        # Should be closed due to QSettings
        assert not page2.instructions_section.isOpen()
        assert page2.instructions_section.content_area.maximumHeight() == 0
    
    def test_qsettings_persistence_on_toggle(self, core_tone_page, qtbot):
        """Test that QSettings are updated when instructions are toggled."""
        # Clear any existing settings
        QSettings().clear()
        
        # Initially closed, so settings should be False
        settings = QSettings()
        assert settings.value("ui/coretone/instructions_open", False, type=bool) is False
        
        # Open the instructions
        qtbot.mouseClick(core_tone_page.instructions_section.toggle_button, Qt.LeftButton)
        
        # Settings should now be True
        assert settings.value("ui/coretone/instructions_open", False, type=bool) is True
        
        # Close the instructions
        qtbot.mouseClick(core_tone_page.instructions_section.toggle_button, Qt.LeftButton)
        
        # Settings should now be False again
        assert settings.value("ui/coretone/instructions_open", False, type=bool) is False
    
    def test_instructions_content_structure(self, core_tone_page):
        """Test that the instructions content has the expected structure."""
        # Find the instructions content
        content = core_tone_page.findChild(type(core_tone_page.instructions_section.content_container), "instructionsContent")
        assert content is not None
        
        # Should have step labels
        step_labels = [child for child in content.findChildren(type(content)) if hasattr(child, 'objectName') and child.objectName().startswith('StepLabel')]
        assert len(step_labels) == 7  # Should have 7 steps
        
        # Should have focus label
        focus_label = content.findChild(type(content), "FocusLabel")
        assert focus_label is not None
        assert "Focus on:" in focus_label.text()
        
        # Should have tips label
        tips_label = content.findChild(type(content), "TipsLabel")
        assert tips_label is not None
        assert "Tips:" in tips_label.text()
    
    def test_keyboard_navigation(self, core_tone_page, qtbot):
        """Test keyboard navigation for accessibility."""
        # Focus the toggle button
        core_tone_page.instructions_section.toggle_button.setFocus()
        
        # Press Space to toggle
        qtbot.keyPress(core_tone_page.instructions_section.toggle_button, Qt.Key_Space)
        
        # Should be open now
        assert core_tone_page.instructions_section.isOpen()
        # Wait for animation to complete and check height
        qtbot.wait(200)  # Wait for 150ms animation + buffer
        assert core_tone_page.instructions_section.content_area.maximumHeight() > 0
        
        # Press Space again to close
        qtbot.keyPress(core_tone_page.instructions_section.toggle_button, Qt.Key_Space)
        
        # Should be closed now
        assert not core_tone_page.instructions_section.isOpen()
        # Wait for animation to complete and check height
        qtbot.wait(200)  # Wait for 150ms animation + buffer
        assert core_tone_page.instructions_section.content_area.maximumHeight() == 0
    
    def test_multiple_toggle_methods_consistency(self, core_tone_page, qtbot):
        """Test that different toggle methods produce consistent results."""
        # Test header click
        qtbot.mouseClick(core_tone_page.instructions_section.toggle_button, Qt.LeftButton)
        assert core_tone_page.instructions_section.isOpen()
        # Wait for animation to complete and check height
        qtbot.wait(200)  # Wait for 150ms animation + buffer
        assert core_tone_page.instructions_section.content_area.maximumHeight() > 0
        
        # Test programmatic toggle
        core_tone_page.instructions_section.setOpen(False)
        assert not core_tone_page.instructions_section.isOpen()
        # Wait for animation to complete and check height
        qtbot.wait(200)  # Wait for 150ms animation + buffer
        assert core_tone_page.instructions_section.content_area.maximumHeight() == 0
        
        # Test programmatic open
        core_tone_page.instructions_section.setOpen(True)
        assert core_tone_page.instructions_section.isOpen()
        # Wait for animation to complete and check height
        qtbot.wait(200)  # Wait for 150ms animation + buffer
        assert core_tone_page.instructions_section.content_area.maximumHeight() > 0


if __name__ == "__main__":
    # Run tests if executed directly
    pytest.main([__file__, "-v"])
