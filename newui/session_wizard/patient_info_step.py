"""
Patient Information Step

First step of the session wizard for collecting patient and session information.
Uses the clean PatientInfoPage implementation with QGridLayout + QFormLayout only.
"""

import sys
import os
from typing import Dict, Any, Optional
from datetime import datetime

from PyQt5.QtWidgets import QWidget, QSizePolicy
from PyQt5.QtCore import Qt, QDate

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Import the clean page implementation
from .patient_info_page import PatientInfoPage
from .wizard_step import WizardStep


class PatientInfoStep(WizardStep):
    """
    Patient information collection step using clean PatientInfoPage.
    
    Wraps the PatientInfoPage implementation to work with the wizard system.
    """
    
    def __init__(self, parent=None):
        super().__init__(
            "Patient Information",
            "Enter patient demographics and session details",
            parent
        )
        
        # Set size policy to expand and fill available space
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        
        # Create the clean page implementation
        self.patient_page = PatientInfoPage()
        self.content_layout.addWidget(self.patient_page)
        
        # Connect data changes
        self.patient_page.data_changed.connect(self.on_data_changed)
        self.patient_page.validation_changed.connect(self.on_validation_changed)
    
    def on_data_changed(self, data):
        """Handle data changes from the patient page."""
        # The data is already in the correct format from get_form_data()
        self.step_data = data.copy()
        
        # Emit data changed signal
        self.dataChanged.emit(self.step_data)
        
        # Also emit completeChanged to update the Next button
        self.completeChanged.emit()
    
    def on_validation_changed(self, is_valid):
        """Handle validation state changes."""
        # Emit completeChanged to update the Next button
        self.completeChanged.emit()
    
    def load_session_data(self, data: Dict[str, Any]):
        """Load data from session."""
        # Convert session data to page format
        page_data = {}
        
        # Patient info
        if 'patient_demographics' in data:
            demo = data['patient_demographics']
            page_data['patient_name'] = demo.get('name', '')
            page_data['patient_id'] = demo.get('patient_id', '')
        
        # Session info
        if 'session_info' in data:
            session = data['session_info']
            page_data['session_date'] = session.get('date', '')
            page_data['session_type'] = session.get('type', '')
        
        # Notes
        if 'assessment_notes' in data:
            notes = data['assessment_notes']
            page_data['notes'] = notes.get('notes', '')
        
        # Set the data
        self.patient_page.set_form_data(page_data)
    
    def validate_step(self) -> bool:
        """Validate step data."""
        if hasattr(self, 'patient_page') and self.patient_page:
            return self.patient_page.validate_form()
        return False
    
    def isComplete(self) -> bool:
        """Check if the page is complete and ready to proceed."""
        if hasattr(self, 'patient_page') and self.patient_page:
            return self.patient_page.isComplete()
        return False
    
    def validatePage(self) -> bool:
        """Validate the page data."""
        if hasattr(self, 'patient_page') and self.patient_page:
            return self.patient_page.validatePage()
        return False
    
    def get_step_data(self) -> Dict[str, Any]:
        """Get current step data."""
        return self.step_data