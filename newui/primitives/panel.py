"""
Panel Component

A reusable panel component with consistent framing, margins, and styling.
Designed to be a container for grouping related content.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFrame, 
                             QScrollArea, QSizePolicy)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor
from typing import Optional, Union

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Theme tokens are now handled globally in main.py
from styles.effects import apply_shadow, get_panel_rounded_style


class Panel(QFrame):
    """
    A panel component with consistent framing and styling.
    
    Features:
    - Consistent margins and padding using design tokens
    - Optional border and background styling
    - Support for different panel variants
    - Scrollable content support
    - Proper accessibility
    
    Args:
        title (str, optional): Optional panel title
        variant (str): Panel variant ('default', 'elevated', 'outlined', 'filled')
        scrollable (bool): Whether the panel content should be scrollable
        parent (QWidget, optional): Parent widget
    """
    
    # Signals
    panel_clicked = pyqtSignal()  # Emitted when panel is clicked
    panel_double_clicked = pyqtSignal()  # Emitted when panel is double-clicked
    
    def __init__(self, title: str = "", variant: str = "default", 
                 scrollable: bool = False, parent=None):
        super().__init__(parent)
        
        # Store properties
        self._title = title
        self._variant = variant
        self._scrollable = scrollable
        self._content_widget = None
        
        # Theme tokens are now handled globally in main.py
        self.tokens = {}
        
        # Initialize UI
        self.init_ui()
        
        # Set object name for styling
        self.setObjectName("Panel")
    
    def init_ui(self):
        """Initialize the panel UI."""
        # Set frame properties
        self.setFrameStyle(QFrame.Box)
        self.setLineWidth(0)  # We'll handle borders with CSS
        
        if self._scrollable:
            # Create main layout for scrollable content
            self.main_layout = QVBoxLayout(self)
            self.main_layout.setContentsMargins(0, 0, 0, 0)
            self.main_layout.setSpacing(0)
            
            # Create scroll area for scrollable content
            self.scroll_area = QScrollArea()
            self.scroll_area.setObjectName("PanelScrollArea")
            self.scroll_area.setWidgetResizable(True)
            self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
            self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
            self.scroll_area.setFrameShape(QFrame.NoFrame)
            
            # Create content widget
            self._content_widget = QWidget()
            self._content_widget.setObjectName("PanelContent")
            self.scroll_area.setWidget(self._content_widget)
            
            # Create content layout
            self.content_layout = QVBoxLayout(self._content_widget)
            self.content_layout.setContentsMargins(32, 32, 32, 32)
            self.content_layout.setSpacing(16)
            
            self.main_layout.addWidget(self.scroll_area)
        else:
            # For non-scrollable, create content layout directly on self
            self.content_layout = QVBoxLayout(self)
            self.content_layout.setContentsMargins(32, 32, 32, 32)
            self.content_layout.setSpacing(16)
        
        # Apply styling
        self.apply_styling()
        
        # Connect mouse events for signals
        self.mousePressEvent = self._on_mouse_press
        self.mouseDoubleClickEvent = self._on_mouse_double_click
    
    def apply_styling(self):
        """Apply styling based on the panel variant."""
        # Use global QSS styling - no custom background colors
        # The panel will inherit the background from the global theme
        
        # Set attributes to ensure proper background rendering
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setAutoFillBackground(False)
        
        # Apply very subtle shadow for panels
        if self._variant == "elevated":
            apply_shadow(self, blur=6, x_offset=0, y_offset=2, color=QColor(0, 0, 0, 40))
        elif self._variant == "outlined":
            apply_shadow(self, blur=4, x_offset=0, y_offset=1, color=QColor(0, 0, 0, 25))
        elif self._variant == "filled":
            apply_shadow(self, blur=3, x_offset=0, y_offset=1, color=QColor(0, 0, 0, 25))
        else:  # default
            apply_shadow(self, blur=5, x_offset=0, y_offset=1, color=QColor(0, 0, 0, 30))
        
        # Add scroll area styling if scrollable
        if self._scrollable:
            scroll_style = """
                QScrollArea#PanelScrollArea {
                    background-color: transparent;
                    border: none;
                }
                
                QWidget#PanelContent {
                    background-color: transparent;
                }
            """
            self.setStyleSheet(scroll_style)
    
    def add_widget(self, widget: QWidget):
        """
        Add a widget to the panel content.
        
        Args:
            widget (QWidget): Widget to add
        """
        self.content_layout.addWidget(widget)
    
    def add_layout(self, layout: Union[QVBoxLayout, QHBoxLayout]):
        """
        Add a layout to the panel content.
        
        Args:
            layout (Union[QVBoxLayout, QHBoxLayout]): Layout to add
        """
        self.content_layout.addLayout(layout)
    
    def add_stretch(self, stretch: int = 0):
        """
        Add stretch to the panel content.
        
        Args:
            stretch (int): Stretch factor
        """
        self.content_layout.addStretch(stretch)
    
    def add_spacing(self, spacing: int):
        """
        Add spacing to the panel content.
        
        Args:
            spacing (int): Spacing in pixels
        """
        self.content_layout.addSpacing(spacing)
    
    def clear_content(self):
        """Clear all content from the panel."""
        while self.content_layout.count():
            child = self.content_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
            elif child.layout():
                # Clear layout recursively
                self._clear_layout(child.layout())
    
    def _clear_layout(self, layout):
        """Recursively clear a layout."""
        while layout.count():
            child = layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
            elif child.layout():
                self._clear_layout(child.layout())
    
    def set_content_margins(self, left: int, top: int, right: int, bottom: int):
        """
        Set the content margins.
        
        Args:
            left (int): Left margin
            top (int): Top margin
            right (int): Right margin
            bottom (int): Bottom margin
        """
        self.content_layout.setContentsMargins(left, top, right, bottom)
    
    def set_content_spacing(self, spacing: int):
        """
        Set the content spacing.
        
        Args:
            spacing (int): Spacing in pixels
        """
        self.content_layout.setSpacing(spacing)
    
    def set_variant(self, variant: str):
        """
        Set the panel variant and update styling.
        
        Args:
            variant (str): Panel variant ('default', 'elevated', 'outlined', 'filled')
        """
        if self._variant != variant and variant in ['default', 'elevated', 'outlined', 'filled']:
            self._variant = variant
            self.apply_styling()
    
    def set_clickable(self, clickable: bool):
        """
        Set whether the panel is clickable.
        
        Args:
            clickable (bool): Whether the panel should be clickable
        """
        if clickable:
            self.setCursor(Qt.PointingHandCursor)
        else:
            self.setCursor(Qt.ArrowCursor)
    
    def _on_mouse_press(self, event):
        """Handle mouse press events."""
        if event.button() == Qt.LeftButton:
            self.panel_clicked.emit()
        super().mousePressEvent(event)
    
    def _on_mouse_double_click(self, event):
        """Handle mouse double-click events."""
        if event.button() == Qt.LeftButton:
            self.panel_double_clicked.emit()
        super().mouseDoubleClickEvent(event)
    
    @property
    def title(self) -> str:
        """Get the current title."""
        return self._title
    
    @title.setter
    def title(self, value: str):
        """Set the title (currently not displayed, for future use)."""
        self._title = value
    
    @property
    def variant(self) -> str:
        """Get the current variant."""
        return self._variant
    
    @property
    def is_scrollable(self) -> bool:
        """Check if the panel is scrollable."""
        return self._scrollable
    
    def get_content_widget(self) -> Optional[QWidget]:
        """Get the content widget (for scrollable panels)."""
        return self._content_widget


class Card(Panel):
    """
    A card panel with elevated styling.
    
    This is a convenience class for creating card-like panels
    with elevated appearance.
    """
    
    def __init__(self, title: str = "", parent=None):
        super().__init__(title=title, variant="elevated", scrollable=False, parent=parent)
        self.setObjectName("Card")


class ScrollablePanel(Panel):
    """
    A scrollable panel for content that may overflow.
    
    This is a convenience class for creating scrollable panels
    with consistent styling.
    """
    
    def __init__(self, title: str = "", variant: str = "default", parent=None):
        super().__init__(title=title, variant=variant, scrollable=True, parent=parent)
        self.setObjectName("ScrollablePanel")


class OutlinedPanel(Panel):
    """
    An outlined panel with border styling.
    
    This is a convenience class for creating outlined panels
    with border emphasis.
    """
    
    def __init__(self, title: str = "", parent=None):
        super().__init__(title=title, variant="outlined", scrollable=False, parent=parent)
        self.setObjectName("OutlinedPanel")


class FilledPanel(Panel):
    """
    A filled panel with background styling.
    
    This is a convenience class for creating filled panels
    with background emphasis.
    """
    
    def __init__(self, title: str = "", parent=None):
        super().__init__(title=title, variant="filled", scrollable=False, parent=parent)
        self.setObjectName("FilledPanel")
