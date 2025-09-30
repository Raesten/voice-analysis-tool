#!/usr/bin/env python3
"""
New UI Smoke Tests

Basic smoke tests for the new UI components using pytest-qt.
"""

import pytest
import os
import sys
from unittest.mock import Mock, patch

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from PyQt5.QtTest import QTest


@pytest.fixture(scope="session")
def qt_app():
    """Create QApplication for testing."""
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    yield app


@pytest.fixture
def mock_api():
    """Create a mock API for testing."""
    api = Mock()
    api.create_session = Mock(return_value="test-session-id")
    api.get_current_session = Mock(return_value=None)
    api.list_sessions = Mock(return_value=[])
    api.get_supported_exercises = Mock(return_value=['glissando', 'core_tone', 'song', 'improvisation'])
    api.get_analysis_types = Mock(return_value=['standard', 'fast', 'psychoacoustic'])
    api.get_export_formats = Mock(return_value=['pdf', 'json', 'csv'])
    return api


class TestNewUIMainWindow:
    """Test cases for NewUIMainWindow."""
    
    def test_window_creation(self, qt_app):
        """Test that the main window can be created."""
        with patch('newui.app.VoiceAnalysisAPI') as mock_api_class:
            mock_api = Mock()
            mock_api_class.return_value = mock_api
            
            from newui.app import NewUIMainWindow
            
            # This should not raise an exception
            window = NewUIMainWindow()
            assert window is not None
            assert window.windowTitle() == "Voice Analysis Tool v1.0 - New UI"
    
    def test_menu_bar_creation(self, qt_app):
        """Test that menu bar is created correctly."""
        with patch('newui.app.VoiceAnalysisAPI') as mock_api_class:
            mock_api = Mock()
            mock_api_class.return_value = mock_api
            
            from newui.app import NewUIMainWindow
            
            window = NewUIMainWindow()
            menubar = window.menuBar()
            
            # Check that menus exist
            assert menubar is not None
            
            # Check for File menu
            file_menu = menubar.findChild(QAction, "File")
            assert file_menu is not None or len(menubar.actions()) > 0
    
    def test_button_creation(self, qt_app):
        """Test that buttons are created correctly."""
        with patch('newui.app.VoiceAnalysisAPI') as mock_api_class:
            mock_api = Mock()
            mock_api_class.return_value = mock_api
            
            from newui.app import NewUIMainWindow
            
            window = NewUIMainWindow()
            
            # Check that buttons exist
            new_session_btn = window.findChild(QPushButton, "New Session")
            load_session_btn = window.findChild(QPushButton, "Load Session")
            cli_demo_btn = window.findChild(QPushButton, "CLI Demo")
            
            # At least one button should exist
            assert len(window.findChildren(QPushButton)) > 0
    
    def test_theme_application(self, qt_app):
        """Test that theme is applied correctly."""
        with patch('newui.app.VoiceAnalysisAPI') as mock_api_class:
            mock_api = Mock()
            mock_api_class.return_value = mock_api
            
            from newui.app import NewUIMainWindow
            
            window = NewUIMainWindow()
            
            # Check that stylesheet is applied
            stylesheet = window.styleSheet()
            assert len(stylesheet) > 0
            assert "QPushButton" in stylesheet
            assert "background-color" in stylesheet


class TestThemeTokens:
    """Test cases for theme tokens system."""
    
    def test_theme_manager_creation(self):
        """Test that theme manager can be created."""
        from newui.theme_tokens import ThemeManager, ColorScheme
        
        manager = ThemeManager()
        assert manager is not None
        assert manager.current_scheme == ColorScheme.LIGHT
    
    def test_color_scheme_switching(self):
        """Test switching between color schemes."""
        from newui.theme_tokens import ThemeManager, ColorScheme
        
        manager = ThemeManager()
        
        # Test light theme
        manager.set_color_scheme(ColorScheme.LIGHT)
        theme = manager.get_current_theme()
        assert theme.colors.background == "#ffffff"
        
        # Test dark theme
        manager.set_color_scheme(ColorScheme.DARK)
        theme = manager.get_current_theme()
        assert theme.colors.background == "#212529"
        
        # Test high contrast theme
        manager.set_color_scheme(ColorScheme.HIGH_CONTRAST)
        theme = manager.get_current_theme()
        assert theme.colors.background == "#ffffff"
    
    def test_css_generation(self):
        """Test CSS generation from theme tokens."""
        from newui.theme_tokens import ThemeManager, ColorScheme
        
        manager = ThemeManager()
        css = manager.generate_css()
        
        assert isinstance(css, str)
        assert len(css) > 0
        assert "QWidget" in css
        assert "QPushButton" in css
        assert "background-color" in css
    
    def test_theme_tokens_structure(self):
        """Test that theme tokens have correct structure."""
        from newui.theme_tokens import ThemeManager, ColorScheme
        
        manager = ThemeManager()
        theme = manager.get_current_theme()
        
        # Check colors
        assert hasattr(theme.colors, 'primary')
        assert hasattr(theme.colors, 'background')
        assert hasattr(theme.colors, 'text_primary')
        
        # Check typography
        assert hasattr(theme.typography, 'font_family_primary')
        assert hasattr(theme.typography, 'font_size_base')
        assert hasattr(theme.typography, 'font_weight_normal')
        
        # Check spacing
        assert hasattr(theme.spacing, 'space_4')
        assert hasattr(theme.spacing, 'space_8')
        
        # Check border radius
        assert hasattr(theme.border_radius, 'radius_base')
        assert hasattr(theme.border_radius, 'radius_lg')


