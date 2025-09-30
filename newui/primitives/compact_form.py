"""
Compact Form Component

A compact form component designed for efficient two-column layouts
with grouped fields and minimal vertical space usage.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QComboBox, QSpinBox, QDateEdit, QTextEdit,
                             QSizePolicy, QSpacerItem)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
from typing import List, Tuple, Union, Optional

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from newui.theme_tokens import get_theme_tokens


class CompactFormGroup(QWidget):
    """
    A compact form group optimized for two-column layouts.
    
    Features:
    - Minimal vertical spacing
    - Grouped related fields
    - Consistent label styling
    - Content-based height sizing
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Get design tokens
        self.tokens = get_theme_tokens()
        
        # Create main layout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(12)  # Compact spacing
        
        # Set size policy
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
    
    def add_row(self, fields: List[Tuple[str, QWidget]], stretch_factors: List[int] = None):
        """
        Add a row of fields with labels.
        
        Args:
            fields: List of (label, widget) tuples
            stretch_factors: Optional list of stretch factors for each field
        """
        if not fields:
            return
            
        row_widget = QWidget()
        row_layout = QHBoxLayout(row_widget)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(16)
        
        # Add fields to row
        for i, (label_text, widget) in enumerate(fields):
            # Create label
            label = self.create_compact_label(label_text)
            row_layout.addWidget(label)
            
            # Add widget
            row_layout.addWidget(widget)
            
            # Apply stretch factor if provided
            if stretch_factors and i < len(stretch_factors):
                row_layout.setStretch(row_layout.count() - 1, stretch_factors[i])
        
        # Add row to main layout
        self.main_layout.addWidget(row_widget)
    
    def add_full_width_field(self, label_text: str, widget: QWidget):
        """Add a full-width field (for text areas, etc.)."""
        field_widget = QWidget()
        field_layout = QVBoxLayout(field_widget)
        field_layout.setContentsMargins(0, 0, 0, 0)
        field_layout.setSpacing(8)
        
        # Create label
        label = self.create_compact_label(label_text)
        field_layout.addWidget(label)
        field_layout.addWidget(widget)
        
        # Add to main layout
        self.main_layout.addWidget(field_widget)
    
    def create_compact_label(self, text: str) -> QLabel:
        """Create a compact, consistently styled label."""
        label = QLabel(text)
        label.setObjectName("CompactFormLabel")
        label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        
        # Apply compact styling
        label_style = f"""
            QLabel#CompactFormLabel {{
                color: {self.tokens.colors.text_primary};
                font-size: {self.tokens.typography.font_size_base}px;
                font-weight: {self.tokens.typography.font_weight_medium};
                min-width: 80px;
                max-width: 120px;
            }}
        """
        label.setStyleSheet(label_style)
        
        return label
    
    def apply_field_styling(self, widget: QWidget):
        """Apply consistent styling to form fields."""
        from PyQt5.QtWidgets import QLineEdit, QTextEdit, QComboBox, QSpinBox, QDateEdit
        
        # Compact field styling
        field_style = f"""
            QLineEdit, QTextEdit, QComboBox, QSpinBox, QDateEdit {{
                padding: {self.tokens.spacing.space_2}px {self.tokens.spacing.space_3}px;
                border: 1px solid {self.tokens.colors.border};
                border-radius: {self.tokens.border_radius.radius_sm}px;
                background-color: {self.tokens.colors.surface};
                color: {self.tokens.colors.text_primary};
                font-size: {self.tokens.typography.font_size_base}px;
                min-height: 16px;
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


class TwoColumnForm(QWidget):
    """
    A two-column form layout for efficient space usage.
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Get design tokens
        self.tokens = get_theme_tokens()
        
        # Create main layout
        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(24)
        
        # Create columns
        self.left_column = CompactFormGroup()
        self.right_column = CompactFormGroup()
        
        # Add columns to layout
        self.main_layout.addWidget(self.left_column)
        self.main_layout.addWidget(self.right_column)
        
        # Set equal stretch
        self.main_layout.setStretchFactor(self.left_column, 1)
        self.main_layout.setStretchFactor(self.right_column, 1)
    
    def add_left_field(self, label: str, widget: QWidget):
        """Add a field to the left column."""
        self.left_column.add_row([(label, widget)])
        self.left_column.apply_field_styling(widget)
    
    def add_right_field(self, label: str, widget: QWidget):
        """Add a field to the right column."""
        self.right_column.add_row([(label, widget)])
        self.right_column.apply_field_styling(widget)
    
    def add_left_row(self, fields: List[Tuple[str, QWidget]], stretch_factors: List[int] = None):
        """Add a row of fields to the left column."""
        for label, widget in fields:
            self.left_column.apply_field_styling(widget)
        self.left_column.add_row(fields, stretch_factors)
    
    def add_right_row(self, fields: List[Tuple[str, QWidget]], stretch_factors: List[int] = None):
        """Add a row of fields to the right column."""
        for label, widget in fields:
            self.right_column.apply_field_styling(widget)
        self.right_column.add_row(fields, stretch_factors)
