#!/usr/bin/env python3
"""
Test script to debug the patient form issue
"""

import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
from PyQt5.QtCore import Qt

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

class TestWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Patient Form Test")
        self.setGeometry(100, 100, 800, 600)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create layout
        layout = QVBoxLayout(central_widget)
        
        # Import and test the patient form
        try:
            from newui.session_wizard.patient_info_page import PatientInfoPage
            print("✓ PatientInfoPage imported successfully")
            
            # Create the form
            self.patient_form = PatientInfoPage()
            print("✓ PatientInfoPage created successfully")
            
            # Add to layout
            layout.addWidget(self.patient_form)
            print("✓ PatientInfoPage added to layout")
            
            # Check if input fields exist
            print(f"Patient name input exists: {hasattr(self.patient_form, 'patient_name_input')}")
            print(f"Patient ID input exists: {hasattr(self.patient_form, 'patient_id_input')}")
            print(f"Session type combo exists: {hasattr(self.patient_form, 'session_type_combo')}")
            
            if hasattr(self.patient_form, 'patient_name_input'):
                print(f"Patient name input visible: {self.patient_form.patient_name_input.isVisible()}")
                print(f"Patient name input enabled: {self.patient_form.patient_name_input.isEnabled()}")
            
        except Exception as e:
            print(f"✗ Error: {e}")
            import traceback
            traceback.print_exc()

def main():
    app = QApplication(sys.argv)
    window = TestWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
