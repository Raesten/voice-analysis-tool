#!/usr/bin/env python3
"""
Theme Tokens System for Voice Analysis Tool

This module provides a centralized theme system using design tokens
for consistent styling across the new UI.
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum


class ColorScheme(Enum):
    """Available color schemes."""
    LIGHT = "light"
    DARK = "dark"
    HIGH_CONTRAST = "high_contrast"


@dataclass
class ColorTokens:
    """Color design tokens."""
    # Primary colors
    primary: str
    primary_hover: str
    primary_active: str
    
    # Secondary colors
    secondary: str
    secondary_hover: str
    secondary_active: str
    
    # Accent colors
    accent: str
    accent_hover: str
    accent_active: str
    
    # Neutral colors
    background: str
    surface: str
    surface_variant: str
    
    # Text colors
    text_primary: str
    text_secondary: str
    text_inverse: str
    
    # Status colors
    success: str
    warning: str
    error: str
    info: str
    danger: str
    
    # Border colors
    border: str
    border_light: str
    border_dark: str
    
    # Shadow colors
    shadow_light: str
    
    # Interactive states
    hover_overlay: str
    focus_ring: str
    disabled_overlay: str
    
    # Additional colors
    selection: str
    highlight: str
    link: str
    link_hover: str
    focus: str
    
    # Disabled states
    primary_disabled: str
    secondary_disabled: str
    text_disabled: str
    
    # Background colors
    danger_bg: str
    success_bg: str
    warning_bg: str
    info_bg: str


@dataclass
class TypographyTokens:
    """Typography design tokens."""
    # Font families
    font_family_primary: str
    font_family_mono: str
    
    # Font sizes
    font_size_xs: str
    font_size_sm: str
    font_size_base: str
    font_size_lg: str
    font_size_xl: str
    font_size_2xl: str
    font_size_3xl: str
    font_size_4xl: str
    
    # Font weights
    font_weight_light: int
    font_weight_normal: int
    font_weight_medium: int
    font_weight_semibold: int
    font_weight_bold: int
    
    # Line heights
    line_height_tight: str
    line_height_normal: str
    line_height_relaxed: str


@dataclass
class SpacingTokens:
    """Spacing design tokens."""
    # Base spacing unit (8px)
    space_unit: int = 8
    
    # Spacing scale (integers for layout, strings for CSS)
    space_0: int = 0
    space_1: int = 4     # 0.5 * space_unit
    space_2: int = 8     # 1 * space_unit
    space_3: int = 12    # 1.5 * space_unit
    space_4: int = 16    # 2 * space_unit
    space_5: int = 20    # 2.5 * space_unit
    space_6: int = 24    # 3 * space_unit
    space_8: int = 32    # 4 * space_unit
    space_10: int = 40   # 5 * space_unit
    space_12: int = 48   # 6 * space_unit
    space_16: int = 64   # 8 * space_unit
    space_20: int = 80   # 10 * space_unit
    space_24: int = 96   # 12 * space_unit
    
    # CSS string versions
    space_0_css: str = "0px"
    space_1_css: str = "4px"
    space_2_css: str = "8px"
    space_3_css: str = "12px"
    space_4_css: str = "16px"
    space_5_css: str = "20px"
    space_6_css: str = "24px"
    space_8_css: str = "32px"
    space_10_css: str = "40px"
    space_12_css: str = "48px"
    space_16_css: str = "64px"
    space_20_css: str = "80px"
    space_24_css: str = "96px"


@dataclass
class BorderRadiusTokens:
    """Border radius design tokens."""
    radius_none: str = "0px"
    radius_sm: str = "4px"
    radius_base: str = "8px"
    radius_lg: str = "12px"
    radius_xl: str = "16px"
    radius_2xl: str = "24px"
    radius_full: str = "9999px"


@dataclass
class ShadowTokens:
    """Shadow design tokens."""
    shadow_sm: str = "0 1px 2px 0 rgba(0, 0, 0, 0.05)"
    shadow_base: str = "0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06)"
    shadow_md: str = "0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)"
    shadow_lg: str = "0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)"
    shadow_xl: str = "0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)"


@dataclass
class ThemeTokens:
    """Complete theme tokens."""
    colors: ColorTokens
    typography: TypographyTokens
    spacing: SpacingTokens
    border_radius: BorderRadiusTokens
    shadows: ShadowTokens
    
    # Animation tokens
    transition_fast: str = "150ms ease-in-out"
    transition_base: str = "250ms ease-in-out"
    transition_slow: str = "350ms ease-in-out"
    
    # Z-index tokens
    z_dropdown: int = 1000
    z_sticky: int = 1020
    z_fixed: int = 1030
    z_modal_backdrop: int = 1040
    z_modal: int = 1050
    z_popover: int = 1060
    z_tooltip: int = 1070


class ThemeManager:
    """Manages theme tokens and provides CSS generation."""
    
    def __init__(self):
        self.current_scheme = ColorScheme.LIGHT
        self.themes = {
            ColorScheme.LIGHT: self._create_light_theme(),
            ColorScheme.DARK: self._create_dark_theme(),
            ColorScheme.HIGH_CONTRAST: self._create_high_contrast_theme()
        }
    
    def _create_light_theme(self) -> ThemeTokens:
        """Create light theme tokens."""
        return ThemeTokens(
            colors=ColorTokens(
                # Primary colors (blue)
                primary="#007bff",
                primary_hover="#0056b3",
                primary_active="#004085",
                
                # Secondary colors (gray)
                secondary="#6c757d",
                secondary_hover="#545b62",
                secondary_active="#3d4449",
                
                # Accent colors (green)
                accent="#28a745",
                accent_hover="#1e7e34",
                accent_active="#155724",
                
                # Neutral colors
                background="#ffffff",
                surface="#f8f9fa",
                surface_variant="#e9ecef",
                
                # Text colors
                text_primary="#212529",
                text_secondary="#6c757d",
                text_inverse="#ffffff",
                
                # Status colors
                success="#28a745",
                warning="#ffc107",
                error="#dc3545",
                info="#17a2b8",
                danger="#dc3545",
                
                # Border colors
                border="#dee2e6",
                border_light="#e9ecef",
                border_dark="#adb5bd",
                
                # Shadow colors
                shadow_light="rgba(0, 0, 0, 0.1)",
                
                # Interactive states
                hover_overlay="rgba(0, 0, 0, 0.05)",
                focus_ring="#007bff",
                disabled_overlay="rgba(255, 255, 255, 0.6)",
                
                # Additional colors
                selection="#007bff",
                highlight="#fff3cd",
                link="#007bff",
                link_hover="#0056b3",
                focus="#007bff",
                
                # Disabled states
                primary_disabled="#6c757d",
                secondary_disabled="#adb5bd",
                text_disabled="#adb5bd",
                
                # Background colors
                danger_bg="#f8d7da",
                success_bg="#d4edda",
                warning_bg="#fff3cd",
                info_bg="#d1ecf1"
            ),
            typography=TypographyTokens(
                font_family_primary="'Segoe UI', 'Roboto', 'Helvetica Neue', Arial, sans-serif",
                font_family_mono="'Fira Code', 'Monaco', 'Consolas', 'Liberation Mono', 'Courier New', monospace",
                font_size_xs="12px",
                font_size_sm="14px",
                font_size_base="16px",
                font_size_lg="18px",
                font_size_xl="20px",
                font_size_2xl="24px",
                font_size_3xl="30px",
                font_size_4xl="36px",
                font_weight_light=300,
                font_weight_normal=400,
                font_weight_medium=500,
                font_weight_semibold=600,
                font_weight_bold=700,
                line_height_tight="1.25",
                line_height_normal="1.5",
                line_height_relaxed="1.75"
            ),
            spacing=SpacingTokens(),
            border_radius=BorderRadiusTokens(),
            shadows=ShadowTokens()
        )
    
    def _create_dark_theme(self) -> ThemeTokens:
        """Create dark theme tokens."""
        return ThemeTokens(
            colors=ColorTokens(
                # Primary colors (blue)
                primary="#0d6efd",
                primary_hover="#0b5ed7",
                primary_active="#0a58ca",
                
                # Secondary colors (gray)
                secondary="#6c757d",
                secondary_hover="#5c636a",
                secondary_active="#495057",
                
                # Accent colors (green)
                accent="#198754",
                accent_hover="#157347",
                accent_active="#146c43",
                
                # Neutral colors
                background="#212529",
                surface="#343a40",
                surface_variant="#495057",
                
                # Text colors
                text_primary="#ffffff",
                text_secondary="#adb5bd",
                text_inverse="#212529",
                
                # Status colors
                success="#198754",
                warning="#ffc107",
                error="#dc3545",
                info="#0dcaf0",
                danger="#dc3545",
                
                # Border colors
                border="#495057",
                border_light="#6c757d",
                border_dark="#343a40",
                
                # Shadow colors
                shadow_light="rgba(0, 0, 0, 0.3)",
                
                # Interactive states
                hover_overlay="rgba(255, 255, 255, 0.1)",
                focus_ring="#0d6efd",
                disabled_overlay="rgba(0, 0, 0, 0.6)",
                
                # Additional colors
                selection="#0d6efd",
                highlight="#664d03",
                link="#0d6efd",
                link_hover="#0b5ed7",
                focus="#0d6efd",
                
                # Disabled states
                primary_disabled="#6c757d",
                secondary_disabled="#495057",
                text_disabled="#6c757d",
                
                # Background colors
                danger_bg="#721c24",
                success_bg="#155724",
                warning_bg="#856404",
                info_bg="#0c5460"
            ),
            typography=TypographyTokens(
                font_family_primary="'Segoe UI', 'Roboto', 'Helvetica Neue', Arial, sans-serif",
                font_family_mono="'Fira Code', 'Monaco', 'Consolas', 'Liberation Mono', 'Courier New', monospace",
                font_size_xs="12px",
                font_size_sm="14px",
                font_size_base="16px",
                font_size_lg="18px",
                font_size_xl="20px",
                font_size_2xl="24px",
                font_size_3xl="30px",
                font_size_4xl="36px",
                font_weight_light=300,
                font_weight_normal=400,
                font_weight_medium=500,
                font_weight_semibold=600,
                font_weight_bold=700,
                line_height_tight="1.25",
                line_height_normal="1.5",
                line_height_relaxed="1.75"
            ),
            spacing=SpacingTokens(),
            border_radius=BorderRadiusTokens(),
            shadows=ShadowTokens()
        )
    
    def _create_high_contrast_theme(self) -> ThemeTokens:
        """Create high contrast theme tokens."""
        return ThemeTokens(
            colors=ColorTokens(
                # Primary colors (high contrast blue)
                primary="#0000ff",
                primary_hover="#0000cc",
                primary_active="#000099",
                
                # Secondary colors (high contrast gray)
                secondary="#000000",
                secondary_hover="#333333",
                secondary_active="#666666",
                
                # Accent colors (high contrast green)
                accent="#008000",
                accent_hover="#006600",
                accent_active="#004400",
                
                # Neutral colors
                background="#ffffff",
                surface="#ffffff",
                surface_variant="#f0f0f0",
                
                # Text colors
                text_primary="#000000",
                text_secondary="#000000",
                text_inverse="#ffffff",
                
                # Status colors
                success="#008000",
                warning="#ff8000",
                error="#ff0000",
                info="#0080ff",
                danger="#ff0000",
                
                # Border colors
                border="#000000",
                border_light="#666666",
                border_dark="#000000",
                
                # Shadow colors
                shadow_light="rgba(0, 0, 0, 0.5)",
                
                # Interactive states
                hover_overlay="rgba(0, 0, 0, 0.1)",
                focus_ring="#0000ff",
                disabled_overlay="rgba(255, 255, 255, 0.8)",
                
                # Additional colors
                selection="#0000ff",
                highlight="#ffff00",
                link="#0000ff",
                link_hover="#0000cc",
                focus="#0000ff",
                
                # Disabled states
                primary_disabled="#666666",
                secondary_disabled="#999999",
                text_disabled="#666666",
                
                # Background colors
                danger_bg="#ffcccc",
                success_bg="#ccffcc",
                warning_bg="#ffffcc",
                info_bg="#ccccff"
            ),
            typography=TypographyTokens(
                font_family_primary="Arial, sans-serif",
                font_family_mono="'Courier New', monospace",
                font_size_xs="14px",
                font_size_sm="16px",
                font_size_base="18px",
                font_size_lg="20px",
                font_size_xl="22px",
                font_size_2xl="26px",
                font_size_3xl="32px",
                font_size_4xl="38px",
                font_weight_light=400,
                font_weight_normal=500,
                font_weight_medium=600,
                font_weight_semibold=700,
                font_weight_bold=800,
                line_height_tight="1.2",
                line_height_normal="1.4",
                line_height_relaxed="1.6"
            ),
            spacing=SpacingTokens(),
            border_radius=BorderRadiusTokens(),
            shadows=ShadowTokens()
        )
    
    def get_current_theme(self) -> ThemeTokens:
        """Get the current theme tokens."""
        return self.themes[self.current_scheme]
    
    def set_color_scheme(self, scheme: ColorScheme):
        """Set the current color scheme."""
        self.current_scheme = scheme
    
    def generate_css(self, component: str = "all") -> str:
        """Generate CSS from theme tokens."""
        theme = self.get_current_theme()
        
        if component == "all":
            return self._generate_all_css(theme)
        elif component == "buttons":
            return self._generate_button_css(theme)
        elif component == "forms":
            return self._generate_form_css(theme)
        elif component == "layout":
            return self._generate_layout_css(theme)
        else:
            return ""
    
    def _generate_all_css(self, theme: ThemeTokens) -> str:
        """Generate complete CSS stylesheet."""
        return f"""
        /* Voice Analysis Tool - Theme Styles */
        
        /* Base styles */
        QWidget {{
            font-family: {theme.typography.font_family_primary};
            font-size: {theme.typography.font_size_base};
            color: {theme.colors.text_primary};
            background-color: {theme.colors.background};
        }}
        
        /* Headers */
        QLabel[objectName="PageHeader"] {{
            font-size: {theme.typography.font_size_3xl};
            font-weight: {theme.typography.font_weight_bold};
            color: {theme.colors.text_primary};
            margin: {theme.spacing.space_6} 0;
        }}
        
        QLabel[objectName="SectionHeader"] {{
            font-size: {theme.typography.font_size_xl};
            font-weight: {theme.typography.font_weight_semibold};
            color: {theme.colors.text_primary};
            margin: {theme.spacing.space_4} 0;
        }}
        
        QLabel[objectName="BodyText"] {{
            font-size: {theme.typography.font_size_base};
            font-weight: {theme.typography.font_weight_normal};
            color: {theme.colors.text_secondary};
            line-height: {theme.typography.line_height_normal};
        }}
        
        /* Buttons */
        QPushButton[objectName="PrimaryButton"] {{
            background-color: {theme.colors.primary};
            color: {theme.colors.text_inverse};
            border: none;
            border-radius: {theme.border_radius.radius_base};
            padding: {theme.spacing.space_3} {theme.spacing.space_6};
            font-size: {theme.typography.font_size_base};
            font-weight: {theme.typography.font_weight_semibold};
            min-height: 44px;
        }}
        
        QPushButton[objectName="PrimaryButton"]:hover {{
            background-color: {theme.colors.primary_hover};
        }}
        
        QPushButton[objectName="PrimaryButton"]:pressed {{
            background-color: {theme.colors.primary_active};
        }}
        
        QPushButton[objectName="SecondaryButton"] {{
            background-color: {theme.colors.secondary};
            color: {theme.colors.text_inverse};
            border: none;
            border-radius: {theme.border_radius.radius_base};
            padding: {theme.spacing.space_3} {theme.spacing.space_6};
            font-size: {theme.typography.font_size_base};
            font-weight: {theme.typography.font_weight_semibold};
            min-height: 44px;
        }}
        
        QPushButton[objectName="SecondaryButton"]:hover {{
            background-color: {theme.colors.secondary_hover};
        }}
        
        QPushButton[objectName="TertiaryButton"] {{
            background-color: {theme.colors.accent};
            color: {theme.colors.text_inverse};
            border: none;
            border-radius: {theme.border_radius.radius_base};
            padding: {theme.spacing.space_3} {theme.spacing.space_6};
            font-size: {theme.typography.font_size_base};
            font-weight: {theme.typography.font_weight_semibold};
            min-height: 44px;
        }}
        
        QPushButton[objectName="TertiaryButton"]:hover {{
            background-color: {theme.colors.accent_hover};
        }}
        
        /* Form elements */
        QLineEdit, QTextEdit, QComboBox {{
            border: 2px solid {theme.colors.border};
            border-radius: {theme.border_radius.radius_base};
            padding: {theme.spacing.space_2} {theme.spacing.space_3};
            background-color: {theme.colors.background};
            color: {theme.colors.text_primary};
            font-size: {theme.typography.font_size_base};
        }}
        
        QLineEdit:focus, QTextEdit:focus, QComboBox:focus {{
            border-color: {theme.colors.focus_ring};
            outline: none;
        }}
        
        /* Layout */
        QMainWindow {{
            background-color: {theme.colors.background};
        }}
        
        QWidget[objectName="Surface"] {{
            background-color: {theme.colors.surface};
            border-radius: {theme.border_radius.radius_lg};
            padding: {theme.spacing.space_6};
        }}
        
        QWidget[objectName="SurfaceVariant"] {{
            background-color: {theme.colors.surface_variant};
            border-radius: {theme.border_radius.radius_base};
            padding: {theme.spacing.space_4};
        }}
        """
    
    def _generate_button_css(self, theme: ThemeTokens) -> str:
        """Generate button-specific CSS."""
        return self._generate_all_css(theme)  # Simplified for now
    
    def _generate_form_css(self, theme: ThemeTokens) -> str:
        """Generate form-specific CSS."""
        return self._generate_all_css(theme)  # Simplified for now
    
    def _generate_layout_css(self, theme: ThemeTokens) -> str:
        """Generate layout-specific CSS."""
        return self._generate_all_css(theme)  # Simplified for now


# Global theme manager instance
theme_manager = ThemeManager()


def get_theme_manager() -> ThemeManager:
    """Get the global theme manager instance."""
    return theme_manager


def apply_theme_to_app(app, color_scheme: ColorScheme = ColorScheme.LIGHT):
    """Apply theme to a QApplication."""
    theme_manager.set_color_scheme(color_scheme)
    css = theme_manager.generate_css()
    
    # Add ghost pill styling for wizard buttons
    wizard_ghost_pill_css = """
        /* Wizard Button Ghost Pill Styling - Multiple Selector Approaches */
        
        /* Approach 1: Direct object name selectors */
        #__qt__passive_wizardbutton0,
        #__qt__passive_wizardbutton1,
        #qt_wizard_finish,
        #qt_wizard_cancel {
            background-color: transparent !important;
            border: 1px solid palette(mid) !important;
            border-radius: 20px !important;
            padding: 8px 16px !important;
            font-weight: 500 !important;
            min-width: 80px !important;
            color: palette(button-text) !important;
        }

        #__qt__passive_wizardbutton0:hover,
        #__qt__passive_wizardbutton1:hover,
        #qt_wizard_finish:hover,
        #qt_wizard_cancel:hover {
            background-color: palette(alternate-base) !important;
            border-color: palette(mid) !important;
            color: palette(button-text) !important;
        }

        #__qt__passive_wizardbutton0:pressed,
        #__qt__passive_wizardbutton1:pressed,
        #qt_wizard_finish:pressed,
        #qt_wizard_cancel:pressed {
            background-color: palette(midlight) !important;
            border-color: palette(mid) !important;
            color: palette(button-text) !important;
        }

        #__qt__passive_wizardbutton0:disabled,
        #__qt__passive_wizardbutton1:disabled,
        #qt_wizard_finish:disabled,
        #qt_wizard_cancel:disabled {
            background-color: transparent !important;
            color: palette(placeholder-text) !important;
            border-color: palette(placeholder-text) !important;
            opacity: 0.5 !important;
        }
        
        /* Approach 2: QWizard context selectors */
        QWizard #__qt__passive_wizardbutton0,
        QWizard #__qt__passive_wizardbutton1,
        QWizard #qt_wizard_finish,
        QWizard #qt_wizard_cancel {
            background-color: transparent !important;
            border: 1px solid palette(mid) !important;
            border-radius: 20px !important;
            padding: 8px 16px !important;
            font-weight: 500 !important;
            min-width: 80px !important;
            color: palette(button-text) !important;
        }
    """
    
    # Combine theme CSS with wizard ghost pill styling
    combined_css = css + wizard_ghost_pill_css
    app.setStyleSheet(combined_css)
    
    # Automatically load hover effects after theme application
    try:
        import sys
        import os
        # Add styles directory to path
        styles_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "styles")
        if styles_dir not in sys.path:
            sys.path.insert(0, styles_dir)
        
        from load_hover_effects import load_hover_effects
        load_hover_effects()
    except Exception as e:
        # Don't fail if hover effects can't be loaded
        print(f"Warning: Could not load hover effects: {e}")


def get_theme_tokens() -> ThemeTokens:
    """Get current theme tokens."""
    return theme_manager.get_current_theme()
