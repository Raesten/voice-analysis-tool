#!/usr/bin/env python3
"""
Test script for the Rose Solarized theming system.

This script verifies that:
1. Rose Solarized theme tokens are properly loaded
2. QSS template can be processed
3. Theme application works without errors
4. Utility functions work correctly
5. Letter spacing (tracking) is applied correctly
"""

import sys
import os
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QLabel, QGroupBox, QVBoxLayout
from PyQt5.QtCore import Qt

# Add the current directory to Python path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_rose_solarized_theme_tokens():
    """Test that Rose Solarized theme tokens are properly loaded."""
    print("Testing Rose Solarized theme tokens...")
    
    try:
        from styles.theme_tokens import ROSE_SOLAR_LIGHT, ROSE_SOLAR_DARK
        
        # Check that both themes exist
        assert ROSE_SOLAR_LIGHT is not None, "ROSE_SOLAR_LIGHT theme not found"
        assert ROSE_SOLAR_DARK is not None, "ROSE_SOLAR_DARK theme not found"
        
        # Check that required tokens exist
        required_tokens = [
            'background', 'foreground', 'primary', 'primary_fg',
            'secondary', 'secondary_fg', 'muted', 'muted_fg',
            'border', 'input', 'ring', 'radius_sm', 'radius_md',
            'radius_lg', 'radius_xl', 'font_sans', 'font_serif', 'font_mono',
            'tracking_normal'
        ]
        
        for token in required_tokens:
            assert token in ROSE_SOLAR_LIGHT, f"Token '{token}' missing from ROSE_SOLAR_LIGHT theme"
            assert token in ROSE_SOLAR_DARK, f"Token '{token}' missing from ROSE_SOLAR_DARK theme"
        
        # Check specific Rose Solarized colors
        assert ROSE_SOLAR_LIGHT['primary'] == 'rgb(221, 146, 182)', "Rose primary color incorrect in light theme"
        assert ROSE_SOLAR_DARK['primary'] == 'rgb(211, 54, 130)', "Rose primary color incorrect in dark theme"
        
        print("✅ Rose Solarized theme tokens loaded successfully")
        return True
        
    except Exception as e:
        print(f"❌ Rose Solarized theme tokens test failed: {e}")
        return False


def test_qss_template_processing():
    """Test that QSS template can be processed."""
    print("Testing QSS template processing...")
    
    try:
        from styles.loader import _load_stylesheet
        from styles.theme_tokens import ROSE_SOLAR_LIGHT
        
        # Load stylesheet with light theme
        stylesheet = _load_stylesheet(ROSE_SOLAR_LIGHT)
        
        # Check that placeholders were replaced
        assert '@{' not in stylesheet, "Template placeholders not replaced"
        
        # Check that some expected CSS is present
        assert 'QPushButton.primary' in stylesheet, "Primary button styles missing"
        assert 'QGroupBox.panel' in stylesheet, "Panel styles missing"
        assert 'background-color:' in stylesheet, "Background color styles missing"
        
        print("✅ QSS template processed successfully")
        return True
        
    except Exception as e:
        print(f"❌ QSS template processing test failed: {e}")
        return False


def test_theme_application():
    """Test that Rose Solarized theme can be applied to application."""
    print("Testing Rose Solarized theme application...")
    
    try:
        # Create a minimal application
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        from styles.loader import apply_theme, use_rose_solarized
        from styles.theme_tokens import ROSE_SOLAR_LIGHT, ROSE_SOLAR_DARK
        
        # Test light theme
        use_rose_solarized(app, dark=False)
        assert app.styleSheet() != "", "Rose Solarized light theme not applied"
        
        # Test dark theme
        use_rose_solarized(app, dark=True)
        assert app.styleSheet() != "", "Rose Solarized dark theme not applied"
        
        # Test direct theme application
        apply_theme(app, ROSE_SOLAR_LIGHT)
        assert app.styleSheet() != "", "Direct theme application failed"
        
        print("✅ Rose Solarized theme application successful")
        return True
        
    except Exception as e:
        print(f"❌ Rose Solarized theme application test failed: {e}")
        return False


def test_letter_spacing():
    """Test that letter spacing (tracking) is applied correctly."""
    print("Testing letter spacing (tracking)...")
    
    try:
        # Create a minimal application
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        from styles.loader import set_app_fonts
        from styles.theme_tokens import ROSE_SOLAR_LIGHT
        
        # Apply fonts with tracking
        set_app_fonts(app, ROSE_SOLAR_LIGHT)
        
        # Check that font has letter spacing applied
        font = app.font()
        letter_spacing = font.letterSpacing()
        spacing_type = font.letterSpacingType()
        
        # Should have percentage spacing applied (112.5% for 0.125em tracking)
        assert spacing_type == font.PercentageSpacing, "Letter spacing type not set to percentage"
        assert letter_spacing > 100, f"Letter spacing not applied correctly: {letter_spacing}"
        
        print("✅ Letter spacing (tracking) applied successfully")
        return True
        
    except Exception as e:
        print(f"❌ Letter spacing test failed: {e}")
        return False


def test_utility_functions():
    """Test that utility functions work correctly."""
    print("Testing utility functions...")
    
    try:
        from util.styleclass import add_class, remove_class, has_class, toggle_class
        from util.styleclass import apply_panel_style, apply_primary_button_style
        
        # Create test widgets
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        widget = QWidget()
        button = QPushButton()
        group = QGroupBox()
        
        # Test class management
        add_class(widget, "test-class")
        assert has_class(widget, "test-class"), "add_class failed"
        
        remove_class(widget, "test-class")
        assert not has_class(widget, "test-class"), "remove_class failed"
        
        # Test toggle
        assert toggle_class(widget, "toggle-class"), "toggle_class add failed"
        assert not toggle_class(widget, "toggle-class"), "toggle_class remove failed"
        
        # Test style application
        apply_panel_style(group)
        assert has_class(group, "panel"), "apply_panel_style failed"
        
        apply_primary_button_style(button)
        assert has_class(button, "primary"), "apply_primary_button_style failed"
        
        print("✅ Utility functions working correctly")
        return True
        
    except Exception as e:
        print(f"❌ Utility functions test failed: {e}")
        return False


def main():
    """Run all Rose Solarized theme tests."""
    print("🧪 Running Rose Solarized theming system tests...\n")
    
    tests = [
        test_rose_solarized_theme_tokens,
        test_qss_template_processing,
        test_theme_application,
        test_letter_spacing,
        test_utility_functions
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()  # Add spacing between tests
    
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All Rose Solarized theme tests passed! The theming system is working correctly.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the output above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
