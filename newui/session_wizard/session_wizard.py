"""
Session Wizard - Main Wizard Container

A comprehensive QWizard-based interface for guided voice therapy sessions.
Provides a structured workflow through 6 steps with recording, analysis, and review.
"""

import sys
import os
from typing import Dict, Any, Optional

from PyQt5.QtWidgets import (QWizard, QWizardPage, QVBoxLayout, QHBoxLayout, 
                             QWidget, QLabel, QProgressBar, QPushButton,
                             QMessageBox, QApplication)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer, QSettings
from PyQt5.QtGui import QFont, QIcon, QPixmap, QColor

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Import primitive components
from ..primitives import Header, PrimaryButton, SecondaryButton, Panel
from util.styleclass import add_class, apply_panel_style, apply_primary_button_style, apply_ghost_button_style
from styles.effects import apply_shadow


class SessionWizard(QWizard):
    """
    Main session wizard for guided voice therapy sessions.
    
    Provides a structured 6-step workflow:
    1. Patient/Session Info
    2. Glissando Exercise
    3. Core Tone Exercise  
    4. Song Exercise
    5. Improvisation Exercise
    6. Review & Export
    
    Features:
    - Progress indicator
    - Keyboard shortcuts (Next/Back)
    - Session data persistence
    - Real-time analysis feedback
    - Clinician rating system
    """
    
    # Signals
    sessionCompleted = pyqtSignal(dict)  # session_data
    sessionCancelled = pyqtSignal()
    stepChanged = pyqtSignal(int)  # current_step
    
    def __init__(self, parent=None, api=None):
        super().__init__(parent)
        
        # Store API reference
        self.api = api
        
        # Theme tokens are now handled globally in main.py
        self.tokens = {}
        
        # Session data storage
        self.session_data = {
            'patient_info': {},
            'exercises': {
                'glissando': {},
                'core_tone': {},
                'song': {},
                'improvisation': {}
            },
            'metadata': {
                'created_at': None,
                'completed_at': None,
                'duration': 0
            }
        }
        
        # Initialize wizard
        self.init_wizard()
        self.setup_connections()
        
        # Hover effects are automatically loaded by apply_theme_to_app
    
    def init_wizard(self):
        """Initialize the wizard interface."""
        # Set wizard properties
        self.setWindowTitle("Voice Analysis Session Wizard")
        self.setModal(True)
        self.setWindowFlags(Qt.Dialog | Qt.WindowTitleHint | Qt.WindowCloseButtonHint)
        
        # Set wizard style
        self.setWizardStyle(QWizard.ModernStyle)
        self.setOption(QWizard.HaveHelpButton, False)
        self.setOption(QWizard.HaveCustomButton1, False)
        self.setOption(QWizard.HaveCustomButton2, False)
        self.setOption(QWizard.HaveCustomButton3, False)
        
        # Set button text for testing
        self.setButtonText(QWizard.NextButton, "Next")
        self.setButtonText(QWizard.BackButton, "Back")
        self.setButtonText(QWizard.FinishButton, "Finish")
        self.setButtonText(QWizard.CancelButton, "Cancel")
        
        # Set minimum size floor
        self.setMinimumSize(1000, 720)
        
        # Create pages
        self.create_pages()
        
        # Setup progress indicator
        self.setup_progress_indicator()
        
        # Ensure buttons are always enabled
        self.setOption(QWizard.NoBackButtonOnStartPage, False)
        self.setOption(QWizard.NoBackButtonOnLastPage, False)
        
        # Apply ghost pill styling to wizard buttons
        self.apply_ghost_pill_styling()
        
        # Apply Rose Solarized theme to all wizard components with delay
        # to ensure all buttons are created first
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(100, self.apply_theme)
        
        # Also reapply theme when wizard is shown
        self.showEvent = self._on_show_event
    
    def apply_ghost_pill_styling(self):
        """Apply ghost pill styling directly to wizard buttons."""
        # Use hardcoded colors to ensure they work
        ghost_pill_style = """
            QPushButton#__qt__passive_wizardbutton0,
            QPushButton#__qt__passive_wizardbutton1,
            QPushButton#qt_wizard_finish,
            QPushButton#qt_wizard_cancel {
                background-color: transparent !important;
                border: 2px solid #666666 !important;
                border-radius: 20px !important;
                padding: 8px 16px !important;
                font-weight: 500 !important;
                min-width: 80px !important;
                color: #333333 !important;
            }
            
            QPushButton#__qt__passive_wizardbutton0:hover,
            QPushButton#__qt__passive_wizardbutton1:hover,
            QPushButton#qt_wizard_finish:hover,
            QPushButton#qt_wizard_cancel:hover {
                background-color: #f0f0f0 !important;
                border-color: #666666 !important;
                color: #333333 !important;
            }
            
            QPushButton#__qt__passive_wizardbutton0:pressed,
            QPushButton#__qt__passive_wizardbutton1:pressed,
            QPushButton#qt_wizard_finish:pressed,
            QPushButton#qt_wizard_cancel:pressed {
                background-color: #e0e0e0 !important;
                border-color: #666666 !important;
                color: #333333 !important;
            }
            
            QPushButton#__qt__passive_wizardbutton0:disabled,
            QPushButton#__qt__passive_wizardbutton1:disabled,
            QPushButton#qt_wizard_finish:disabled,
            QPushButton#qt_wizard_cancel:disabled {
                background-color: transparent !important;
                color: #999999 !important;
                border-color: #999999 !important;
                opacity: 0.5 !important;
            }
        """
        
        # Apply to all wizard buttons
        try:
            back_btn = self.button(QWizard.BackButton)
            next_btn = self.button(QWizard.NextButton)
            finish_btn = self.button(QWizard.FinishButton)
            cancel_btn = self.button(QWizard.CancelButton)
            
            if back_btn:
                back_btn.setStyleSheet(ghost_pill_style)
                # Apply very subtle shadow to ghost-pill buttons to avoid text blurriness
                apply_shadow(back_btn, blur=4, x_offset=0, y_offset=1, color=QColor(0, 0, 0, 30))
            if next_btn:
                next_btn.setStyleSheet(ghost_pill_style)
                apply_shadow(next_btn, blur=4, x_offset=0, y_offset=1, color=QColor(0, 0, 0, 30))
            if finish_btn:
                finish_btn.setStyleSheet(ghost_pill_style)
                apply_shadow(finish_btn, blur=4, x_offset=0, y_offset=1, color=QColor(0, 0, 0, 30))
            if cancel_btn:
                cancel_btn.setStyleSheet(ghost_pill_style)
                apply_shadow(cancel_btn, blur=4, x_offset=0, y_offset=1, color=QColor(0, 0, 0, 30))
                
        except Exception as e:
            print(f"Warning: Could not apply ghost pill styling: {e}")
    
    def create_pages(self):
        """Create all wizard pages."""
        # Import step classes
        from .patient_info_step import PatientInfoStep
        from .glissando_step import GlissandoStep
        from .core_tone_step import CoreToneStep
        from .song_step import SongStep
        from .improvisation_step import ImprovisationStep
        from .review_step import ReviewStep
        
        # Create step instances
        self.patient_step = PatientInfoStep()
        self.glissando_step = GlissandoStep()
        self.core_tone_step = CoreToneStep()
        self.song_step = SongStep()
        self.improvisation_step = ImprovisationStep()
        self.review_step = ReviewStep()
        
        # Add pages to wizard
        self.addPage(self.patient_step)
        self.addPage(self.glissando_step)
        self.addPage(self.core_tone_step)
        self.addPage(self.song_step)
        self.addPage(self.improvisation_step)
        self.addPage(self.review_step)
    
    def setup_progress_indicator(self):
        """Setup the progress indicator."""
        # Create progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 6)  # 6 steps
        self.progress_bar.setValue(0)
        self.progress_bar.setObjectName("WizardProgressBar")
        
        # Step labels
        self.step_labels = [
            "Patient Information",
            "Glissando Exercise", 
            "Core Tone Exercise",
            "Song Exercise",
            "Improvisation Exercise",
            "Review & Export"
        ]
        
        self.current_step_label = QLabel("Step 1: Patient Information")
        self.current_step_label.setObjectName("CurrentStepLabel")
        
        # Add progress indicator to main layout
        self.main_layout = self.layout()
        if self.main_layout:
            # Create progress panel
            progress_panel = Panel("Session Progress")
            progress_layout = QVBoxLayout()
            
            # Progress header
            progress_header = Header("Session Progress", size="small")
            progress_layout.addWidget(progress_header)
            
            # Progress bar
            progress_layout.addWidget(self.progress_bar)
            
            # Current step label
            progress_layout.addWidget(self.current_step_label)
            
            progress_panel.add_layout(progress_layout)
            
            # Insert at the top of the main layout
            self.main_layout.insertWidget(0, progress_panel)
    
    def setup_connections(self):
        """Setup signal connections."""
        # Connect wizard signals
        self.currentIdChanged.connect(self.on_current_id_changed)
        self.finished.connect(self.on_wizard_finished)
        self.rejected.connect(self.on_wizard_cancelled)
        
        # Connect step signals
        self.patient_step.dataChanged.connect(self.on_patient_data_changed)
        self.glissando_step.exerciseCompleted.connect(self.on_exercise_completed)
        self.core_tone_step.exerciseCompleted.connect(self.on_exercise_completed)
        self.song_step.exerciseCompleted.connect(self.on_exercise_completed)
        self.improvisation_step.exerciseCompleted.connect(self.on_exercise_completed)
        
        # Connect review step
        self.review_step.exportRequested.connect(self.on_export_requested)
    
    def on_current_id_changed(self, step_id: int):
        """Handle step changes."""
        # Update progress bar
        self.progress_bar.setValue(step_id)
        
        # Update step label
        if 0 <= step_id < len(self.step_labels):
            self.current_step_label.setText(f"Step {step_id + 1}: {self.step_labels[step_id]}")
        
        # Emit step changed signal
        self.stepChanged.emit(step_id)
        
        # Pass session data to current step
        self.update_current_step_data()
        
        # Force button update
        self.update_buttons()
    
    def on_patient_data_changed(self, data: dict):
        """Handle patient data changes."""
        self.session_data['patient_info'].update(data)
        # Don't call update_current_step_data() here to avoid recursion
    
    def on_exercise_completed(self, exercise_type: str, data: dict):
        """Handle exercise completion."""
        self.session_data['exercises'][exercise_type].update(data)
        self.update_current_step_data()
    
    def on_export_requested(self, export_data: dict):
        """Handle export request."""
        # Merge export data with session data
        self.session_data.update(export_data)
        self.session_data['metadata']['completed_at'] = self.get_current_timestamp()
        
        # Emit completion signal
        self.sessionCompleted.emit(self.session_data)
        
        # Close wizard
        self.accept()
    
    def on_wizard_finished(self, result: int):
        """Handle wizard completion."""
        if result == QWizard.Accepted:
            self.session_data['metadata']['completed_at'] = self.get_current_timestamp()
            self.sessionCompleted.emit(self.session_data)
        else:
            self.sessionCancelled.emit()
    
    def on_wizard_cancelled(self):
        """Handle wizard cancellation."""
        self.sessionCancelled.emit()
    
    def update_current_step_data(self):
        """Update current step with session data."""
        current_id = self.currentId()
        
        if current_id == 0:  # Patient info
            self.patient_step.set_session_data(self.session_data)
        elif current_id == 1:  # Glissando
            self.glissando_step.set_session_data(self.session_data)
        elif current_id == 2:  # Core tone
            self.core_tone_step.set_session_data(self.session_data)
        elif current_id == 3:  # Song
            self.song_step.set_session_data(self.session_data)
        elif current_id == 4:  # Improvisation
            self.improvisation_step.set_session_data(self.session_data)
        elif current_id == 5:  # Review
            self.review_step.set_session_data(self.session_data)
    
    def get_current_timestamp(self) -> str:
        """Get current timestamp as string."""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def update_buttons(self):
        """Force update of wizard buttons."""
        # Force the wizard to update button states
        self.button(QWizard.BackButton).setEnabled(True)
        self.button(QWizard.NextButton).setEnabled(True)
        self.button(QWizard.FinishButton).setEnabled(True)
        
        # Update button text
        current_id = self.currentId()
        if current_id == 0:
            # First page - enable back button to return to login
            self.button(QWizard.BackButton).setEnabled(True)
            self.button(QWizard.BackButton).setText("Back to Login")
        elif current_id == len(self.pageIds()) - 1:
            # Last page - show finish button instead of next
            self.button(QWizard.NextButton).setVisible(False)
            self.button(QWizard.FinishButton).setVisible(True)
        else:
            # Middle pages - show next button
            self.button(QWizard.NextButton).setVisible(True)
            self.button(QWizard.FinishButton).setVisible(False)
        
        # Reapply ghost pill styling after button updates
        self.apply_ghost_pill_styling()
    
    def showEvent(self, event):
        """Override showEvent to apply styling when wizard is shown."""
        super().showEvent(event)
        # Apply ghost pill styling when wizard is shown with a delay
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(100, self.apply_ghost_pill_styling)
    
    def back(self):
        """Override back button behavior."""
        current_id = self.currentId()
        print(f"🔙 Back button clicked on page {current_id}")
        if current_id == 0:
            # First page - close wizard and return to login
            print("🔙 First page - closing wizard and returning to login")
            self.reject()  # This will close the wizard and return to main window
            return
        else:
            # Other pages - use default back behavior
            print(f"🔙 Page {current_id} - using default back behavior")
            super().back()
    
    def button(self, which):
        """Override button method to handle back button clicks."""
        button = super().button(which)
        if which == QWizard.BackButton and button:
            # Disconnect any existing connections to avoid duplicates
            try:
                button.clicked.disconnect()
            except TypeError:
                pass  # No connections to disconnect
            
            # Connect to our custom handler
            button.clicked.connect(self._on_back_button_clicked)
        return button
    
    def _on_back_button_clicked(self):
        """Handle back button click."""
        current_id = self.currentId()
        print(f"🔙 Back button clicked via signal on page {current_id}")
        if current_id == 0:
            # First page - close wizard and return to login
            print("🔙 First page - closing wizard and returning to login")
            # Reject the wizard to close it and trigger cancelled signal
            self.reject()
        else:
            # Other pages - use default back behavior
            print(f"🔙 Page {current_id} - using default back behavior")
            super().back()
    
    def apply_theme(self):
        """Apply Rose Solarized theme to the wizard."""
        # Apply panel styling to panels
        for panel in self.findChildren(Panel):
            apply_panel_style(panel)
        
        # Apply button styling to all buttons in the wizard
        self._apply_button_theming(self)
        
        # Apply theme to all wizard pages
        for page_id in range(len(self.pageIds())):
            page = self.page(page_id)
            if page:
                # Apply panel styling to panels in pages
                for panel in page.findChildren(Panel):
                    apply_panel_style(panel)
                
                # Apply button styling to buttons in pages
                self._apply_button_theming(page)
        
        # Apply QSS directly to wizard buttons and progress bars
        self._apply_direct_qss()
    
    def _apply_button_theming(self, widget):
        """Apply button theming to all buttons in a widget."""
        for button in widget.findChildren(QPushButton):
            button_text = button.text().lower()
            
            # Apply primary styling
            if (isinstance(button, PrimaryButton) or 
                "record" in button_text or "start" in button_text or
                "next" in button_text or "finish" in button_text):
                apply_primary_button_style(button)
            
            # Apply ghost styling
            elif (isinstance(button, SecondaryButton) or
                  "stop" in button_text or "play" in button_text or
                  "cancel" in button_text or "back" in button_text):
                apply_ghost_button_style(button)
            
            # Apply ghost styling to wizard navigation buttons
            elif button.objectName() in ["qt_wizard_back", "qt_wizard_next", "qt_wizard_finish", "qt_wizard_cancel"]:
                apply_ghost_button_style(button)
    
    def _on_show_event(self, event):
        """Handle show event to reapply theme."""
        # Call the original showEvent if it exists
        if hasattr(super(), 'showEvent'):
            super().showEvent(event)
        
        # Reapply theme with a small delay
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(50, self.apply_theme)
    
    def _apply_direct_qss(self):
        """Apply QSS directly to wizard components."""
        # Get the current stylesheet
        current_style = self.styleSheet()
        
        # Add wizard-specific QSS
        wizard_qss = """
            /* Wizard navigation buttons */
            QPushButton#qt_wizard_back,
            QPushButton#qt_wizard_next,
            QPushButton#qt_wizard_finish,
            QPushButton#qt_wizard_cancel {
                background-color: transparent;
                border: 1px solid #839496;
                color: #073642;
                border-radius: 8px;
                padding: 6px 14px;
                font-weight: 500;
                font-size: 11pt;
                min-height: 20px;
            }
            
            QPushButton#qt_wizard_back:hover,
            QPushButton#qt_wizard_cancel:hover {
                background-color: #93a1a1;
                border-color: #d33682;
            }
            
            QPushButton#qt_wizard_next:hover,
            QPushButton#qt_wizard_finish:hover {
                background-color: #dd92b6;
                color: #ffffff;
                border-color: #dd92b6;
            }
            
            /* Recording control buttons */
            QPushButton[objectName="stopButton"],
            QPushButton[objectName="playButton"] {
                background-color: transparent;
                border: 1px solid #839496;
                color: #073642;
                border-radius: 8px;
                padding: 6px 14px;
                font-weight: 500;
                font-size: 11pt;
                min-height: 20px;
            }
            
            QPushButton[objectName="stopButton"]:hover,
            QPushButton[objectName="playButton"]:hover {
                background-color: #93a1a1;
                border-color: #d33682;
            }
            
            /* Progress bar */
            QProgressBar {
                background-color: #93a1a1;
                color: #073642;
                border: 1px solid #839496;
                border-radius: 6px;
                text-align: center;
                font-size: 10pt;
                height: 20px;
            }
            
            QProgressBar::chunk {
                background-color: #2aa198;
                border-radius: 6px;
            }
        """
        
        # Apply the combined stylesheet
        self.setStyleSheet(current_style + "\n" + wizard_qss)
    
    def load_global_button_styles(self):
        """Load global button hover effects after theme application."""
        app = QApplication.instance()
        if app:
            import os
            # Use the simplified hover-only stylesheet
            hover_qss_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "styles", "hover_effects_only.qss")
            if os.path.exists(hover_qss_path):
                with open(hover_qss_path, 'r', encoding='utf-8') as f:
                    hover_qss = f.read()
                # Append to existing stylesheet instead of replacing
                current_style = app.styleSheet()
                app.setStyleSheet(current_style + "\n" + hover_qss)
    
    def keyPressEvent(self, event):
        """Handle key press events for shortcuts."""
        if event.key() == Qt.Key_Right or event.key() == Qt.Key_Return:
            # Next step
            if self.currentId() < self.pageIds()[-1]:
                self.next()
        elif event.key() == Qt.Key_Left:
            # Previous step
            if self.currentId() > 0:
                self.back()
        elif event.key() == Qt.Key_Escape:
            # Cancel wizard
            self.reject()
        else:
            super().keyPressEvent(event)
    
    def get_session_data(self) -> dict:
        """Get current session data."""
        return self.session_data.copy()
    
    def set_session_data(self, data: dict):
        """Set session data."""
        self.session_data.update(data)
        self.update_current_step_data()


def main():
    """Demo function to test the session wizard."""
    app = QApplication(sys.argv)
    
    # Apply theme
    apply_theme_to_app(app)
    
    # Create wizard
    wizard = SessionWizard()
    
    # Connect signals
    wizard.sessionCompleted.connect(lambda data: print(f"Session completed: {data}"))
    wizard.sessionCancelled.connect(lambda: print("Session cancelled"))
    wizard.stepChanged.connect(lambda step: print(f"Step changed to: {step}"))
    
    # Show wizard
    result = wizard.exec_()
    
    if result == QWizard.Accepted:
        print("Wizard completed successfully")
    else:
        print("Wizard cancelled")
    
    return result


if __name__ == "__main__":
    main()
