#!/usr/bin/env python3
"""
New UI Application for Voice Analysis Tool

This is the main application entry point for the new UI system.
It provides a modern, clean interface using the core API.
"""

import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QMenuBar, QAction, QMessageBox, QStatusBar, QGroupBox
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QIcon, QFont, QColor

# Add core directory to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

from core.api import VoiceAnalysisAPI
from newui.auth_dialog import AuthDialog
from newui.session_wizard.session_wizard import SessionWizard
from newui.primitives.microphone_control import MicrophoneControlWidget
from styles.effects import apply_shadow
from util.styleclass import add_class, apply_panel_style, apply_primary_button_style, apply_ghost_button_style
from core.audio.global_microphone_manager import get_global_microphone_manager


class NewUIMainWindow(QMainWindow):
    """
    Main window for the new UI system.
    
    This window provides:
    - Modern authentication dialog
    - Guided session wizard
    - Clean, accessible interface
    - Integration with core API
    """
    
    # Signals
    ui_switched = pyqtSignal(bool)  # Emitted when UI is switched
    session_completed = pyqtSignal(str)  # Emitted when session is completed
    
    def __init__(self, data_dir: str = "data"):
        super().__init__()
        self.api = VoiceAnalysisAPI(data_dir)
        self.current_session_id = None
        self.is_authenticated = False
        self.global_mic_manager = get_global_microphone_manager()
        
        # Initialize UI
        self.init_ui()
        self.setup_connections()
        
        # Show authentication dialog
        self.show_authentication()
    
    def init_ui(self):
        """Initialize the user interface."""
        self.setWindowTitle("Voice Analysis Tool v1.0 - New UI")
        self.setGeometry(100, 100, 1200, 800)
        
        # Create menu bar
        self.create_menu_bar()
        
        # Create status bar
        self.create_status_bar()
        
        # Set up central widget
        self.setup_central_widget()
        
        # Apply theme
        self.apply_theme()
        
        # Apply shadows to main window buttons
        self.apply_button_shadows()
    
    def create_menu_bar(self):
        """Create the menu bar with new UI options."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu('&File')
        
        # New Session action
        new_session_action = QAction('&New Session', self)
        new_session_action.setShortcut('Ctrl+N')
        new_session_action.triggered.connect(self.start_new_session)
        file_menu.addAction(new_session_action)
        
        # Load Session action
        load_session_action = QAction('&Load Session', self)
        load_session_action.setShortcut('Ctrl+O')
        load_session_action.triggered.connect(self.load_session)
        file_menu.addAction(load_session_action)
        
        file_menu.addSeparator()
        
        # Exit action
        exit_action = QAction('E&xit', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Tools menu
        tools_menu = menubar.addMenu('&Tools')
        
        # Microphone Settings action
        mic_settings_action = QAction('&Microphone Settings', self)
        mic_settings_action.triggered.connect(self.show_microphone_settings)
        tools_menu.addAction(mic_settings_action)
        
        tools_menu.addSeparator()
        
        # CLI Demo action
        cli_demo_action = QAction('&CLI Demo', self)
        cli_demo_action.triggered.connect(self.open_cli_demo)
        tools_menu.addAction(cli_demo_action)
        
        # System Info action
        system_info_action = QAction('&System Info', self)
        system_info_action.triggered.connect(self.show_system_info)
        tools_menu.addAction(system_info_action)
        
        # Help menu
        help_menu = menubar.addMenu('&Help')
        
        # About action
        about_action = QAction('&About', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def create_status_bar(self):
        """Create the status bar."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
    
    def setup_central_widget(self):
        """Set up the central widget."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(30)
        
        # Welcome message
        welcome_label = QLabel("Welcome to Voice Analysis Tool")
        welcome_label.setObjectName("PageHeader")
        welcome_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(welcome_label)
        
        # Description
        desc_label = QLabel("A modern voice analysis application with guided workflows and comprehensive analysis capabilities.")
        desc_label.setObjectName("BodyText")
        desc_label.setAlignment(Qt.AlignCenter)
        desc_label.setWordWrap(True)
        main_layout.addWidget(desc_label)
        
        # Action buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(20)
        
        # New Session button
        self.new_session_btn = QPushButton("🎤 New Session")
        self.new_session_btn.setObjectName("PrimaryButton")
        self.new_session_btn.setMinimumSize(200, 60)
        self.new_session_btn.clicked.connect(self.start_new_session)
        button_layout.addWidget(self.new_session_btn)
        
        # Load Session button
        self.load_session_btn = QPushButton("📂 Load Session")
        self.load_session_btn.setObjectName("SecondaryButton")
        self.load_session_btn.setMinimumSize(200, 60)
        self.load_session_btn.clicked.connect(self.load_session)
        button_layout.addWidget(self.load_session_btn)
        
        
        # Microphone Settings button
        self.mic_settings_btn = QPushButton("🎤 Microphone Settings")
        self.mic_settings_btn.setObjectName("QuaternaryButton")
        self.mic_settings_btn.setMinimumSize(200, 60)
        self.mic_settings_btn.clicked.connect(self.show_microphone_settings)
        button_layout.addWidget(self.mic_settings_btn)
        
        main_layout.addLayout(button_layout)
        
        # Session info
        self.session_info_label = QLabel("No active session")
        self.session_info_label.setObjectName("BodyText")
        self.session_info_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.session_info_label)
        
        # Add stretch to push everything to center
        main_layout.addStretch()
    
    def apply_theme(self):
        """Apply the Rose Solarized theme using our theming system."""
        # The theme is already applied globally in main.py
        # Here we just need to apply CSS classes to specific widgets
        
        # Apply panel styling to group boxes
        for group_box in self.findChildren(QGroupBox):
            apply_panel_style(group_box)
        
        # Apply button styling based on object names
        for button in self.findChildren(QPushButton):
            if button.objectName() == "PrimaryButton":
                apply_primary_button_style(button)
            elif button.objectName() == "SecondaryButton" or button.objectName() == "TertiaryButton":
                apply_ghost_button_style(button)
            elif "New Session" in button.text() or "Load Session" in button.text():
                apply_primary_button_style(button)
            elif "Cancel" in button.text() or "Close" in button.text():
                apply_ghost_button_style(button)
        
        # Apply title styling to headers
        for label in self.findChildren(QLabel):
            if label.objectName() == "PageHeader":
                add_class(label, 'title')
            elif label.objectName() == "BodyText":
                add_class(label, 'subtitle')
    
    def load_cards_stylesheet(self):
        """Load the cards.qss stylesheet."""
        try:
            import os
            cards_path = os.path.join(os.path.dirname(__file__), '..', 'styles', 'cards.qss')
            if os.path.exists(cards_path):
                with open(cards_path, 'r', encoding='utf-8') as f:
                    return f.read()
        except Exception as e:
            print(f"Error loading cards stylesheet: {e}")
        return ""
    
    def apply_button_shadows(self):
        """Apply soft shadows to main window buttons."""
        # Apply very subtle shadows to the main action buttons to avoid text blurriness
        if hasattr(self, 'new_session_btn'):
            apply_shadow(self.new_session_btn, blur=4, x_offset=0, y_offset=1, color=QColor(0, 0, 0, 30))
        if hasattr(self, 'load_session_btn'):
            apply_shadow(self.load_session_btn, blur=4, x_offset=0, y_offset=1, color=QColor(0, 0, 0, 30))
        if hasattr(self, 'mic_settings_btn'):
            apply_shadow(self.mic_settings_btn, blur=4, x_offset=0, y_offset=1, color=QColor(0, 0, 0, 30))
    
    def setup_connections(self):
        """Setup signal connections."""
        pass
    
    def show_authentication(self):
        """Show the authentication dialog."""
        self.auth_dialog = AuthDialog(self)
        self.auth_dialog.authenticated.connect(self.on_authentication_successful)
        self.auth_dialog.demoRequested.connect(self.on_demo_requested)
        self.auth_dialog.cancelled.connect(self.on_authentication_cancelled)
        
        if self.auth_dialog.exec_() == AuthDialog.Accepted:
            self.is_authenticated = True
            self.update_status("Authenticated")
        else:
            self.close()
    
    def on_authentication_successful(self, email):
        """Handle successful authentication."""
        print(f"✅ Authentication successful for: {email}")
        self.is_authenticated = True
        self.update_status(f"Authenticated as {email}")
        # Ensure main window is visible after authentication
        self.show()
        self.raise_()
        self.activateWindow()
    
    def on_demo_requested(self):
        """Handle demo mode request."""
        print("🎮 Demo mode requested")
        self.is_authenticated = True
        self.update_status("Demo mode")
        # Close the auth dialog and ensure main window is visible
        if self.auth_dialog:
            self.auth_dialog.accept()
        self.show()
        self.raise_()
        self.activateWindow()
    
    def on_authentication_cancelled(self):
        """Handle authentication cancellation."""
        print("❌ Authentication cancelled")
        self.close()
        QApplication.quit()
    
    def closeEvent(self, event):
        """Handle the close event to ensure clean shutdown."""
        print("🔄 Application closing...")
        
        # Clean up any open dialogs
        if hasattr(self, 'auth_dialog') and self.auth_dialog:
            self.auth_dialog.close()
        
        if hasattr(self, 'session_wizard') and self.session_wizard:
            self.session_wizard.close()
        
        # Accept the close event
        event.accept()
        
        # Force quit the application
        QApplication.quit()
    
    def start_new_session(self):
        """Start a new session using the session wizard."""
        if not self.is_authenticated:
            self.show_authentication()
            return
        
        print("🚀 Starting new session with Session Wizard")
        
        # Create and show session wizard
        self.session_wizard = SessionWizard(self, self.api)
        self.session_wizard.finished.connect(self.on_session_wizard_finished)
        self.session_wizard.sessionCancelled.connect(self.on_session_cancelled)
        
        # Hide main window while wizard is open
        self.hide()
        
        # Execute wizard (this will block until wizard is closed)
        result = self.session_wizard.exec_()
        
        if result == SessionWizard.Accepted:
            print("✅ Session completed successfully")
            # Show main window and update session info
            self.show()
            self.update_session_info()
        else:
            print("❌ Session cancelled")
            # If cancelled from first page, show authentication dialog again
            # Don't show main window first - go directly to auth
            print("🔄 Showing authentication dialog again...")
            self.show_authentication()
    
    def load_session(self):
        """Load an existing session."""
        if not self.is_authenticated:
            self.show_authentication()
            return
        
        # Get list of sessions
        sessions = self.api.list_sessions()
        if not sessions:
            QMessageBox.information(self, "No Sessions", "No sessions found.")
            return
        
        # For now, just show a simple message
        # In a full implementation, you'd show a session selection dialog
        QMessageBox.information(self, "Load Session", f"Found {len(sessions)} sessions. Session loading dialog would open here.")
    
    def open_cli_demo(self):
        """Open CLI demo in a subprocess."""
        import subprocess
        
        try:
            cli_path = os.path.join(os.path.dirname(__file__), '..', 'core', 'cli_demo.py')
            subprocess.Popen([sys.executable, cli_path])
            self.update_status("CLI Demo opened")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to open CLI demo: {e}")
    
    def show_microphone_settings(self):
        """Show microphone settings dialog."""
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QDialogButtonBox
        
        # Create dialog
        dialog = QDialog(self)
        dialog.setWindowTitle("Microphone Settings")
        dialog.setModal(True)
        dialog.resize(500, 400)
        
        # Create layout
        layout = QVBoxLayout(dialog)
        
        # Add microphone control widget
        self.mic_control = MicrophoneControlWidget()
        layout.addWidget(self.mic_control)
        
        # Add dialog buttons
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(dialog.accept)
        button_box.rejected.connect(dialog.reject)
        layout.addWidget(button_box)
        
        # Connect signals
        self.mic_control.gain_changed.connect(self._on_microphone_gain_changed)
        self.mic_control.device_changed.connect(self._on_microphone_device_changed)
        
        # Show dialog
        if dialog.exec_() == QDialog.Accepted:
            self.update_status("Microphone settings saved")
        else:
            self.update_status("Microphone settings cancelled")
            
        # Cleanup
        if hasattr(self, 'mic_control'):
            self.mic_control.cleanup()
            delattr(self, 'mic_control')
    
    def _on_microphone_gain_changed(self, gain):
        """Handle microphone gain change."""
        print(f"Microphone gain changed to: {int(gain * 100)}% (applied globally)")
        # The global manager already handles this, but we can add app-specific logic here
        
    def _on_microphone_device_changed(self, device_name):
        """Handle microphone device change."""
        print(f"Microphone device changed to: {device_name} (applied globally)")
        # The global manager already handles this, but we can add app-specific logic here

    def show_system_info(self):
        """Show system information."""
        from core.api import get_system_info
        
        info = get_system_info()
        info_text = "\n".join([f"{key}: {value}" for key, value in info.items()])
        
        QMessageBox.information(self, "System Information", info_text)
    
    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(self, "About Voice Analysis Tool", 
                         "Voice Analysis Tool v1.0\n\n"
                         "A comprehensive voice analysis application with:\n"
                         "• Real-time audio recording and playback\n"
                         "• Acoustic analysis using Praat and librosa\n"
                         "• Session management and comparison\n"
                         "• PDF and CSV report generation\n"
                         "• Modern, accessible user interface\n\n"
                         "New UI Features:\n"
                         "• Guided session wizard\n"
                         "• Enhanced accessibility\n"
                         "• Improved user experience")
    
    def on_session_cancelled(self):
        """Handle session wizard cancellation."""
        print("❌ Session cancelled via signal")
        # Ensure wizard is hidden/closed
        if hasattr(self, 'session_wizard') and self.session_wizard:
            self.session_wizard.hide()
            self.session_wizard.close()
        # Show authentication dialog again
        print("🔄 Showing authentication dialog again...")
        self.show_authentication()
    
    def on_session_wizard_finished(self, result):
        """Handle session wizard completion."""
        if result == SessionWizard.Accepted:
            print("✅ Session completed successfully")
            self.update_session_info()
            self.session_completed.emit(self.current_session_id or "unknown")
        else:
            print("❌ Session cancelled")
    
    def update_session_info(self):
        """Update the session info display."""
        session = self.api.get_current_session()
        if session:
            self.current_session_id = session.session_id
            info_text = f"Active Session: {session.patient_name or 'Anonymous'} ({session.session_id[:8]}...)"
            self.session_info_label.setText(info_text)
            self.update_status("Session active")
        else:
            self.session_info_label.setText("No active session")
            self.update_status("Ready")
    
    def update_status(self, message):
        """Update the status bar message."""
        self.status_bar.showMessage(message)


def create_app(data_dir: str = "data") -> NewUIMainWindow:
    """Create a new UI application instance."""
    return NewUIMainWindow(data_dir)


def main():
    """Main entry point for the new UI application."""
    # Enable high DPI scaling for better display on modern screens
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    # Create the application
    app = QApplication(sys.argv)
    app.setApplicationName("Voice Analysis Tool")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Voice Analysis Lab")
    
    # Create and show the main window
    window = NewUIMainWindow()
    window.show()
    
    # Start the event loop
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
