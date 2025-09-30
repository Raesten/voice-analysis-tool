"""
Patient Information Page - Final Clean Implementation

A standalone QWidget for collecting patient and session information.
Uses QGridLayout and QFormLayout for a responsive, compact layout.

Features:
- Responsive two-column/single-column layout
- Validation with visual feedback
- Dark-mode safe QSS styling
- Qt Wizard semantics integration
- Comprehensive testing support
"""

import sys
import os
from typing import Dict, Any, Optional
from datetime import datetime
from dataclasses import dataclass

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QFormLayout, QLabel, QLineEdit, QComboBox, QSpinBox,
                             QDateEdit, QPlainTextEdit, QSizePolicy, QScrollArea,
                             QDialog, QPushButton, QDialogButtonBox)
from PyQt5.QtCore import Qt, QDate, pyqtSignal, QEvent
from PyQt5.QtGui import QFont

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from newui.theme_tokens import get_theme_tokens


# Layout constants
OUTER_MARGIN = 24
SECTION_MARGIN = 16
ROW_V = 10
ROW_H = 16
LABEL_MIN = 140


@dataclass
class PatientInfoData:
    """Data structure for patient information form."""
    patient_name: str
    patient_id: str
    session_date: str  # ISO format
    session_type: str
    notes: str
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PatientInfoData':
        """Create from dictionary data."""
        patient_demo = data.get('patient_demographics', {})
        session_info = data.get('session_info', {})
        assessment_notes = data.get('assessment_notes', {})
        
        return cls(
            patient_name=patient_demo.get('name', ''),
            patient_id=patient_demo.get('patient_id', ''),
            session_date=session_info.get('date', ''),
            session_type=session_info.get('type', ''),
            notes=assessment_notes.get('notes', '')
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary format."""
        return {
            'patient_demographics': {
                'name': self.patient_name,
                'patient_id': self.patient_id,
            },
            'session_info': {
                'date': self.session_date,
                'type': self.session_type,
            },
            'assessment_notes': {
                'notes': self.notes,
            }
        }


class PatientInfoPage(QWidget):
    """
    Patient Information Page using QGridLayout + QFormLayout only.
    
    Layout:
    - Outer margins: 24px, spacing: 16px
    - Section 'Patient Information' (title + subtitle) at top
    - Two-column area: left column = QFormLayout for Patient Name, Patient ID
    - Right column = QFormLayout for Session Date (QDateEdit), Session Type (QComboBox)
    - Full-width Notes (QPlainTextEdit, 4 rows) below both columns
    - Labels right-aligned, fields expand
    - Minimum label width consistent across both forms
    """
    
    # Signals
    data_changed = pyqtSignal(dict)
    validation_changed = pyqtSignal(bool)  # Emitted when validation state changes
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Get design tokens
        self.tokens = get_theme_tokens()
        
        # Responsive layout state
        self.is_two_column = True
        self.breakpoint_width = 760
        
        # Validation state
        self.validation_errors = {}  # field_name -> error_message
        self.is_valid = False

        # Load QSS theme
        self.load_theme()

        # Initialize UI
        self.init_ui()
        self.setup_connections()
    
    def load_theme(self):
        """Load QSS theme for the patient info page."""
        try:
            # Get the directory of this file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            qss_path = os.path.join(current_dir, 'theme_patient_info.qss')
            
            if os.path.exists(qss_path):
                with open(qss_path, 'r', encoding='utf-8') as f:
                    qss_content = f.read()
                self.setStyleSheet(qss_content)
            else:
                print(f"Warning: QSS theme file not found at {qss_path}")
        except Exception as e:
            print(f"Warning: Could not load QSS theme: {e}")
    
    def init_ui(self):
        """Initialize the user interface using QGridLayout + QFormLayout."""
        # Create scroll area for small screens
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.NoFrame)  # Flat frame
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        # Create content widget with margins
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(OUTER_MARGIN, OUTER_MARGIN, OUTER_MARGIN, OUTER_MARGIN)
        content_layout.setSpacing(SECTION_MARGIN)
        
        # Section header
        self.create_section_header(content_layout)
        
        # Responsive container for two-column area
        self.create_responsive_container(content_layout)
        
        # Full-width notes section
        self.create_notes_section(content_layout)
        
        # Add stretch to push content to top
        content_layout.addStretch()
        
        # Set content widget in scroll area
        scroll_area.setWidget(content_widget)
        
        # Main layout for the page (just contains the scroll area)
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll_area)
    
    def create_section_header(self, parent_layout):
        """Create the section title and subtitle."""
        # Title
        title_label = QLabel("Patient Information")
        title_label.setProperty("class", "section-title")
        parent_layout.addWidget(title_label)
        
        # Subtitle
        subtitle_label = QLabel("Enter patient demographics and session details")
        subtitle_label.setProperty("class", "section-subtitle")
        parent_layout.addWidget(subtitle_label)
    
    def create_responsive_container(self, parent_layout):
        """Create the responsive container that switches between two-column and single-column layouts."""
        # Container widget for responsive layout
        self.responsive_container = QWidget()
        self.responsive_layout = QVBoxLayout(self.responsive_container)
        self.responsive_layout.setContentsMargins(0, 0, 0, 0)
        self.responsive_layout.setSpacing(SECTION_MARGIN)
        
        # Create form widgets (will be added to layouts dynamically)
        self.patient_form_widget = self.create_patient_form_widget()
        self.session_form_widget = self.create_session_form_widget()
        
        # Initially set up two-column layout
        self.applyResponsiveLayout(self.width())
        
        # Add to parent
        parent_layout.addWidget(self.responsive_container)
    
    def create_patient_form_widget(self):
        """Create the patient form widget."""
        # Patient form container
        patient_widget = QWidget()
        patient_layout = QFormLayout(patient_widget)
        patient_layout.setContentsMargins(0, 0, 0, 0)
        patient_layout.setHorizontalSpacing(ROW_H)
        patient_layout.setVerticalSpacing(ROW_V)
        
        # Configure form layout
        patient_layout.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
        patient_layout.setFormAlignment(Qt.AlignLeft | Qt.AlignTop)
        patient_layout.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow)
        
        # Patient Name
        self.patient_name_input = QLineEdit()
        self.patient_name_input.setPlaceholderText("Enter patient's full name")
        self.patient_name_input.setObjectName("nameInput")
        patient_name_label = self.create_standardized_label("Patient Name:")
        patient_layout.addRow(patient_name_label, self.patient_name_input)
        
        # Patient Name error label
        self.patient_name_error = self.create_error_label("")
        self.patient_name_error.setObjectName("errorPatientName")
        patient_layout.addRow("", self.patient_name_error)
        
        # Patient ID
        self.patient_id_input = QLineEdit()
        self.patient_id_input.setPlaceholderText("Enter patient ID or medical record number")
        self.patient_id_input.setObjectName("idInput")
        patient_id_label = self.create_standardized_label("Patient ID:")
        patient_layout.addRow(patient_id_label, self.patient_id_input)
        
        # Patient ID helper text
        patient_id_help = self.create_helper_text("Medical record number or internal ID")
        patient_id_help.setObjectName("helpPatientId")
        patient_layout.addRow("", patient_id_help)  # Empty label for alignment
        
        return patient_widget
    
    def create_session_form_widget(self):
        """Create the session form widget."""
        # Session form container
        session_widget = QWidget()
        session_layout = QFormLayout(session_widget)
        session_layout.setContentsMargins(0, 0, 0, 0)
        session_layout.setHorizontalSpacing(ROW_H)
        session_layout.setVerticalSpacing(ROW_V)
        
        # Configure form layout
        session_layout.setLabelAlignment(Qt.AlignRight | Qt.AlignVCenter)
        session_layout.setFormAlignment(Qt.AlignLeft | Qt.AlignTop)
        session_layout.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow)
        
        # Session Date
        self.session_date_input = QDateEdit()
        self.session_date_input.setDate(QDate.currentDate())
        self.session_date_input.setCalendarPopup(True)
        self.session_date_input.setObjectName("dateInput")
        session_date_label = self.create_standardized_label("Session Date:")
        session_layout.addRow(session_date_label, self.session_date_input)
        
        # Session Type
        self.session_type_combo = QComboBox()
        self.session_type_combo.addItems([
            "Select session type",
            "Initial Assessment",
            "Follow-up Session",
            "Progress Evaluation",
            "Discharge Assessment",
            "Research Session"
        ])
        self.session_type_combo.setObjectName("typeInput")
        session_type_label = self.create_standardized_label("Session Type:")
        session_layout.addRow(session_type_label, self.session_type_combo)
        
        # Session Type helper text
        session_type_help = self.create_helper_text("Screening, Baseline, Follow-up, Discharge")
        session_type_help.setObjectName("helpSessionType")
        session_layout.addRow("", session_type_help)  # Empty label for alignment
        
        # Session Type error label
        self.session_type_error = self.create_error_label("")
        self.session_type_error.setObjectName("errorSessionType")
        session_layout.addRow("", self.session_type_error)
        
        return session_widget
    
    def create_standardized_label(self, text: str) -> QLabel:
        """Create a standardized label with consistent width and alignment."""
        label = QLabel(text)
        label.setMinimumWidth(LABEL_MIN)
        label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        return label
    
    def create_helper_text(self, text: str) -> QLabel:
        """Create subtle helper text with muted styling."""
        helper_label = QLabel(text)
        helper_label.setProperty("class", "help")  # Apply CSS class
        helper_label.setWordWrap(True)
        return helper_label
    
    def create_error_label(self, text: str) -> QLabel:
        """Create error text with red styling."""
        error_label = QLabel(text)
        error_label.setProperty("class", "error")  # Apply CSS class
        error_label.setWordWrap(True)
        error_label.hide()  # Initially hidden
        return error_label
    
    def applyResponsiveLayout(self, width: int):
        """Apply responsive layout based on width."""
        # Determine if we should use two-column or single-column layout
        should_be_two_column = width >= self.breakpoint_width
        
        # Only change layout if state actually changes
        if should_be_two_column != self.is_two_column:
            self.is_two_column = should_be_two_column
            
            # Clear existing layout
            self.clear_responsive_layout()
            
            if self.is_two_column:
                self.create_two_column_layout()
            else:
                self.create_single_column_layout()
    
    def clear_responsive_layout(self):
        """Clear the responsive layout container."""
        # Remove all widgets from the layout
        while self.responsive_layout.count():
            child = self.responsive_layout.takeAt(0)
            if child.widget():
                child.widget().setParent(None)
    
    def create_two_column_layout(self):
        """Create two-column layout (side by side)."""
        # Container for two columns
        columns_widget = QWidget()
        columns_layout = QHBoxLayout(columns_widget)
        columns_layout.setContentsMargins(0, 0, 0, 0)
        columns_layout.setSpacing(SECTION_MARGIN)  # Space between columns
        
        # Add form widgets (check if widgets still exist)
        if self.patient_form_widget and not self.patient_form_widget.isHidden():
            columns_layout.addWidget(self.patient_form_widget)
        if self.session_form_widget and not self.session_form_widget.isHidden():
            columns_layout.addWidget(self.session_form_widget)
        
        # Add to responsive layout
        self.responsive_layout.addWidget(columns_widget)
    
    def create_single_column_layout(self):
        """Create single-column layout (stacked)."""
        # Add form widgets stacked vertically (check if widgets still exist)
        if self.patient_form_widget and not self.patient_form_widget.isHidden():
            self.responsive_layout.addWidget(self.patient_form_widget)
        if self.session_form_widget and not self.session_form_widget.isHidden():
            self.responsive_layout.addWidget(self.session_form_widget)
    
    def resizeEvent(self, event):
        """Handle resize events to apply responsive layout."""
        super().resizeEvent(event)
        self.applyResponsiveLayout(event.size().width())
    
    def create_notes_section(self, parent_layout):
        """Create the full-width notes section."""
        # Notes container
        notes_widget = QWidget()
        notes_layout = QVBoxLayout(notes_widget)
        notes_layout.setContentsMargins(0, 0, 0, 0)
        notes_layout.setSpacing(ROW_V)
        
        # Notes label
        notes_label = QLabel("Assessment Notes:")
        notes_label.setObjectName("NotesLabel")
        notes_font = QFont()
        notes_font.setPointSize(12)
        notes_font.setWeight(QFont.Medium)
        notes_label.setFont(notes_font)
        notes_label.setStyleSheet(f"color: {self.tokens.colors.text_primary};")
        notes_layout.addWidget(notes_label)
        
        # Notes text area
        self.notes_text = QPlainTextEdit()
        self.notes_text.setPlaceholderText("Enter patient assessment notes, chief complaint, relevant history, session goals, and any additional observations...")
        self.notes_text.setObjectName("notesInput")
        self.notes_text.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        notes_layout.addWidget(self.notes_text)
        
        # Notes helper text
        notes_help = self.create_helper_text("Optional – visible in exported report")
        notes_help.setObjectName("helpNotes")
        notes_layout.addWidget(notes_help)
        
        # Add to parent
        parent_layout.addWidget(notes_widget)
    
    def setup_connections(self):
        """Setup signal connections for data changes and validation."""
        # Connect all input changes to validation and data update
        self.patient_name_input.textChanged.connect(self.validate_and_emit)
        self.patient_id_input.textChanged.connect(self.validate_and_emit)
        self.session_date_input.dateChanged.connect(self.validate_and_emit)
        self.session_type_combo.currentTextChanged.connect(self.validate_and_emit)
        self.notes_text.textChanged.connect(self.validate_and_emit)
    
    def validate_and_emit(self):
        """Validate form and emit appropriate signals."""
        self.validate_form()
        self.emit_data_changed()
    
    def emit_data_changed(self):
        """Emit data changed signal with current form data."""
        data = self.get_form_data()
        self.data_changed.emit(data)
    
    def get_form_data(self) -> Dict[str, Any]:
        """Get current form data in the expected format."""
        return {
            'patient_demographics': {
                'name': self.patient_name_input.text().strip(),
                'patient_id': self.patient_id_input.text().strip(),
            },
            'session_info': {
                'date': self.session_date_input.date().toString(Qt.ISODate),
                'type': self.session_type_combo.currentText(),
            },
            'assessment_notes': {
                'notes': self.notes_text.toPlainText().strip(),
            }
        }
    
    def getData(self) -> PatientInfoData:
        """Get data as PatientInfoData dataclass."""
        form_data = self.get_form_data()
        return PatientInfoData.from_dict(form_data)
    
    def validate_form(self) -> bool:
        """Validate the form and update error states."""
        old_errors = self.validation_errors.copy()
        self.validation_errors.clear()
        
        # Validate Patient Name (required)
        patient_name = self.patient_name_input.text().strip()
        if not patient_name:
            self.validation_errors['patient_name'] = "Patient name is required"
        
        # Validate Session Type (required)
        session_type = self.session_type_combo.currentText()
        if session_type == "Select session type" or not session_type:
            self.validation_errors['session_type'] = "Please select a session type"
        
        # Patient ID is optional, no validation needed
        # Session Date defaults to today, no validation needed
        # Notes are optional, no validation needed
        
        # Update visual error states
        self.update_error_display()
        
        # Check if validation state changed
        self.is_valid = len(self.validation_errors) == 0
        if old_errors != self.validation_errors:
            self.validation_changed.emit(self.is_valid)
        
        return self.is_valid
    
    def update_error_display(self):
        """Update the visual display of validation errors."""
        # Update Patient Name error
        if 'patient_name' in self.validation_errors:
            self.patient_name_error.setText(self.validation_errors['patient_name'])
            self.patient_name_error.show()
            self.set_field_error_style(self.patient_name_input, True)
        else:
            self.patient_name_error.hide()
            self.set_field_error_style(self.patient_name_input, False)
        
        # Update Session Type error
        if 'session_type' in self.validation_errors:
            self.session_type_error.setText(self.validation_errors['session_type'])
            self.session_type_error.show()
            self.set_field_error_style(self.session_type_combo, True)
        else:
            self.session_type_error.hide()
            self.set_field_error_style(self.session_type_combo, False)
    
    def set_field_error_style(self, field, has_error: bool):
        """Set error styling on a field."""
        if has_error:
            field.setProperty("class", "error")
        else:
            field.setProperty("class", "")
        # Force style refresh
        field.style().unpolish(field)
        field.style().polish(field)
    
    def isComplete(self) -> bool:
        """Qt Wizard semantics - check if page is complete."""
        return self.is_valid
    
    def validatePage(self) -> bool:
        """Qt Wizard semantics - validate page before proceeding."""
        return self.validate_form()
    
    def set_form_data(self, data: Dict[str, Any]):
        """Set form data from dictionary."""
        # Handle both old and new data formats
        if 'patient_demographics' in data:
            # New format
            patient_demo = data.get('patient_demographics', {})
            session_info = data.get('session_info', {})
            assessment_notes = data.get('assessment_notes', {})
            
            self.patient_name_input.setText(patient_demo.get('name', ''))
            self.patient_id_input.setText(patient_demo.get('patient_id', ''))
            
            session_date_str = session_info.get('date', '')
            if session_date_str:
                session_date = QDate.fromString(session_date_str, Qt.ISODate)
                if session_date.isValid():
                    self.session_date_input.setDate(session_date)
            
            session_type = session_info.get('type', '')
            if session_type:
                index = self.session_type_combo.findText(session_type)
                if index >= 0:
                    self.session_type_combo.setCurrentIndex(index)
            
            self.notes_text.setPlainText(assessment_notes.get('notes', ''))
        else:
            # Old format (backward compatibility)
            self.patient_name_input.setText(data.get('patient_name', ''))
            self.patient_id_input.setText(data.get('patient_id', ''))
            
            session_date_str = data.get('session_date', '')
            if session_date_str:
                session_date = QDate.fromString(session_date_str, Qt.ISODate)
                if session_date.isValid():
                    self.session_date_input.setDate(session_date)
            
            session_type = data.get('session_type', '')
            if session_type:
                index = self.session_type_combo.findText(session_type)
                if index >= 0:
                    self.session_type_combo.setCurrentIndex(index)
            
            self.notes_text.setPlainText(data.get('notes', ''))
        
        # Validate after setting data
        self.validate_form()
    
    def clear_form(self):
        """Clear all form fields."""
        self.patient_name_input.clear()
        self.patient_id_input.clear()
        self.session_date_input.setDate(QDate.currentDate())
        self.session_type_combo.setCurrentIndex(0)
        self.notes_text.clear()
        self.validate_form()


if __name__ == "__main__":
    """Standalone test of the PatientInfoPage in a QDialog."""
    from PyQt5.QtWidgets import QApplication, QDialog, QVBoxLayout, QPushButton, QDialogButtonBox
    
    app = QApplication(sys.argv)
    
    # Create dialog
    dialog = QDialog()
    dialog.setWindowTitle("Patient Information - Test")
    dialog.setMinimumSize(600, 500)
    
    # Create layout
    layout = QVBoxLayout(dialog)
    
    # Add the patient info page
    patient_page = PatientInfoPage()
    layout.addWidget(patient_page)
    
    # Add buttons
    button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
    button_box.accepted.connect(dialog.accept)
    button_box.rejected.connect(dialog.reject)
    layout.addWidget(button_box)
    
    # Connect validation to button state
    def update_buttons():
        ok_button = button_box.button(QDialogButtonBox.Ok)
        ok_button.setEnabled(patient_page.isComplete())
    
    patient_page.validation_changed.connect(update_buttons)
    update_buttons()  # Initial state
    
    # Show dialog
    dialog.show()
    
    # Print data when OK is clicked
    def on_accepted():
        data = patient_page.getData()
        print("Patient Data:")
        print(f"  Name: {data.patient_name}")
        print(f"  ID: {data.patient_id}")
        print(f"  Date: {data.session_date}")
        print(f"  Type: {data.session_type}")
        print(f"  Notes: {data.notes}")
    
    button_box.accepted.connect(on_accepted)
    
    sys.exit(app.exec_())
