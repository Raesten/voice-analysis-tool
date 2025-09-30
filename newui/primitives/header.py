"""
Header Component

A reusable header component for page and section headers with title and subtitle.
Supports different sizes and alignment options with proper accessibility.
"""

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from newui.theme_tokens import get_theme_tokens


class Header(QWidget):
    """
    A header component with title and optional subtitle.
    
    Features:
    - Multiple size variants (small, medium, large)
    - Optional subtitle support
    - Proper accessibility with ARIA labels
    - Consistent spacing using design tokens
    - Support for left/center/right alignment
    
    Args:
        title (str): Main header title
        subtitle (str, optional): Subtitle text below the title
        size (str): Header size variant ('small', 'medium', 'large')
        alignment (Qt.Alignment): Text alignment (default: Qt.AlignLeft)
        parent (QWidget, optional): Parent widget
    """
    
    # Signals
    title_changed = pyqtSignal(str)  # Emitted when title changes
    subtitle_changed = pyqtSignal(str)  # Emitted when subtitle changes
    
    def __init__(self, title: str = "", subtitle: str = "", 
                 size: str = "medium", alignment: Qt.Alignment = Qt.AlignLeft,
                 parent=None):
        super().__init__(parent)
        
        # Store properties
        self._title = title
        self._subtitle = subtitle
        self._size = size
        self._alignment = alignment
        
        # Get design tokens
        self.tokens = get_theme_tokens()
        
        # Initialize UI
        self.init_ui()
        
        # Set object name for styling
        self.setObjectName("Header")
    
    def init_ui(self):
        """Initialize the header UI."""
        # Create main layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(self.tokens.spacing.space_2)
        
        # Create title label
        self.title_label = QLabel(self._title)
        self.title_label.setObjectName("HeaderTitle")
        self.title_label.setAlignment(self._alignment)
        self.title_label.setWordWrap(True)
        
        # Create subtitle label (initially hidden)
        self.subtitle_label = QLabel(self._subtitle)
        self.subtitle_label.setObjectName("HeaderSubtitle")
        self.subtitle_label.setAlignment(self._alignment)
        self.subtitle_label.setWordWrap(True)
        self.subtitle_label.setVisible(bool(self._subtitle))
        
        # Add labels to layout
        layout.addWidget(self.title_label)
        layout.addWidget(self.subtitle_label)
        
        # Apply styling based on size
        self.apply_styling()
    
    def apply_styling(self):
        """Apply styling based on the current size variant."""
        # Get font sizes based on size variant
        if self._size == "small":
            title_font_size = self.tokens.typography.font_size_lg
            subtitle_font_size = self.tokens.typography.font_size_sm
            title_weight = self.tokens.typography.font_weight_semibold
        elif self._size == "large":
            title_font_size = self.tokens.typography.font_size_4xl
            subtitle_font_size = self.tokens.typography.font_size_lg
            title_weight = self.tokens.typography.font_weight_bold
        else:  # medium
            title_font_size = self.tokens.typography.font_size_2xl
            subtitle_font_size = self.tokens.typography.font_size_base
            title_weight = self.tokens.typography.font_weight_semibold
        
        # Apply title styling
        title_style = f"""
            QLabel#HeaderTitle {{
                color: {self.tokens.colors.text_primary};
                font-size: {title_font_size}px;
                font-weight: {title_weight};
                line-height: {self.tokens.typography.line_height_tight};
                margin: 0;
                padding: 0;
            }}
        """
        self.title_label.setStyleSheet(title_style)
        
        # Apply subtitle styling
        subtitle_style = f"""
            QLabel#HeaderSubtitle {{
                color: {self.tokens.colors.text_secondary};
                font-size: {subtitle_font_size}px;
                font-weight: {self.tokens.typography.font_weight_normal};
                line-height: {self.tokens.typography.line_height_normal};
                margin: 0;
                padding: 0;
            }}
        """
        self.subtitle_label.setStyleSheet(subtitle_style)
    
    @property
    def title(self) -> str:
        """Get the current title."""
        return self._title
    
    @title.setter
    def title(self, value: str):
        """Set the title and update the display."""
        if self._title != value:
            self._title = value
            self.title_label.setText(value)
            self.title_changed.emit(value)
    
    @property
    def subtitle(self) -> str:
        """Get the current subtitle."""
        return self._subtitle
    
    @subtitle.setter
    def subtitle(self, value: str):
        """Set the subtitle and update the display."""
        if self._subtitle != value:
            self._subtitle = value
            self.subtitle_label.setText(value)
            self.subtitle_label.setVisible(bool(value))
            self.subtitle_changed.emit(value)
    
    @property
    def size(self) -> str:
        """Get the current size variant."""
        return self._size
    
    @size.setter
    def size(self, value: str):
        """Set the size variant and update styling."""
        if self._size != value and value in ["small", "medium", "large"]:
            self._size = value
            self.apply_styling()
    
    @property
    def alignment(self) -> Qt.Alignment:
        """Get the current text alignment."""
        return self._alignment
    
    @alignment.setter
    def alignment(self, value: Qt.Alignment):
        """Set the text alignment."""
        if self._alignment != value:
            self._alignment = value
            self.title_label.setAlignment(value)
            self.subtitle_label.setAlignment(value)
    
    def set_title(self, title: str):
        """Set the title (convenience method)."""
        self.title = title
    
    def set_subtitle(self, subtitle: str):
        """Set the subtitle (convenience method)."""
        self.subtitle = subtitle
    
    def set_size(self, size: str):
        """Set the size variant (convenience method)."""
        self.size = size
    
    def set_alignment(self, alignment: Qt.Alignment):
        """Set the text alignment (convenience method)."""
        self.alignment = alignment
    
    def clear_subtitle(self):
        """Clear the subtitle."""
        self.subtitle = ""
    
    def get_accessible_name(self) -> str:
        """Get accessible name for screen readers."""
        if self._subtitle:
            return f"{self._title}, {self._subtitle}"
        return self._title
    
    def set_accessible_name(self, name: str):
        """Set accessible name for screen readers."""
        self.setAccessibleName(name)
        self.title_label.setAccessibleName(f"Title: {name}")
        if self.subtitle_label.isVisible():
            self.subtitle_label.setAccessibleName(f"Subtitle: {name}")


class SectionHeader(Header):
    """
    A specialized header for section headers within pages.
    
    This is a convenience class that creates a medium-sized header
    with consistent styling for section headers.
    """
    
    def __init__(self, title: str = "", subtitle: str = "", parent=None):
        super().__init__(title, subtitle, size="medium", parent=parent)
        self.setObjectName("SectionHeader")


class PageHeader(Header):
    """
    A specialized header for page headers.
    
    This is a convenience class that creates a large header
    with consistent styling for page headers.
    """
    
    def __init__(self, title: str = "", subtitle: str = "", parent=None):
        super().__init__(title, subtitle, size="large", parent=parent)
        self.setObjectName("PageHeader")


class CardHeader(Header):
    """
    A specialized header for card headers.
    
    This is a convenience class that creates a small header
    with consistent styling for card headers.
    """
    
    def __init__(self, title: str = "", subtitle: str = "", parent=None):
        super().__init__(title, subtitle, size="small", parent=parent)
        self.setObjectName("CardHeader")
