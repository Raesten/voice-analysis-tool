"""
FormGroup Component

A reusable form group component that uses QFormLayout for consistent
form layouts with right-aligned labels and expanding fields.
"""

from PyQt5.QtWidgets import (QWidget, QFormLayout, QLabel, QVBoxLayout, 
                             QHBoxLayout, QGroupBox, QSpacerItem, QSizePolicy)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from typing import List, Tuple, Union, Optional

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from newui.theme_tokens import get_theme_tokens


class FormGroup(QWidget):
    """
    A form group component with consistent layout and styling.
    
    Features:
    - Right-aligned labels using QFormLayout
    - Expanding fields that take available space
    - Consistent spacing using design tokens
    - Optional group box styling
    - Support for different field types
    - Proper accessibility with labels
    
    Args:
        title (str, optional): Optional group title
        rows (List[Tuple[str, QWidget]]): List of (label, widget) tuples
        show_group_box (bool): Whether to show as a group box
        parent (QWidget, optional): Parent widget
    """
    
    # Signals
    field_changed = pyqtSignal(str, object)  # field_name, widget
    form_submitted = pyqtSignal()  # Emitted when form is submitted
    
    def __init__(self, title: str = "", rows: List[Tuple[str, QWidget]] = None,
                 show_group_box: bool = False, parent=None):
        super().__init__(parent)
        
        # Store properties
        self._title = title
        self._rows = rows or []
        self._show_group_box = show_group_box
        self._field_widgets = {}  # Store field widgets by label
        
        # Get design tokens
        self.tokens = get_theme_tokens()
        
        # Initialize UI
        self.init_ui()
        
        # Set object name for styling
        self.setObjectName("FormGroup")
    
    def init_ui(self):
        """Initialize the form group UI."""
        if self._show_group_box:
            # Create main layout
            main_layout = QVBoxLayout(self)
            main_layout.setContentsMargins(0, 0, 0, 0)
            main_layout.setSpacing(0)
            
            # Create group box
            self.group_box = QGroupBox(self._title)
            self.group_box.setObjectName("FormGroupBox")
            main_layout.addWidget(self.group_box)
            
            # Create form layout inside group box
            self.form_layout = QFormLayout(self.group_box)
            self.form_layout.setObjectName("FormGroupLayout")
        else:
            # For SimpleFormGroup, create form layout directly on self
            self.form_layout = QFormLayout(self)
            self.form_layout.setObjectName("FormGroupLayout")
        
        # Configure form layout
        self.form_layout.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.form_layout.setFormAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.form_layout.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow)
        self.form_layout.setVerticalSpacing(self.tokens.spacing.space_6)  # Increased from space_4 to space_6
        self.form_layout.setHorizontalSpacing(self.tokens.spacing.space_8)  # Increased from space_6 to space_8
        
        # Add rows if provided
        for label, widget in self._rows:
            self.add_row(label, widget)
        
        # Apply styling
        self.apply_styling()
    
    def apply_styling(self):
        """Apply styling to the form group."""
        # Form layout styling is handled by the parent widget
        # No need to set stylesheet on QFormLayout directly
        
        if self._show_group_box:
            # Style the group box
            group_style = f"""
                QGroupBox#FormGroupBox {{
                    font-size: {self.tokens.typography.font_size_lg}px;
                    font-weight: {self.tokens.typography.font_weight_semibold};
                    color: {self.tokens.colors.text_primary};
                    border: 1px solid {self.tokens.colors.border};
                    border-radius: {self.tokens.border_radius.radius_base}px;
                    margin-top: {self.tokens.spacing.space_2}px;
                    padding-top: {self.tokens.spacing.space_6}px;
                }}
                
                QGroupBox#FormGroupBox::title {{
                    subcontrol-origin: margin;
                    left: {self.tokens.spacing.space_4}px;
                    padding: 0 {self.tokens.spacing.space_2}px;
                    background-color: {self.tokens.colors.background};
                }}
            """
            self.group_box.setStyleSheet(group_style)
    
    def add_row(self, label: str, widget: QWidget) -> int:
        """
        Add a new row to the form.
        
        Args:
            label (str): Label text for the field
            widget (QWidget): Widget for the field
            
        Returns:
            int: Row index
        """
        # Create label widget
        label_widget = QLabel(label)
        label_widget.setObjectName("FormLabel")
        label_widget.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        
        # Style the label
        label_style = f"""
            QLabel#FormLabel {{
                color: {self.tokens.colors.text_primary};
                font-size: {self.tokens.typography.font_size_lg}px;
                font-weight: {self.tokens.typography.font_weight_semibold};
                min-width: 140px;  /* Increased from 120px */
                max-width: 220px;  /* Increased from 200px */
                padding: {self.tokens.spacing.space_2}px {self.tokens.spacing.space_3}px;
            }}
        """
        label_widget.setStyleSheet(label_style)
        
        # Add to form layout
        row_index = self.form_layout.rowCount()
        self.form_layout.addRow(label_widget, widget)
        
        # Store widget reference
        self._field_widgets[label] = widget
        
        # Set up accessibility
        widget.setAccessibleName(label)
        if hasattr(widget, 'setAccessibleDescription'):
            widget.setAccessibleDescription(f"Form field: {label}")
        
        # Set up label-widget relationship for screen readers
        label_widget.setBuddy(widget)
        
        # Set focus policy for keyboard navigation
        widget.setFocusPolicy(Qt.TabFocus)
        
        # Apply common field styling
        self.apply_field_styling(widget)
        
        # Connect field changes if widget supports it
        self.connect_field_signals(widget, label)
        
        return row_index
    
    def apply_field_styling(self, widget: QWidget):
        """Apply common styling to form fields."""
        from PyQt5.QtWidgets import QLineEdit, QTextEdit, QComboBox, QSpinBox, QDateEdit
        
        # Common field styling
        field_style = f"""
            QLineEdit, QTextEdit, QComboBox, QSpinBox, QDateEdit {{
                padding: {self.tokens.spacing.space_3}px {self.tokens.spacing.space_4}px;
                border: 2px solid {self.tokens.colors.border};
                border-radius: {self.tokens.border_radius.radius_base}px;
                background-color: {self.tokens.colors.surface};
                color: {self.tokens.colors.text_primary};
                font-size: {self.tokens.typography.font_size_base}px;
                min-height: 20px;
            }}
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus, QDateEdit:focus {{
                border-color: {self.tokens.colors.primary};
                outline: none;
            }}
            QLineEdit:hover, QTextEdit:hover, QComboBox:hover, QSpinBox:hover, QDateEdit:hover {{
                border-color: {self.tokens.colors.primary_hover};
            }}
        """
        
        # Apply styling based on widget type
        if isinstance(widget, (QLineEdit, QTextEdit, QComboBox, QSpinBox, QDateEdit)):
            widget.setStyleSheet(field_style)
    
    def connect_field_signals(self, widget: QWidget, label: str):
        """Connect field signals for change detection."""
        # Connect common signals based on widget type
        widget_type = type(widget).__name__
        
        if widget_type in ['QLineEdit', 'QTextEdit', 'QPlainTextEdit']:
            if hasattr(widget, 'textChanged'):
                widget.textChanged.connect(lambda: self.field_changed.emit(label, widget))
        elif widget_type in ['QComboBox']:
            if hasattr(widget, 'currentTextChanged'):
                widget.currentTextChanged.connect(lambda: self.field_changed.emit(label, widget))
        elif widget_type in ['QCheckBox', 'QRadioButton']:
            if hasattr(widget, 'toggled'):
                widget.toggled.connect(lambda: self.field_changed.emit(label, widget))
        elif widget_type in ['QSlider', 'QSpinBox', 'QDoubleSpinBox']:
            if hasattr(widget, 'valueChanged'):
                widget.valueChanged.connect(lambda: self.field_changed.emit(label, widget))
    
    def remove_row(self, row_index: int):
        """
        Remove a row from the form.
        
        Args:
            row_index (int): Index of the row to remove
        """
        if 0 <= row_index < self.form_layout.rowCount():
            # Remove the row
            self.form_layout.removeRow(row_index)
    
    def clear(self):
        """Clear all rows from the form."""
        while self.form_layout.rowCount() > 0:
            self.form_layout.removeRow(0)
        self._field_widgets.clear()
    
    def get_field(self, label: str) -> Optional[QWidget]:
        """
        Get a field widget by its label.
        
        Args:
            label (str): Label of the field
            
        Returns:
            QWidget or None: The field widget if found
        """
        return self._field_widgets.get(label)
    
    def get_field_value(self, label: str) -> Union[str, int, float, bool, None]:
        """
        Get the value of a field by its label.
        
        Args:
            label (str): Label of the field
            
        Returns:
            Union[str, int, float, bool, None]: The field value
        """
        widget = self.get_field(label)
        if widget is None:
            return None
        
        # Get value based on widget type
        widget_type = type(widget).__name__
        
        if widget_type in ['QLineEdit', 'QTextEdit', 'QPlainTextEdit']:
            return widget.text()
        elif widget_type == 'QComboBox':
            return widget.currentText()
        elif widget_type in ['QCheckBox', 'QRadioButton']:
            return widget.isChecked()
        elif widget_type in ['QSlider', 'QSpinBox', 'QDoubleSpinBox']:
            return widget.value()
        
        return None
    
    def set_field_value(self, label: str, value: Union[str, int, float, bool]):
        """
        Set the value of a field by its label.
        
        Args:
            label (str): Label of the field
            value (Union[str, int, float, bool]): Value to set
        """
        widget = self.get_field(label)
        if widget is None:
            return
        
        # Set value based on widget type
        widget_type = type(widget).__name__
        
        if widget_type in ['QLineEdit', 'QTextEdit', 'QPlainTextEdit']:
            widget.setText(str(value))
        elif widget_type == 'QComboBox':
            widget.setCurrentText(str(value))
        elif widget_type in ['QCheckBox', 'QRadioButton']:
            widget.setChecked(bool(value))
        elif widget_type in ['QSlider', 'QSpinBox', 'QDoubleSpinBox']:
            widget.setValue(float(value))
    
    def get_all_values(self) -> dict:
        """
        Get all field values as a dictionary.
        
        Returns:
            dict: Dictionary mapping labels to values
        """
        values = {}
        for label in self._field_widgets:
            values[label] = self.get_field_value(label)
        return values
    
    def set_all_values(self, values: dict):
        """
        Set all field values from a dictionary.
        
        Args:
            values (dict): Dictionary mapping labels to values
        """
        for label, value in values.items():
            self.set_field_value(label, value)
    
    def validate_required_fields(self, required_fields: List[str]) -> List[str]:
        """
        Validate that required fields have values.
        
        Args:
            required_fields (List[str]): List of required field labels
            
        Returns:
            List[str]: List of empty required field labels
        """
        empty_fields = []
        for field in required_fields:
            value = self.get_field_value(field)
            if not value or (isinstance(value, str) and not value.strip()):
                empty_fields.append(field)
        return empty_fields
    
    @property
    def title(self) -> str:
        """Get the current title."""
        return self._title
    
    @title.setter
    def title(self, value: str):
        """Set the title and update the group box if shown."""
        if self._title != value:
            self._title = value
            if self._show_group_box and hasattr(self, 'group_box'):
                self.group_box.setTitle(value)
    
    @property
    def row_count(self) -> int:
        """Get the number of rows in the form."""
        return self.form_layout.rowCount()
    
    def set_field_spacing(self, vertical: int = None, horizontal: int = None):
        """
        Set the spacing between form fields.
        
        Args:
            vertical (int, optional): Vertical spacing in pixels
            horizontal (int, optional): Horizontal spacing in pixels
        """
        if vertical is not None:
            self.form_layout.setVerticalSpacing(vertical)
        if horizontal is not None:
            self.form_layout.setHorizontalSpacing(horizontal)
    
    def set_label_width(self, width: int):
        """
        Set the width of all labels.
        
        Args:
            width (int): Label width in pixels
        """
        for i in range(self.form_layout.rowCount()):
            label_item = self.form_layout.itemAt(i, QFormLayout.LabelRole)
            if label_item and label_item.widget():
                label_item.widget().setMinimumWidth(width)


class SimpleFormGroup(FormGroup):
    """
    A simplified form group without group box styling.
    
    This is a convenience class for basic forms that don't need
    the visual grouping of a group box.
    """
    
    def __init__(self, rows: List[Tuple[str, QWidget]] = None, parent=None):
        super().__init__(title="", rows=rows, show_group_box=False, parent=parent)
        self.setObjectName("SimpleFormGroup")


class GroupedFormGroup(FormGroup):
    """
    A form group with group box styling.
    
    This is a convenience class for forms that need visual grouping
    with a title and border.
    """
    
    def __init__(self, title: str = "", rows: List[Tuple[str, QWidget]] = None, parent=None):
        super().__init__(title=title, rows=rows, show_group_box=True, parent=parent)
        self.setObjectName("GroupedFormGroup")
