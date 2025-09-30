"""
Theme helper for automatic dark mode detection and gradient adjustments.
"""

from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QPalette
from PyQt5.QtCore import QObject, pyqtSignal


class ThemeHelper(QObject):
    """
    Theme helper that automatically adjusts UI elements based on system theme.
    
    Features:
    - Dark mode detection via palette analysis
    - Dynamic gradient adjustments for scrollbars
    - Automatic shadow and track alpha adjustments
    """
    
    # Signal emitted when theme changes
    themeChanged = pyqtSignal(bool)  # is_dark_mode
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._is_dark_mode = False
        self._last_palette_value = -1
        
        # Connect to application palette changes
        if QApplication.instance():
            QApplication.instance().paletteChanged.connect(self._on_palette_changed)
            self._update_theme()
    
    def _on_palette_changed(self):
        """Handle palette changes to detect theme switches."""
        self._update_theme()
    
    def _update_theme(self):
        """Update theme detection based on current palette."""
        if not QApplication.instance():
            return
        
        palette = QApplication.instance().palette()
        base_value = palette.color(QPalette.Base).value()
        
        # Detect dark mode: base color value < 128
        is_dark = base_value < 128
        
        # Only emit signal if theme actually changed
        if is_dark != self._is_dark_mode or base_value != self._last_palette_value:
            self._is_dark_mode = is_dark
            self._last_palette_value = base_value
            self.themeChanged.emit(is_dark)
    
    def is_dark_mode(self):
        """
        Check if the current theme is dark mode.
        
        Returns:
            bool: True if dark mode, False if light mode
        """
        return self._is_dark_mode
    
    def get_scrollbar_stylesheet(self, width=12):
        """
        Get scrollbar stylesheet with theme-appropriate colors.
        
        Args:
            width (int): Scrollbar width in pixels
            
        Returns:
            str: Complete scrollbar stylesheet
        """
        if self._is_dark_mode:
            return self._get_dark_scrollbar_stylesheet(width)
        else:
            return self._get_light_scrollbar_stylesheet(width)
    
    def _get_light_scrollbar_stylesheet(self, width):
        """Get light mode scrollbar stylesheet with gray theme."""
        return f"""
            QScrollBar:vertical {{
                background: rgba(240, 240, 240, 0.3);
                width: {width}px;
                border-radius: 6px;
                margin: 0px;
            }}
            
            QScrollBar::handle:vertical {{
                background: #bdc3c7;
                border-radius: 6px;
                min-height: 20px;
                margin: 2px;
            }}
            
            QScrollBar::handle:vertical:hover {{
                background: #95a5a6;
            }}
            
            QScrollBar::handle:vertical:pressed {{
                background: #7f8c8d;
            }}
            
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
                background: none;
            }}
            
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
                background: none;
            }}
            
            QScrollBar:horizontal {{
                background: rgba(240, 240, 240, 0.3);
                height: {width}px;
                border-radius: 6px;
                margin: 0px;
            }}
            
            QScrollBar::handle:horizontal {{
                background: #bdc3c7;
                border-radius: 6px;
                min-width: 20px;
                margin: 2px;
            }}
            
            QScrollBar::handle:horizontal:hover {{
                background: #95a5a6;
            }}
            
            QScrollBar::handle:horizontal:pressed {{
                background: #7f8c8d;
            }}
            
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
                width: 0px;
                background: none;
            }}
            
            QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
                background: none;
            }}
        """
    
    def _get_dark_scrollbar_stylesheet(self, width):
        """Get dark mode scrollbar stylesheet with gray theme and lighter colors."""
        return f"""
            QScrollBar:vertical {{
                background: rgba(60, 60, 60, 0.6);
                width: {width}px;
                border-radius: 6px;
                margin: 0px;
            }}
            
            QScrollBar::handle:vertical {{
                background: #7f8c8d;
                border-radius: 6px;
                min-height: 20px;
                margin: 2px;
            }}
            
            QScrollBar::handle:vertical:hover {{
                background: #95a5a6;
            }}
            
            QScrollBar::handle:vertical:pressed {{
                background: #bdc3c7;
            }}
            
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
                background: none;
            }}
            
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
                background: none;
            }}
            
            QScrollBar:horizontal {{
                background: rgba(60, 60, 60, 0.6);
                height: {width}px;
                border-radius: 6px;
                margin: 0px;
            }}
            
            QScrollBar::handle:horizontal {{
                background: #7f8c8d;
                border-radius: 6px;
                min-width: 20px;
                margin: 2px;
            }}
            
            QScrollBar::handle:horizontal:hover {{
                background: #95a5a6;
            }}
            
            QScrollBar::handle:horizontal:pressed {{
                background: #bdc3c7;
            }}
            
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
                width: 0px;
                background: none;
            }}
            
            QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
                background: none;
            }}
        """
    
    def get_card_stylesheet(self, padding=16):
        """
        Get card stylesheet with theme-appropriate colors.
        
        Args:
            padding (int): Card padding in pixels
            
        Returns:
            str: Complete card stylesheet
        """
        if self._is_dark_mode:
            return self._get_dark_card_stylesheet(padding)
        else:
            return self._get_light_card_stylesheet(padding)
    
    def _get_light_card_stylesheet(self, padding):
        """Get light mode card stylesheet."""
        return f"""
            QWidget#cardBody {{
                background-color: white;
                border-radius: 16px;
                padding: {padding}px;
            }}
        """
    
    def _get_dark_card_stylesheet(self, padding):
        """Get dark mode card stylesheet with lighter shadow."""
        return f"""
            QWidget#cardBody {{
                background-color: #2b2b2b;
                border-radius: 16px;
                padding: {padding}px;
                border: 1px solid rgba(255, 255, 255, 0.1);
            }}
        """
    
    def get_drop_shadow_color(self):
        """
        Get drop shadow color appropriate for current theme.
        
        Returns:
            str: RGBA color string for drop shadow
        """
        if self._is_dark_mode:
            return "rgba(255, 255, 255, 30)"  # Lighter shadow for dark mode
        else:
            return "rgba(0, 0, 0, 70)"  # Original shadow for light mode


# Global theme helper instance
_theme_helper = None

def get_theme_helper():
    """
    Get the global theme helper instance.
    
    Returns:
        ThemeHelper: Global theme helper instance
    """
    global _theme_helper
    if _theme_helper is None:
        _theme_helper = ThemeHelper()
    return _theme_helper
