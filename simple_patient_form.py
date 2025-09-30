#!/usr/bin/env python3
"""
Simple Patient Form Test - No responsive layout
"""

import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                             QWidget, QLabel, QLineEdit, QComboBox, QDateEdit, 
                             QPlainTextEdit, QFormLayout)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

class SimplePatientForm(QWidget):
    """Simple patient form without responsive layout."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
    
    def init_ui(self):
        """Initialize the user interface."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Title
        title = QLabel("Patient Information")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Enter patient demographics and session details")
        subtitle.setFont(QFont("Arial", 12))
        layout.addWidget(subtitle)
        
        # Form layout
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        
        # Patient Name
        self.patient_name_input = QLineEdit()
        self.patient_name_input.setPlaceholderText("Enter patient's full name")
        form_layout.addRow("Patient Name:", self.patient_name_input)
        
        # Patient ID
        self.patient_id_input = QLineEdit()
        self.patient_id_input.setPlaceholderText("Enter patient ID (optional)")
        form_layout.addRow("Patient ID:", self.patient_id_input)
        
        # Session Date
        self.session_date_input = QDateEdit()
        self.session_date_input.setDate(QDate.currentDate())
        self.session_date_input.setCalendarPopup(True)
        form_layout.addRow("Session Date:", self.session_date_input)
        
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
        form_layout.addRow("Session Type:", self.session_type_combo)
        
        layout.addLayout(form_layout)
        
        # Notes section
        notes_label = QLabel("Assessment Notes:")
        notes_label.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(notes_label)
        
        self.notes_text = QPlainTextEdit()
        self.notes_text.setPlaceholderText("Enter patient assessment notes, chief complaint, relevant history, session goals, and any additional observations...")
        layout.addWidget(self.notes_text)
        
        # Helper text
        helper = QLabel("Optional - visible in exported report")
        helper.setStyleSheet("color: gray; font-style: italic;")
        layout.addWidget(helper)
        
        # Add stretch
        layout.addStretch()

class TestWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simple Patient Form Test")
        self.setGeometry(100, 100, 800, 600)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create layout
        layout = QVBoxLayout(central_widget)
        
        # Create the simple form
        self.patient_form = SimplePatientForm()
        layout.addWidget(self.patient_form)

def main():
    app = QApplication(sys.argv)
    window = TestWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
