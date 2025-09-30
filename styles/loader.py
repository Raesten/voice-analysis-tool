"""
Rose Solarized theme loader and application utilities for the Voice Analysis Application

This module provides functions to apply Rose Solarized themes to PyQt applications by loading
QSS templates and replacing token placeholders with actual values.
"""

import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPalette, QColor, QFont
from PyQt5.QtCore import Qt

from .theme_tokens import ROSE_SOLAR_LIGHT, ROSE_SOLAR_DARK


def apply_theme(app, tokens):
    """
    Apply a Rose Solarized theme to the given QApplication instance.
    
    Args:
        app: QApplication instance
        tokens: Dictionary containing theme tokens (ROSE_SOLAR_LIGHT or ROSE_SOLAR_DARK)
    """
    if not isinstance(app, QApplication):
        raise ValueError("app must be a QApplication instance")
    
    # Set up the application palette
    _apply_palette(app, tokens)
    
    # Load and apply the stylesheet
    stylesheet = _load_stylesheet(tokens)
    app.setStyleSheet(stylesheet)
    
    # Set application fonts with letter spacing
    set_app_fonts(app, tokens)


def use_rose_solarized(app, dark=False):
    """
    Apply Rose Solarized light or dark theme to the application.
    
    Args:
        app: QApplication instance
        dark: If True, use ROSE_SOLAR_DARK theme; if False, use ROSE_SOLAR_LIGHT theme
    """
    theme_tokens = ROSE_SOLAR_DARK if dark else ROSE_SOLAR_LIGHT
    apply_theme(app, theme_tokens)


def set_app_fonts(app, tokens):
    """
    Set application fonts with proper letter spacing (tracking).
    
    Args:
        app: QApplication instance
        tokens: Dictionary containing theme tokens
    """
    # Get the default font
    font = app.font()
    
    # Set font family with fallback
    font_family = _get_available_font_family(tokens['font_sans'])
    font.setFamily(font_family)
    
    # Set letter spacing (tracking) - 0.125em = 112.5% spacing
    tracking_value = float(tokens.get('tracking_normal', '0.125'))
    # Convert em to percentage: 0.125em = 12.5% additional spacing = 112.5% total
    percentage_spacing = 100 + (tracking_value * 100)
    font.setLetterSpacing(QFont.PercentageSpacing, percentage_spacing)
    
    # Apply the font to the application
    app.setFont(font)


def _apply_palette(app, tokens):
    """Apply Rose Solarized color palette to the application."""
    palette = QPalette()
    
    # Convert RGB colors to QColor objects
    def rgb_to_qcolor(rgb_string):
        if rgb_string.startswith('rgb('):
            # Extract numbers from 'rgb(r, g, b)' format
            import re
            match = re.match(r'rgb\((\d+),\s*(\d+),\s*(\d+)\)', rgb_string)
            if match:
                r, g, b = map(int, match.groups())
                return QColor(r, g, b)
        return QColor(rgb_string)
    
    # Set palette colors
    palette.setColor(QPalette.Window, rgb_to_qcolor(tokens['background']))
    palette.setColor(QPalette.WindowText, rgb_to_qcolor(tokens['foreground']))
    palette.setColor(QPalette.Base, rgb_to_qcolor(tokens['card']))
    palette.setColor(QPalette.AlternateBase, rgb_to_qcolor(tokens['muted']))
    palette.setColor(QPalette.ToolTipBase, rgb_to_qcolor(tokens['popover']))
    palette.setColor(QPalette.ToolTipText, rgb_to_qcolor(tokens['popover_fg']))
    palette.setColor(QPalette.Text, rgb_to_qcolor(tokens['foreground']))
    palette.setColor(QPalette.Button, rgb_to_qcolor(tokens['muted']))
    palette.setColor(QPalette.ButtonText, rgb_to_qcolor(tokens['foreground']))
    palette.setColor(QPalette.BrightText, rgb_to_qcolor(tokens['destructive_fg']))
    palette.setColor(QPalette.Link, rgb_to_qcolor(tokens['primary']))
    palette.setColor(QPalette.Highlight, rgb_to_qcolor(tokens['accent']))
    palette.setColor(QPalette.HighlightedText, rgb_to_qcolor(tokens['accent_fg']))
    
    # Disabled colors
    palette.setColor(QPalette.Disabled, QPalette.WindowText, rgb_to_qcolor(tokens['muted_fg']))
    palette.setColor(QPalette.Disabled, QPalette.Text, rgb_to_qcolor(tokens['muted_fg']))
    palette.setColor(QPalette.Disabled, QPalette.ButtonText, rgb_to_qcolor(tokens['muted_fg']))
    palette.setColor(QPalette.Disabled, QPalette.Highlight, rgb_to_qcolor(tokens['muted']))
    
    app.setPalette(palette)


