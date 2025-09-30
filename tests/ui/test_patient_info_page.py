"""
Test suite for Patient Information Page UI components.

This module tests the PatientInfoPage widget using pytest-qt for UI testing.
"""

import pytest
import sys
import os
from datetime import datetime, date
from PyQt5.QtWidgets import QApplication, QWidget, QLineEdit, QComboBox, QDateEdit, QPlainTextEdit
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtTest import QTest

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from newui.session_wizard.patient_info_page import PatientInfoPage, PatientInfoData


class TestPatientInfoPage:
    """Test cases for PatientInfoPage widget."""
    
    @pytest.fixture
    def app(self):
        """Create QApplication instance for testing."""
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        return app
    
    @pytest.fixture
    def patient_info_page(self, app):
        """Create PatientInfoPage instance for testing."""
        page = PatientInfoPage()
        page.show()
        QTest.qWaitForWindowExposed(page)
        return page
    
    def test_widget_creation(self, patient_info_page):
        """Test that the widget is created successfully."""
        assert patient_info_page is not None
        assert patient_info_page.isVisible()
    
    def test_object_names_set(self, patient_info_page):
        """Test that all required object names are set."""
        # Find widgets by object name and type
        name_input = patient_info_page.findChild(QLineEdit, "nameInput")
        id_input = patient_info_page.findChild(QLineEdit, "idInput")
        date_input = patient_info_page.findChild(QDateEdit, "dateInput")
        type_input = patient_info_page.findChild(QComboBox, "typeInput")
        notes_input = patient_info_page.findChild(QPlainTextEdit, "notesInput")
        
        assert name_input is not None
        assert id_input is not None
        assert date_input is not None
        assert type_input is not None
        assert notes_input is not None
    
    def test_initial_validation_state(self, patient_info_page):
        """Test that the page starts in invalid state."""
        assert not patient_info_page.isComplete()
        assert not patient_info_page.validatePage()
        assert not patient_info_page.is_valid
    
    def test_fill_required_fields(self, patient_info_page):
        """Test filling required fields enables validation."""
        # Fill patient name (required)
        name_input = patient_info_page.findChild(QLineEdit, "nameInput")
        QTest.keyClicks(name_input, "John Doe")
        
        # Fill session type (required)
        type_input = patient_info_page.findChild(QComboBox, "typeInput")
        type_input.setCurrentIndex(1)  # Select "Initial Assessment"
        
        # Wait for validation to complete
        QTest.qWait(100)
        
        # Check validation state
        assert patient_info_page.isComplete()
        assert patient_info_page.validatePage()
        assert patient_info_page.is_valid
    
    def test_validation_with_missing_name(self, patient_info_page):
        """Test validation fails when patient name is missing."""
        # Fill only session type
        type_input = patient_info_page.findChild(QComboBox, "typeInput")
        type_input.setCurrentIndex(1)  # Select "Initial Assessment"
        
        QTest.qWait(100)
        
        # Should still be invalid
        assert not patient_info_page.isComplete()
        assert not patient_info_page.validatePage()
        assert not patient_info_page.is_valid
    
    def test_validation_with_missing_session_type(self, patient_info_page):
        """Test validation fails when session type is missing."""
        # Fill only patient name
        name_input = patient_info_page.findChild(QLineEdit, "nameInput")
        QTest.keyClicks(name_input, "John Doe")
        
        QTest.qWait(100)
        
        # Should still be invalid
        assert not patient_info_page.isComplete()
        assert not patient_info_page.validatePage()
        assert not patient_info_page.is_valid
    
    def test_get_data_returns_expected_values(self, patient_info_page):
        """Test that getData() returns expected PatientInfoData structure."""
        # Fill all fields
        name_input = patient_info_page.findChild(QLineEdit, "nameInput")
        id_input = patient_info_page.findChild(QLineEdit, "idInput")
        type_input = patient_info_page.findChild(QComboBox, "typeInput")
        notes_input = patient_info_page.findChild(QPlainTextEdit, "notesInput")
        
        QTest.keyClicks(name_input, "Jane Smith")
        QTest.keyClicks(id_input, "MRN123456")
        type_input.setCurrentIndex(1)  # Select "Initial Assessment"
        QTest.keyClicks(notes_input, "Initial assessment notes")
        
        QTest.qWait(100)
        
        # Get data
        data = patient_info_page.get_data()
        
        # Verify data structure
        assert isinstance(data, PatientInfoData)
        assert data.patient_name == "Jane Smith"
        assert data.patient_id == "MRN123456"
        assert data.session_type == "Initial Assessment"
        assert data.notes == "Initial assessment notes"
        assert data.session_date == QDate.currentDate().toString(Qt.ISODate)
    
    def test_get_form_data_returns_dict(self, patient_info_page):
        """Test that get_form_data() returns expected dictionary structure."""
        # Fill required fields
        name_input = patient_info_page.findChild(QLineEdit, "nameInput")
        type_input = patient_info_page.findChild(QComboBox, "typeInput")
        
        QTest.keyClicks(name_input, "Test Patient")
        type_input.setCurrentIndex(1)  # Select "Initial Assessment"
        
        QTest.qWait(100)
        
        # Get form data
        form_data = patient_info_page.get_form_data()
        
        # Verify dictionary structure
        assert isinstance(form_data, dict)
        assert 'patient_demographics' in form_data
        assert 'session_info' in form_data
        assert 'assessment_notes' in form_data
        
        assert form_data['patient_demographics']['name'] == "Test Patient"
        assert form_data['session_info']['type'] == "Initial Assessment"
        assert form_data['session_info']['date'] == QDate.currentDate().toString(Qt.ISODate)
    
    def test_set_form_data_loads_correctly(self, patient_info_page):
        """Test that set_form_data() loads data correctly."""
        # Prepare test data
        test_data = {
            'patient_demographics': {
                'name': 'Loaded Patient',
                'patient_id': 'LOADED123'
            },
            'session_info': {
                'date': '2024-01-15',
                'type': 'Follow-up Session'
            },
            'assessment_notes': {
                'notes': 'Loaded assessment notes'
            }
        }
        
        # Load data
        patient_info_page.set_form_data(test_data)
        
        # Verify data was loaded
        name_input = patient_info_page.findChild(QWidget, "nameInput")
        id_input = patient_info_page.findChild(QWidget, "idInput")
        type_input = patient_info_page.findChild(QWidget, "typeInput")
        notes_input = patient_info_page.findChild(QWidget, "notesInput")
        
        assert name_input.text() == "Loaded Patient"
        assert id_input.text() == "LOADED123"
        assert type_input.currentText() == "Follow-up Session"
        assert notes_input.toPlainText() == "Loaded assessment notes"
    
    def test_validation_signals_emitted(self, patient_info_page):
        """Test that validation signals are emitted correctly."""
        validation_changed_called = False
        
        def on_validation_changed(is_valid):
            nonlocal validation_changed_called
            validation_changed_called = True
        
        patient_info_page.validation_changed.connect(on_validation_changed)
        
        # Fill required fields to trigger validation
        name_input = patient_info_page.findChild(QLineEdit, "nameInput")
        type_input = patient_info_page.findChild(QComboBox, "typeInput")
        
        QTest.keyClicks(name_input, "Test Patient")
        type_input.setCurrentIndex(1)  # Select "Initial Assessment"
        
        QTest.qWait(100)
        
        # Check that signal was emitted
        assert validation_changed_called
    
    def test_error_display_on_invalid_input(self, patient_info_page):
        """Test that error messages are displayed for invalid input."""
        # Try to validate with empty name
        name_input = patient_info_page.findChild(QLineEdit, "nameInput")
        type_input = patient_info_page.findChild(QComboBox, "typeInput")
        
        type_input.setCurrentIndex(1)  # Select "Initial Assessment"
        
        QTest.qWait(100)
        
        # Check that error is displayed
        assert not patient_info_page.is_valid
        assert 'patient_name' in patient_info_page.validation_errors
    
    def test_responsive_layout_breakpoint(self, patient_info_page):
        """Test that responsive layout switches at 760px breakpoint."""
        # Test two-column layout (wide)
        patient_info_page.resize(800, 600)
        QTest.qWait(100)
        assert patient_info_page.is_two_column
        
        # Test single-column layout (narrow)
        patient_info_page.resize(600, 600)
        QTest.qWait(100)
        assert not patient_info_page.is_two_column
    
    def test_optional_fields_work(self, patient_info_page):
        """Test that optional fields (ID, Notes) work correctly."""
        # Fill only required fields
        name_input = patient_info_page.findChild(QLineEdit, "nameInput")
        type_input = patient_info_page.findChild(QComboBox, "typeInput")
        
        QTest.keyClicks(name_input, "Required Only")
        type_input.setCurrentIndex(1)  # Select "Initial Assessment"
        
        QTest.qWait(100)
        
        # Should be valid even without optional fields
        assert patient_info_page.isComplete()
        assert patient_info_page.validatePage()
        
        # Add optional fields
        id_input = patient_info_page.findChild(QLineEdit, "idInput")
        notes_input = patient_info_page.findChild(QPlainTextEdit, "notesInput")
        
        QTest.keyClicks(id_input, "Optional ID")
        QTest.keyClicks(notes_input, "Optional notes")
        
        QTest.qWait(100)
        
        # Should still be valid
        assert patient_info_page.isComplete()
        
        # Check data includes optional fields
        data = patient_info_page.get_data()
        assert data.patient_id == "Optional ID"
        assert data.notes == "Optional notes"


if __name__ == "__main__":
    pytest.main([__file__])