class TestAuthDialog:
    """Test cases for authentication dialog."""
    
    def test_auth_dialog_creation(self, qt_app):
        """Test that auth dialog can be created."""
        with patch('newui.app.VoiceAnalysisAPI') as mock_api_class:
            mock_api = Mock()
            mock_api_class.return_value = mock_api
            
            from newui.app import NewUIMainWindow
            from newui.auth_dialog import AuthDialog
            
            window = NewUIMainWindow()
            dialog = AuthDialog(window)
            
            assert dialog is not None
            assert dialog.windowTitle() is not None
    
    def test_auth_dialog_buttons(self, qt_app):
        """Test that auth dialog has required buttons."""
        with patch('newui.app.VoiceAnalysisAPI') as mock_api_class:
            mock_api = Mock()
            mock_api_class.return_value = mock_api
            
            from newui.app import NewUIMainWindow
            from newui.auth_dialog import AuthDialog
            
            window = NewUIMainWindow()
            dialog = AuthDialog(window)
            
            # Check that dialog has buttons
            buttons = dialog.findChildren(QPushButton)
            assert len(buttons) > 0


class TestSessionWizard:
    """Test cases for session wizard."""
    
    def test_session_wizard_creation(self, qt_app, mock_api):
        """Test that session wizard can be created."""
        with patch('newui.app.VoiceAnalysisAPI') as mock_api_class:
            mock_api_class.return_value = mock_api
            
            from newui.app import NewUIMainWindow
            from newui.session_wizard.session_wizard import SessionWizard
            
            window = NewUIMainWindow()
            wizard = SessionWizard(window, mock_api)
            
            assert wizard is not None
            assert wizard.windowTitle() is not None
    
    def test_session_wizard_pages(self, qt_app, mock_api):
        """Test that session wizard has required pages."""
        with patch('newui.app.VoiceAnalysisAPI') as mock_api_class:
            mock_api_class.return_value = mock_api
            
            from newui.app import NewUIMainWindow
            from newui.session_wizard.session_wizard import SessionWizard
            
            window = NewUIMainWindow()
            wizard = SessionWizard(window, mock_api)
            
            # Check that wizard has pages
            assert wizard.count() > 0


class TestCLIDemo:
    """Test cases for CLI demo."""
    
    def test_cli_demo_import(self):
        """Test that CLI demo can be imported."""
        from core.cli_demo import VoiceAnalysisCLI, main
        
        assert VoiceAnalysisCLI is not None
        assert main is not None
    
    def test_cli_demo_creation(self):
        """Test that CLI demo can be created."""
        with patch('core.cli_demo.VoiceAnalysisAPI') as mock_api_class:
            mock_api = Mock()
            mock_api_class.return_value = mock_api
            
            from core.cli_demo import VoiceAnalysisCLI
            
            cli = VoiceAnalysisCLI()
            assert cli is not None
            assert cli.api is not None


class TestIntegration:
    """Integration tests."""
    
    def test_new_ui_import_chain(self):
        """Test that all new UI components can be imported."""
        # This test ensures that the import chain works correctly
        try:
            from newui.app import NewUIMainWindow, create_app, main
            from newui.theme_tokens import ThemeManager, apply_theme_to_app
            from newui.auth_dialog import AuthDialog
            from newui.session_wizard.session_wizard import SessionWizard
            from core.api import VoiceAnalysisAPI, create_api, get_version
            from core.cli_demo import VoiceAnalysisCLI, main as cli_main
            
            assert True  # If we get here, all imports worked
        except ImportError as e:
            pytest.fail(f"Import failed: {e}")
    
    def test_theme_application_to_app(self, qt_app):
        """Test applying theme to QApplication."""
        from newui.theme_tokens import apply_theme_to_app, ColorScheme
        
        # This should not raise an exception
        apply_theme_to_app(qt_app, ColorScheme.LIGHT)
        apply_theme_to_app(qt_app, ColorScheme.DARK)
        apply_theme_to_app(qt_app, ColorScheme.HIGH_CONTRAST)
        
        # Check that stylesheet was applied
        stylesheet = qt_app.styleSheet()
        assert len(stylesheet) > 0


if __name__ == "__main__":
    pytest.main([__file__])
