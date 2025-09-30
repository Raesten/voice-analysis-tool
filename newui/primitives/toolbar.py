"""
Toolbar Component

A reusable toolbar component with left and right action sections,
designed for consistent action placement and styling.
"""

from PyQt5.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QFrame, 
                             QSpacerItem, QSizePolicy, QButtonGroup)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from typing import List, Union, Optional

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from newui.theme_tokens import get_theme_tokens


class Toolbar(QWidget):
    """
    A toolbar component with left and right action sections.
    
    Features:
    - Left section for primary actions (back, menu, etc.)
    - Right section for CTAs and secondary actions
    - Consistent spacing and styling
    - Support for button groups
    - Optional title display
    - Proper accessibility
    
    Args:
        title (str, optional): Optional toolbar title
        show_separator (bool): Whether to show separator line
        parent (QWidget, optional): Parent widget
    """
    
    # Signals
    action_triggered = pyqtSignal(str)  # action_name
    left_action_triggered = pyqtSignal(str)  # action_name
    right_action_triggered = pyqtSignal(str)  # action_name
    
    def __init__(self, title: str = "", show_separator: bool = True, parent=None):
        super().__init__(parent)
        
        # Store properties
        self._title = title
        self._show_separator = show_separator
        self._left_actions = []
        self._right_actions = []
        self._button_groups = {}  # Store button groups by name
        
        # Get design tokens
        self.tokens = get_theme_tokens()
        
        # Initialize UI
        self.init_ui()
        
        # Set object name for styling
        self.setObjectName("Toolbar")
    
    def init_ui(self):
        """Initialize the toolbar UI."""
        # Create main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Create toolbar content
        self.toolbar_content = QWidget()
        self.toolbar_content.setObjectName("ToolbarContent")
        main_layout.addWidget(self.toolbar_content)
        
        # Create horizontal layout for toolbar content
        self.toolbar_layout = QHBoxLayout(self.toolbar_content)
        self.toolbar_layout.setContentsMargins(
            self.tokens.spacing.space_6, self.tokens.spacing.space_4,
            self.tokens.spacing.space_6, self.tokens.spacing.space_4
        )
        self.toolbar_layout.setSpacing(self.tokens.spacing.space_4)
        
        # Create left section
        self.left_section = QWidget()
        self.left_section.setObjectName("ToolbarLeftSection")
        self.left_layout = QHBoxLayout(self.left_section)
        self.left_layout.setContentsMargins(0, 0, 0, 0)
        self.left_layout.setSpacing(self.tokens.spacing.space_2)
        
        # Create right section
        self.right_section = QWidget()
        self.right_section.setObjectName("ToolbarRightSection")
        self.right_layout = QHBoxLayout(self.right_section)
        self.right_layout.setContentsMargins(0, 0, 0, 0)
        self.right_layout.setSpacing(self.tokens.spacing.space_2)
        
        # Add sections to toolbar layout
        self.toolbar_layout.addWidget(self.left_section)
        self.toolbar_layout.addItem(QSpacerItem(0, 0, QSizePolicy.Expanding, QSizePolicy.Expanding))
        self.toolbar_layout.addWidget(self.right_section)
        
        # Create separator if requested
        if self._show_separator:
            self.separator = QFrame()
            self.separator.setObjectName("ToolbarSeparator")
            self.separator.setFrameShape(QFrame.HLine)
            self.separator.setFrameShadow(QFrame.Sunken)
            main_layout.addWidget(self.separator)
        
        # Apply styling
        self.apply_styling()
    
    def apply_styling(self):
        """Apply styling to the toolbar."""
        # Style the toolbar content
        toolbar_style = f"""
            QWidget#ToolbarContent {{
                background-color: {self.tokens.colors.surface};
                border: none;
            }}
            
            QWidget#ToolbarLeftSection {{
                background-color: transparent;
            }}
            
            QWidget#ToolbarRightSection {{
                background-color: transparent;
            }}
        """
        self.toolbar_content.setStyleSheet(toolbar_style)
        
        if self._show_separator and hasattr(self, 'separator'):
            # Style the separator
            separator_style = f"""
                QFrame#ToolbarSeparator {{
                    color: {self.tokens.colors.border};
                    background-color: {self.tokens.colors.border};
                    border: none;
                    height: 1px;
                }}
            """
            self.separator.setStyleSheet(separator_style)
    
    def add_left_action(self, widget: QWidget, action_name: str = ""):
        """
        Add an action to the left section.
        
        Args:
            widget (QWidget): Widget to add (usually a button)
            action_name (str): Name for the action (for signals)
        """
        self.left_layout.addWidget(widget)
        self._left_actions.append((widget, action_name))
        
        # Connect signals if it's a button-like widget
        self.connect_action_signals(widget, action_name, "left")
    
    def add_right_action(self, widget: QWidget, action_name: str = ""):
        """
        Add an action to the right section.
        
        Args:
            widget (QWidget): Widget to add (usually a button)
            action_name (str): Name for the action (for signals)
        """
        self.right_layout.addWidget(widget)
        self._right_actions.append((widget, action_name))
        
        # Connect signals if it's a button-like widget
        self.connect_action_signals(widget, action_name, "right")
    
    def connect_action_signals(self, widget: QWidget, action_name: str, section: str):
        """Connect action signals for the widget."""
        if hasattr(widget, 'clicked'):
            # Connect clicked signal
            widget.clicked.connect(lambda: self.emit_action_signal(action_name, section))
        elif hasattr(widget, 'toggled'):
            # Connect toggled signal for checkable widgets
            widget.toggled.connect(lambda checked: self.emit_action_signal(action_name, section))
        elif hasattr(widget, 'activated'):
            # Connect activated signal for combo boxes
            widget.activated.connect(lambda: self.emit_action_signal(action_name, section))
    
    def emit_action_signal(self, action_name: str, section: str):
        """Emit action signals."""
        if action_name:
            self.action_triggered.emit(action_name)
            if section == "left":
                self.left_action_triggered.emit(action_name)
            elif section == "right":
                self.right_action_triggered.emit(action_name)
    
    def add_button_group(self, group_name: str, buttons: List[QWidget], 
                        exclusive: bool = True) -> QButtonGroup:
        """
        Add a button group to the toolbar.
        
        Args:
            group_name (str): Name for the button group
            buttons (List[QWidget]): List of buttons to add to the group
            exclusive (bool): Whether only one button can be selected
            
        Returns:
            QButtonGroup: The created button group
        """
        button_group = QButtonGroup(self)
        button_group.setExclusive(exclusive)
        
        for button in buttons:
            button_group.addButton(button)
        
        self._button_groups[group_name] = button_group
        return button_group
    
    def get_button_group(self, group_name: str) -> Optional[QButtonGroup]:
        """
        Get a button group by name.
        
        Args:
            group_name (str): Name of the button group
            
        Returns:
            QButtonGroup or None: The button group if found
        """
        return self._button_groups.get(group_name)
    
    def add_separator(self, section: str = "left"):
        """
        Add a separator to the specified section.
        
        Args:
            section (str): Section to add separator to ("left" or "right")
        """
        separator = QFrame()
        separator.setObjectName("ToolbarSeparator")
        separator.setFrameShape(QFrame.VLine)
        separator.setFrameShadow(QFrame.Sunken)
        
        # Style the separator
        separator_style = f"""
            QFrame#ToolbarSeparator {{
                color: {self.tokens.colors.border};
                background-color: {self.tokens.colors.border};
                border: none;
                width: 1px;
            }}
        """
        separator.setStyleSheet(separator_style)
        
        if section == "left":
            self.left_layout.addWidget(separator)
        else:
            self.right_layout.addWidget(separator)
    
    def add_spacer(self, section: str = "left", size: int = None):
        """
        Add a spacer to the specified section.
        
        Args:
            section (str): Section to add spacer to ("left" or "right")
            size (int, optional): Spacer size in pixels
        """
        spacer_size = size or self.tokens.spacing.space_4
        spacer = QSpacerItem(spacer_size, 0, QSizePolicy.Preferred, QSizePolicy.Preferred)
        
        if section == "left":
            self.left_layout.addItem(spacer)
        else:
            self.right_layout.addItem(spacer)
    
    def clear_section(self, section: str):
        """
        Clear all actions from the specified section.
        
        Args:
            section (str): Section to clear ("left" or "right")
        """
        if section == "left":
            while self.left_layout.count():
                child = self.left_layout.takeAt(0)
                if child.widget():
                    child.widget().deleteLater()
            self._left_actions.clear()
        else:
            while self.right_layout.count():
                child = self.right_layout.takeAt(0)
                if child.widget():
                    child.widget().deleteLater()
            self._right_actions.clear()
    
    def clear_all(self):
        """Clear all actions from both sections."""
        self.clear_section("left")
        self.clear_section("right")
        self._button_groups.clear()
    
    def set_section_alignment(self, section: str, alignment: Qt.Alignment):
        """
        Set the alignment for a section.
        
        Args:
            section (str): Section to align ("left" or "right")
            alignment (Qt.Alignment): Alignment to set
        """
        if section == "left":
            self.left_layout.setAlignment(alignment)
        else:
            self.right_layout.setAlignment(alignment)
    
    def set_action_spacing(self, spacing: int):
        """
        Set the spacing between actions.
        
        Args:
            spacing (int): Spacing in pixels
        """
        self.left_layout.setSpacing(spacing)
        self.right_layout.setSpacing(spacing)
    
    @property
    def title(self) -> str:
        """Get the current title."""
        return self._title
    
    @title.setter
    def title(self, value: str):
        """Set the title (currently not displayed, for future use)."""
        self._title = value
    
    def get_left_actions(self) -> List[tuple]:
        """Get all left section actions."""
        return self._left_actions.copy()
    
    def get_right_actions(self) -> List[tuple]:
        """Get all right section actions."""
        return self._right_actions.copy()
    
    def get_action_by_name(self, action_name: str) -> Optional[QWidget]:
        """
        Get an action widget by name.
        
        Args:
            action_name (str): Name of the action
            
        Returns:
            QWidget or None: The action widget if found
        """
        # Search left actions
        for widget, name in self._left_actions:
            if name == action_name:
                return widget
        
        # Search right actions
        for widget, name in self._right_actions:
            if name == action_name:
                return widget
        
        return None


class PageToolbar(Toolbar):
    """
    A specialized toolbar for page headers with common actions.
    
    This toolbar includes common page actions like back button,
    title display, and primary CTAs.
    """
    
    def __init__(self, title: str = "", show_back_button: bool = True, parent=None):
        super().__init__(title, show_separator=True, parent=parent)
        self.setObjectName("PageToolbar")
        
        if show_back_button:
            # Add back button (placeholder - would need actual button)
            pass


class SectionToolbar(Toolbar):
    """
    A specialized toolbar for section headers.
    
    This toolbar is designed for section-level actions and is
    typically less prominent than page toolbars.
    """
    
    def __init__(self, title: str = "", parent=None):
        super().__init__(title, show_separator=False, parent=parent)
        self.setObjectName("SectionToolbar")