def _load_stylesheet(tokens):
    """Load the QSS template and replace token placeholders."""
    # Get the directory of this file
    current_dir = os.path.dirname(os.path.abspath(__file__))
    template_path = os.path.join(current_dir, 'app.qss.tpl')
    
    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            template = f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"Stylesheet template not found at {template_path}")
    
    # Replace all @{token} placeholders with actual values
    stylesheet = template
    for token, value in tokens.items():
        placeholder = f"@{{{token}}}"
        stylesheet = stylesheet.replace(placeholder, str(value))
    
    return stylesheet


def _get_available_font_family(font_stack):
    """
    Get the first available font from a CSS-style font stack.
    
    Args:
        font_stack: Comma-separated string of font families
        
    Returns:
        First available font family or system default
    """
    # Parse the font stack
    fonts = [font.strip().strip('"\'') for font in font_stack.split(',')]
    
    # Check which fonts are available
    available_fonts = QFont().families()
    
    for font in fonts:
        if font in available_fonts:
            return font
    
    # Fallback to system default
    return QFont().family()


def get_theme_tokens(dark=False):
    """
    Get Rose Solarized theme tokens for the specified theme.
    
    Args:
        dark: If True, return ROSE_SOLAR_DARK tokens; if False, return ROSE_SOLAR_LIGHT tokens
        
    Returns:
        Dictionary containing theme tokens
    """
    return ROSE_SOLAR_DARK if dark else ROSE_SOLAR_LIGHT


def get_color(token_name, dark=False):
    """
    Get a specific color value from the Rose Solarized theme.
    
    Args:
        token_name: Name of the color token (e.g., 'primary', 'background')
        dark: If True, use ROSE_SOLAR_DARK theme; if False, use ROSE_SOLAR_LIGHT theme
        
    Returns:
        RGB color string (e.g., 'rgb(221, 146, 182)')
    """
    tokens = ROSE_SOLAR_DARK if dark else ROSE_SOLAR_LIGHT
    return tokens.get(token_name, 'rgb(0, 0, 0)')


def get_radius(size='md', dark=False):
    """
    Get border radius value from the Rose Solarized theme.
    
    Args:
        size: Size of the radius ('sm', 'md', 'lg', 'xl')
        dark: If True, use ROSE_SOLAR_DARK theme; if False, use ROSE_SOLAR_LIGHT theme
        
    Returns:
        Radius value in pixels as string
    """
    tokens = ROSE_SOLAR_DARK if dark else ROSE_SOLAR_LIGHT
    return tokens.get(f'radius_{size}', '8')


def get_tracking(dark=False):
    """
    Get letter spacing (tracking) value from the Rose Solarized theme.
    
    Args:
        dark: If True, use ROSE_SOLAR_DARK theme; if False, use ROSE_SOLAR_LIGHT theme
        
    Returns:
        Tracking value as string
    """
    tokens = ROSE_SOLAR_DARK if dark else ROSE_SOLAR_LIGHT
    return tokens.get('tracking_normal', '0.125')
