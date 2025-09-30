"""
Modern Authentication Dialog

A redesigned authentication dialog using primitive components with:
- Tabbed interface (Sign In, Create Account, Security, Storage)
- Inline validation with real-time feedback
- Platform-aware button ordering and behavior
- Keyboard shortcuts (Enter submits, Esc cancels)
- Demo mode support
- Accessible design with proper ARIA labels
"""

import sys
import os
import re
import platform
from typing import Optional, Dict, Any

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, 
                             QWidget, QLineEdit, QPushButton, QCheckBox, 
                             QLabel, QMessageBox, QFrame, QSpacerItem, QSizePolicy,
                             QButtonGroup, QRadioButton, QSlider, QSpinBox,
                             QFileDialog, QTextEdit, QComboBox, QApplication)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer, QSettings
from PyQt5.QtGui import QFont, QIcon, QPixmap, QPalette

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import primitive components
from .primitives import (
    Header, PrimaryButton, SecondaryButton, LinkButton, 
    FormGroup, SimpleFormGroup, GroupedFormGroup,
    Panel, Card, Toolbar
)
from util.styleclass import add_class, apply_panel_style, apply_primary_button_style, apply_ghost_button_style


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class AuthDialog(QDialog):
    """
    Modern authentication dialog with tabbed interface.
    
    Features:
    - Tabbed interface with 4 tabs
    - Real-time inline validation
    - Platform-aware button ordering
    - Keyboard shortcuts (Enter/Esc)
    - Demo mode support
    - Accessible design
    
    Signals:
    - authenticated(email): Emitted when authentication succeeds
    - demoRequested(): Emitted when demo mode is requested
    - cancelled(): Emitted when dialog is cancelled
    """
    
    # Signals
    authenticated = pyqtSignal(str)  # email
    demoRequested = pyqtSignal()
    cancelled = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Dialog properties
        self.setWindowTitle("Voice Analysis Tool - Authentication")
        self.setModal(True)
        self.setWindowFlags(Qt.Dialog | Qt.WindowTitleHint | Qt.WindowCloseButtonHint)
        
        # Theme tokens are now handled globally in main.py
        self.tokens = {}
        
        # Platform detection
        self.is_macos = platform.system() == "Darwin"
        self.is_windows = platform.system() == "Windows"
        
        # Validation state
        self.validation_errors = {}
        self.is_valid = False
        
        # Settings
        self.settings = QSettings("VoiceAnalysisTool", "Authentication")
        
        # Initialize UI
        self.init_ui()
        self.setup_connections()
        self.load_settings()
        
        # Apply theme and load hover effects
        self.apply_theme()
    
        # Ensure input fields are properly configured
        self.ensure_input_fields_work()
        
        # Clear email field to ensure it's empty and ready for input
        self.clear_email_field()
    
    def init_ui(self):
        """Initialize the authentication dialog UI."""
        # Create main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(16)
        
        # Create header
        self.create_header(main_layout)
        
        # Create tab widget
        self.create_tabs(main_layout)
        
        # Create footer with buttons
        self.create_footer(main_layout)
        
        # Set minimum size
        self.setMinimumSize(500, 600)
        self.resize(600, 700)
    
    def create_header(self, parent_layout):
        """Create the dialog header."""
        # Main header
        self.header = Header(
            "Welcome to Voice Analysis Tool",
            "Sign in to access your voice therapy sessions and analysis tools",
            size="large"
        )
        self.header.set_alignment(Qt.AlignCenter)
        parent_layout.addWidget(self.header)
        
        # Demo link
        self.demo_link = LinkButton("Try Demo Mode")
        self.demo_link.setObjectName("demoModeButton")
        self.demo_link.clicked.connect(self.demoRequested.emit)
        
        # Center the demo link
        demo_container = QWidget()
        demo_layout = QHBoxLayout(demo_container)
        demo_layout.setContentsMargins(0, 0, 0, 0)
        demo_layout.addStretch()
        demo_layout.addWidget(self.demo_link)
        demo_layout.addStretch()
        
        parent_layout.addWidget(demo_container)
    
    def create_tabs(self, parent_layout):
        """Create the tabbed interface."""
        self.tab_widget = QTabWidget()
        self.tab_widget.setObjectName("AuthTabWidget")
        
        # Create tabs
        self.create_signin_tab()
        self.create_create_account_tab()
        self.create_security_tab()
        self.create_storage_tab()
        
        parent_layout.addWidget(self.tab_widget)
    
    def create_signin_tab(self):
        """Create the Sign In tab."""
        tab_widget = QWidget()
        layout = QVBoxLayout(tab_widget)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(16)
        
        # Sign in form
        self.signin_form = SimpleFormGroup()
        
        # Email field
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Enter your email address")
        self.email_input.setObjectName("emailInput")
        self.email_input.setAccessibleName("Email address")
        self.email_input.setAccessibleDescription("Enter your email address for sign in")
        self.email_input.setEnabled(True)
        self.email_input.setReadOnly(False)
        self.email_input.setFocusPolicy(Qt.StrongFocus)
        self.signin_form.add_row("&Email", self.email_input)
        
        # Password field
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setObjectName("passwordInput")
        self.password_input.setAccessibleName("Password")
        self.password_input.setAccessibleDescription("Enter your password for sign in")
        self.password_input.setEnabled(True)
        self.password_input.setReadOnly(False)
        self.password_input.setFocusPolicy(Qt.StrongFocus)
        self.signin_form.add_row("&Password", self.password_input)
        
        # Remember me checkbox
        self.remember_checkbox = QCheckBox("&Remember me")
        self.remember_checkbox.setObjectName("rememberCheckbox")
        self.remember_checkbox.setAccessibleName("Remember me")
        self.remember_checkbox.setAccessibleDescription("Keep me signed in on this device")
        layout.addWidget(self.signin_form)
        layout.addWidget(self.remember_checkbox)
        
        # Forgot password link
        self.forgot_link = LinkButton("Forgot your password?")
        self.forgot_link.setObjectName("forgotPasswordButton")
        self.forgot_link.apply_styling()  # Reapply styling after setting object name
        self.forgot_link.clicked.connect(self.show_forgot_password)
        layout.addWidget(self.forgot_link)
        
        layout.addStretch()
        
        self.tab_widget.addTab(tab_widget, "Sign In")
    
    def create_create_account_tab(self):
        """Create the Create Account tab."""
        tab_widget = QWidget()
        layout = QVBoxLayout(tab_widget)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(16)
        
        # Create account form
        self.create_form = SimpleFormGroup()
        
        # Full name field
        self.fullname_input = QLineEdit()
        self.fullname_input.setPlaceholderText("Enter your full name")
        self.fullname_input.setObjectName("FullNameInput")
        self.fullname_input.setAccessibleName("Full name")
        self.fullname_input.setAccessibleDescription("Enter your complete full name")
        self.fullname_input.setEnabled(True)
        self.fullname_input.setReadOnly(False)
        self.fullname_input.setFocusPolicy(Qt.StrongFocus)
        self.create_form.add_row("&Full Name", self.fullname_input)
        
        # Email field
        self.create_email_input = QLineEdit()
        self.create_email_input.setPlaceholderText("Enter your email address")
        self.create_email_input.setObjectName("CreateEmailInput")
        self.create_email_input.setAccessibleName("Email address")
        self.create_email_input.setAccessibleDescription("Enter your email address for account creation")
        self.create_email_input.setEnabled(True)
        self.create_email_input.setReadOnly(False)
        self.create_email_input.setFocusPolicy(Qt.StrongFocus)
        self.create_form.add_row("&Email", self.create_email_input)
        
        # Password field
        self.create_password_input = QLineEdit()
        self.create_password_input.setPlaceholderText("Create a password")
        self.create_password_input.setEchoMode(QLineEdit.Password)
        self.create_password_input.setObjectName("CreatePasswordInput")
        self.create_password_input.setAccessibleName("Password")
        self.create_password_input.setAccessibleDescription("Create a secure password for your account")
        self.create_password_input.setEnabled(True)
        self.create_password_input.setReadOnly(False)
        self.create_password_input.setFocusPolicy(Qt.StrongFocus)
        self.create_form.add_row("&Password", self.create_password_input)
        
        # Confirm password field
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("Confirm your password")
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        self.confirm_password_input.setObjectName("ConfirmPasswordInput")
        self.confirm_password_input.setAccessibleName("Confirm password")
        self.confirm_password_input.setAccessibleDescription("Re-enter your password to confirm")
        self.confirm_password_input.setEnabled(True)
        self.confirm_password_input.setReadOnly(False)
        self.confirm_password_input.setFocusPolicy(Qt.StrongFocus)
        self.create_form.add_row("&Confirm Password", self.confirm_password_input)
        
        # Terms checkbox
        self.terms_checkbox = QCheckBox("I &agree to the Terms of Service and Privacy Policy")
        self.terms_checkbox.setObjectName("TermsCheckbox")
        self.terms_checkbox.setAccessibleName("Terms agreement")
        self.terms_checkbox.setAccessibleDescription("Check to agree to the terms of service and privacy policy")
        
        # Connect terms checkbox to validation
        self.terms_checkbox.toggled.connect(self.validate_terms_realtime)
        
        layout.addWidget(self.create_form)
        layout.addWidget(self.terms_checkbox)
        
        layout.addStretch()
        
        self.tab_widget.addTab(tab_widget, "Create Account")
    
    def create_security_tab(self):
        """Create the Security tab."""
        tab_widget = QWidget()
        layout = QVBoxLayout(tab_widget)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(16)
        
        # Security settings panel
        security_panel = Card("Security Settings")
        security_layout = QVBoxLayout()
        
        # Two-factor authentication
        self.twofa_checkbox = QCheckBox("Enable Two-Factor Authentication")
        self.twofa_checkbox.setObjectName("TwoFACheckbox")
        security_layout.addWidget(self.twofa_checkbox)
        
        # Session timeout
        timeout_layout = QHBoxLayout()
        timeout_layout.addWidget(QLabel("Session Timeout:"))
        self.timeout_slider = QSlider(Qt.Horizontal)
        self.timeout_slider.setRange(5, 120)  # 5 to 120 minutes
        self.timeout_slider.setValue(30)
        self.timeout_slider.setObjectName("TimeoutSlider")
        self.timeout_label = QLabel("30 minutes")
        self.timeout_slider.valueChanged.connect(
            lambda v: self.timeout_label.setText(f"{v} minutes")
        )
        timeout_layout.addWidget(self.timeout_slider)
        timeout_layout.addWidget(self.timeout_label)
        security_layout.addLayout(timeout_layout)
        
        # Auto-logout
        self.auto_logout_checkbox = QCheckBox("Auto-logout on inactivity")
        self.auto_logout_checkbox.setObjectName("AutoLogoutCheckbox")
        security_layout.addWidget(self.auto_logout_checkbox)
        
        security_panel.add_layout(security_layout)
        layout.addWidget(security_panel)
        
        # Privacy settings panel
        privacy_panel = Card("Privacy Settings")
        privacy_layout = QVBoxLayout()
        
        # Data collection
        self.data_collection_checkbox = QCheckBox("Allow anonymous usage data collection")
        self.data_collection_checkbox.setObjectName("DataCollectionCheckbox")
        privacy_layout.addWidget(self.data_collection_checkbox)
        
        # Crash reports
        self.crash_reports_checkbox = QCheckBox("Send crash reports to help improve the app")
        self.crash_reports_checkbox.setObjectName("CrashReportsCheckbox")
        privacy_layout.addWidget(self.crash_reports_checkbox)
        
        privacy_panel.add_layout(privacy_layout)
        layout.addWidget(privacy_panel)
        
        layout.addStretch()
        
        self.tab_widget.addTab(tab_widget, "Security")
    
    def create_storage_tab(self):
        """Create the Storage tab."""
        tab_widget = QWidget()
        layout = QVBoxLayout(tab_widget)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(16)
        
        # Storage settings panel
        storage_panel = Card("Storage Settings")
        storage_layout = QVBoxLayout()
        
        # Data directory
        dir_layout = QHBoxLayout()
        dir_layout.addWidget(QLabel("Data Directory:"))
        self.data_dir_input = QLineEdit()
        self.data_dir_input.setPlaceholderText("Select directory for storing session data")
        self.data_dir_input.setObjectName("DataDirInput")
        self.browse_button = SecondaryButton("Browse")
        self.browse_button.clicked.connect(self.browse_data_directory)
        dir_layout.addWidget(self.data_dir_input)
        dir_layout.addWidget(self.browse_button)
        storage_layout.addLayout(dir_layout)
        
        # Storage quota
        quota_layout = QHBoxLayout()
        quota_layout.addWidget(QLabel("Storage Quota:"))
        self.quota_spinbox = QSpinBox()
        self.quota_spinbox.setRange(100, 10000)  # 100 MB to 10 GB
        self.quota_spinbox.setValue(1000)  # 1 GB default
        self.quota_spinbox.setSuffix(" MB")
        self.quota_spinbox.setObjectName("QuotaSpinBox")
        quota_layout.addWidget(self.quota_spinbox)
        quota_layout.addStretch()
        storage_layout.addLayout(quota_layout)
        
        # Auto-cleanup
        self.auto_cleanup_checkbox = QCheckBox("Automatically clean up old session files")
        self.auto_cleanup_checkbox.setObjectName("AutoCleanupCheckbox")
        storage_layout.addWidget(self.auto_cleanup_checkbox)
        
        storage_panel.add_layout(storage_layout)
        layout.addWidget(storage_panel)
        
        # Cloud sync panel
        cloud_panel = Card("Cloud Synchronization")
        cloud_layout = QVBoxLayout()
        
        # Cloud sync checkbox
        self.cloud_sync_checkbox = QCheckBox("Enable cloud synchronization")
        self.cloud_sync_checkbox.setObjectName("CloudSyncCheckbox")
        cloud_layout.addWidget(self.cloud_sync_checkbox)
        
        # Sync frequency
        sync_layout = QHBoxLayout()
        sync_layout.addWidget(QLabel("Sync Frequency:"))
        self.sync_frequency_combo = QComboBox()
        self.sync_frequency_combo.addItems(["Manual", "Every 5 minutes", "Every 15 minutes", "Every hour"])
        self.sync_frequency_combo.setObjectName("SyncFrequencyCombo")
        sync_layout.addWidget(self.sync_frequency_combo)
        sync_layout.addStretch()
        cloud_layout.addLayout(sync_layout)
        
        cloud_panel.add_layout(cloud_layout)
        layout.addWidget(cloud_panel)
        
        layout.addStretch()
        
        self.tab_widget.addTab(tab_widget, "Storage")
    
    def create_footer(self, parent_layout):
        """Create the dialog footer with buttons."""
        # Button container
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 0, 0, 0)
        button_layout.setSpacing(16)
        
        # Create buttons
        self.cancel_button = SecondaryButton("Cancel")
        self.cancel_button.setObjectName("cancelButton")
        self.cancel_button.clicked.connect(self.cancel_dialog)
        
        self.submit_button = PrimaryButton("Sign In")
        self.submit_button.setObjectName("loginButton")
        self.submit_button.clicked.connect(self.submit_form)
        
        # Platform-aware button ordering
        if self.is_macos:
            # macOS: Cancel on left, Submit on right
            button_layout.addWidget(self.cancel_button)
            button_layout.addStretch()
            button_layout.addWidget(self.submit_button)
        else:
            # Windows/Linux: Submit on left, Cancel on right
            button_layout.addWidget(self.submit_button)
            button_layout.addStretch()
            button_layout.addWidget(self.cancel_button)
        
        parent_layout.addWidget(button_container)
    
    def setup_connections(self):
        """Setup signal connections and validation."""
        # Connect input changes to clear errors and provide real-time feedback
        self.email_input.textChanged.connect(lambda: self.clear_field_error("email"))
        self.password_input.textChanged.connect(lambda: self.clear_field_error("password"))
        self.create_email_input.textChanged.connect(lambda: self.clear_field_error("create_email"))
        self.create_password_input.textChanged.connect(lambda: self.clear_field_error("create_password"))
        self.confirm_password_input.textChanged.connect(lambda: self.clear_field_error("confirm_password"))
        self.fullname_input.textChanged.connect(lambda: self.clear_field_error("fullname"))
        
        # Add real-time validation for Create Account tab
        self.create_email_input.textChanged.connect(self.validate_create_email_realtime)
        self.create_password_input.textChanged.connect(self.validate_create_password_realtime)
        self.confirm_password_input.textChanged.connect(self.validate_confirm_password_realtime)
        self.fullname_input.textChanged.connect(self.validate_fullname_realtime)
        
        # Connect Enter key to submit
        self.email_input.returnPressed.connect(self.submit_form)
        self.password_input.returnPressed.connect(self.submit_form)
        self.create_email_input.returnPressed.connect(self.submit_form)
        self.create_password_input.returnPressed.connect(self.submit_form)
        self.confirm_password_input.returnPressed.connect(self.submit_form)
        self.fullname_input.returnPressed.connect(self.submit_form)
        
        # Connect tab changes
        self.tab_widget.currentChanged.connect(self.on_tab_changed)
        
        # Connect terms checkbox
        self.terms_checkbox.toggled.connect(self.validate_form)
    
    def validate_field(self, field_name: str) -> bool:
        """Validate a specific field and update UI."""
        try:
            if field_name == "email":
                self.validate_email(self.email_input.text())
            elif field_name == "password":
                self.validate_password(self.password_input.text())
            elif field_name == "create_email":
                self.validate_email(self.create_email_input.text())
            elif field_name == "create_password":
                self.validate_password(self.create_password_input.text())
            elif field_name == "confirm_password":
                self.validate_confirm_password()
            elif field_name == "fullname":
                self.validate_fullname(self.fullname_input.text())
            
            # Clear error state
            self.clear_field_error(field_name)
            return True
            
        except ValidationError as e:
            self.show_field_error(field_name, str(e))
            return False
    
    def validate_email(self, email: str, allow_empty: bool = False) -> None:
        """Validate email format."""
        if not email and not allow_empty:
            raise ValidationError("Email is required")
        
        if email:  # Only validate format if email is not empty
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, email):
                raise ValidationError("Please enter a valid email address")
    
    def validate_password(self, password: str, allow_empty: bool = False) -> None:
        """Validate password strength."""
        if not password and not allow_empty:
            raise ValidationError("Password is required")
        
        if password:  # Only validate strength if password is not empty
            if len(password) < 8:
                raise ValidationError("Password must be at least 8 characters long")
            
            if not re.search(r'[A-Z]', password):
                raise ValidationError("Password must contain at least one uppercase letter")
            
            if not re.search(r'[a-z]', password):
                raise ValidationError("Password must contain at least one lowercase letter")
            
            if not re.search(r'\d', password):
                raise ValidationError("Password must contain at least one number")
    
    def validate_confirm_password(self, allow_empty: bool = False) -> None:
        """Validate password confirmation."""
        password = self.create_password_input.text()
        confirm = self.confirm_password_input.text()
        
        if not confirm and not allow_empty:
            raise ValidationError("Please confirm your password")
        
        if password and confirm and password != confirm:
            raise ValidationError("Passwords do not match")
    
    def validate_fullname(self, fullname: str, allow_empty: bool = False) -> None:
        """Validate full name."""
        if not fullname and not allow_empty:
            raise ValidationError("Full name is required")
        
        if fullname and len(fullname.strip()) < 2:
            raise ValidationError("Full name must be at least 2 characters long")
    
    def validate_form(self) -> bool:
        """Validate the entire form based on current tab."""
        current_tab = self.tab_widget.currentIndex()
        
        if current_tab == 0:  # Sign In
            return (self.validate_field("email") and 
                   self.validate_field("password"))
        elif current_tab == 1:  # Create Account
            # Validate each field individually and show errors
            fullname_valid = self.validate_field("fullname")
            email_valid = self.validate_field("create_email")
            password_valid = self.validate_field("create_password")
            confirm_valid = self.validate_field("confirm_password")
            terms_checked = self.terms_checkbox.isChecked()
            
            # Show error if terms not checked
            if not terms_checked:
                self.show_error_message(
                    "Terms Not Accepted", 
                    "You must agree to the Terms of Service and Privacy Policy to create an account.\n\n"
                    "Please check the agreement checkbox and try again."
                )
                return False
            
            return (fullname_valid and email_valid and password_valid and confirm_valid)
        
        return True
    
    def show_field_error(self, field_name: str, error_message: str):
        """Show error message for a field."""
        self.validation_errors[field_name] = error_message
        
        # Find the input widget
        input_widget = None
        if field_name == "email":
            input_widget = self.email_input
        elif field_name == "password":
            input_widget = self.password_input
        elif field_name == "create_email":
            input_widget = self.create_email_input
        elif field_name == "create_password":
            input_widget = self.create_password_input
        elif field_name == "confirm_password":
            input_widget = self.confirm_password_input
        elif field_name == "fullname":
            input_widget = self.fullname_input
        
        if input_widget:
            # Apply error styling
            input_widget.setStyleSheet("""
                QLineEdit {
                    border: 2px solid #dc3545;
                    background-color: #f8d7da;
                }
            """)
            
            # Set tooltip with error message
            input_widget.setToolTip(error_message)
    
    def clear_field_error(self, field_name: str):
        """Clear error state for a field."""
        if field_name in self.validation_errors:
            del self.validation_errors[field_name]
        
        # Find the input widget
        input_widget = None
        if field_name == "email":
            input_widget = self.email_input
        elif field_name == "password":
            input_widget = self.password_input
        elif field_name == "create_email":
            input_widget = self.create_email_input
        elif field_name == "create_password":
            input_widget = self.create_password_input
        elif field_name == "confirm_password":
            input_widget = self.confirm_password_input
        elif field_name == "fullname":
            input_widget = self.fullname_input
        
        if input_widget:
            # Clear error styling
            input_widget.setStyleSheet("")
            input_widget.setToolTip("")
    
    def clear_all_field_errors(self):
        """Clear error styling for all fields."""
        fields = ["email", "password", "confirm_password", "fullname", "create_email", "create_password"]
        for field in fields:
            self.clear_field_error(field)
    
    def on_tab_changed(self, index: int):
        """Handle tab changes."""
        # Update submit button text based on tab
        if index == 0:  # Sign In
            self.submit_button.setText("Sign In")
        elif index == 1:  # Create Account
            self.submit_button.setText("Create Account")
        else:  # Security/Storage
            self.submit_button.setText("Save Settings")
        
        # Clear any existing field errors when switching tabs
        self.clear_all_field_errors()
    
    def submit_form(self):
        """Submit the form based on current tab."""
        if not self.validate_form():
            return
        
        current_tab = self.tab_widget.currentIndex()
        
        if current_tab == 0:  # Sign In
            self.handle_sign_in()
        elif current_tab == 1:  # Create Account
            self.handle_create_account()
        else:  # Security/Storage
            self.save_settings()
            QMessageBox.information(self, "Settings Saved", "Your settings have been saved successfully.")
    
    def handle_sign_in(self):
        """Handle sign in form submission."""
        email = self.email_input.text()
        password = self.password_input.text()
        
        # Simulate authentication process
        try:
            # Basic validation
            if not email or not password:
                self.show_error_message("Sign In Error", "Please enter both email and password.")
                return
            
            # Simulate authentication delay
            QApplication.setOverrideCursor(Qt.WaitCursor)
            QTimer.singleShot(1000, lambda: self.process_sign_in_result(email, password))
            
        except Exception as e:
            QApplication.restoreOverrideCursor()
            self.show_error_message("Sign In Error", f"An unexpected error occurred: {str(e)}")
    
    def process_sign_in_result(self, email, password):
        """Process the sign in result after simulated delay."""
        QApplication.restoreOverrideCursor()
        
        # Simulate different authentication scenarios
        if email.lower() == "demo@example.com" and password == "demo123":
            # Successful authentication
                self.save_settings()
                self.authenticated.emit(email)
                self.accept()
        elif email.lower() == "locked@example.com":
            # Account locked scenario
            self.show_error_message(
                "Account Locked", 
                "Your account has been temporarily locked due to multiple failed login attempts.\n\n"
                "Please contact support or try again later.",
                QMessageBox.Warning
            )
        elif email.lower() == "expired@example.com":
            # Password expired scenario
            self.show_error_message(
                "Password Expired", 
                "Your password has expired. Please reset your password to continue.\n\n"
                "Click 'Forgot Password' to reset your password.",
                QMessageBox.Warning
            )
        elif "@" not in email:
            # Invalid email format
            self.show_error_message(
                "Invalid Email", 
                "Please enter a valid email address.\n\n"
                "Example: user@example.com"
            )
        elif len(password) < 6:
            # Password too short
            self.show_error_message(
                "Invalid Password", 
                "Password is too short. Please enter a password with at least 6 characters."
            )
        else:
            # Invalid credentials
            self.show_error_message(
                "Invalid Credentials", 
                "The email or password you entered is incorrect.\n\n"
                "Please check your credentials and try again.\n"
                "If you've forgotten your password, click 'Forgot Password'."
            )
    
    def handle_create_account(self):
        """Handle create account form submission."""
        fullname = self.fullname_input.text()
        email = self.create_email_input.text()
        password = self.create_password_input.text()
        confirm_password = self.confirm_password_input.text()
        
        try:
            # Basic validation
            if not all([fullname, email, password, confirm_password]):
                self.show_error_message("Missing Information", "Please fill in all required fields.")
                return
            
            if not self.terms_checkbox.isChecked():
                self.show_error_message(
                    "Terms Not Accepted", 
                    "You must agree to the Terms of Service and Privacy Policy to create an account.\n\n"
                    "Please check the agreement checkbox and try again."
                )
                return
            
            # Simulate account creation process
            QApplication.setOverrideCursor(Qt.WaitCursor)
            QTimer.singleShot(1500, lambda: self.process_create_account_result(fullname, email, password))
            
        except Exception as e:
            QApplication.restoreOverrideCursor()
            self.show_error_message("Account Creation Error", f"An unexpected error occurred: {str(e)}")
    
    def process_create_account_result(self, fullname, email, password):
        """Process the create account result after simulated delay."""
        QApplication.restoreOverrideCursor()
        
        # Simulate different account creation scenarios
        if email.lower() == "existing@example.com":
            # Email already exists
            self.show_error_message(
                "Email Already Exists", 
                "An account with this email address already exists.\n\n"
                "Please use a different email address or try signing in instead.",
                QMessageBox.Warning
            )
        elif email.lower() == "invalid@test":
            # Invalid email format
            self.show_error_message(
                "Invalid Email Format", 
                "Please enter a valid email address.\n\n"
                "Example: user@example.com"
            )
        elif len(password) < 8:
            # Password too weak
            self.show_error_message(
                "Password Too Weak", 
                "Your password must be at least 8 characters long and contain:\n"
                "• At least one uppercase letter\n"
                "• At least one lowercase letter\n"
                "• At least one number\n\n"
                "Please choose a stronger password."
            )
        elif password != self.confirm_password_input.text():
            # Passwords don't match
            self.show_error_message(
                "Passwords Don't Match", 
                "The passwords you entered do not match.\n\n"
                "Please make sure both password fields contain the same password."
            )
        elif len(fullname.strip()) < 2:
            # Name too short
            self.show_error_message(
                "Invalid Name", 
                "Please enter your full name (at least 2 characters)."
            )
        else:
            # Successful account creation
            self.show_success_message(
                "Account Created Successfully", 
                f"Welcome {fullname}!\n\n"
                "Your account has been created successfully. You can now sign in with your credentials."
            )
            self.save_settings()
            self.authenticated.emit(email)
            self.accept()
        
    def show_error_message(self, title, message, icon=QMessageBox.Critical):
        """Show an error message dialog."""
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setIcon(icon)
        msg_box.setStandardButtons(QMessageBox.Ok)
        
        # Apply custom styling
        msg_box.setStyleSheet("""
            QMessageBox {
                background-color: rgb(253, 246, 227);
                color: rgb(7, 54, 66);
            }
            QMessageBox QPushButton {
                background-color: rgb(42, 161, 152);
                color: rgb(255, 255, 255);
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                min-width: 80px;
            }
            QMessageBox QPushButton:hover {
                background-color: rgb(38, 139, 210);
            }
        """)
        
        msg_box.exec_()
    
    def show_success_message(self, title, message):
        """Show a success message dialog."""
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setIcon(QMessageBox.Information)
        msg_box.setStandardButtons(QMessageBox.Ok)
        
        # Apply custom styling
        msg_box.setStyleSheet("""
            QMessageBox {
                background-color: rgb(253, 246, 227);
                color: rgb(7, 54, 66);
            }
            QMessageBox QPushButton {
                background-color: rgb(42, 161, 152);
                color: rgb(255, 255, 255);
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                min-width: 80px;
            }
            QMessageBox QPushButton:hover {
                background-color: rgb(38, 139, 210);
            }
        """)
        
        msg_box.exec_()
    
    def cancel_dialog(self):
        """Cancel the dialog."""
        self.cancelled.emit()
        self.reject()
    
    def show_forgot_password(self):
        """Show forgot password dialog."""
        # Create a custom dialog for password reset
        dialog = QDialog(self)
        dialog.setWindowTitle("Reset Password")
        dialog.setModal(True)
        dialog.setMinimumSize(400, 250)
        
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Header
        header = QLabel("Reset Your Password")
        header.setObjectName("DialogHeader")
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("""
            QLabel#DialogHeader {
                color: rgb(211, 54, 130);
                font-size: 18px;
                font-weight: bold;
                margin-bottom: 10px;
            }
        """)
        layout.addWidget(header)
        
        # Description
        description = QLabel(
            "Enter your email address and we'll send you a link to reset your password."
        )
        description.setObjectName("DialogDescription")
        description.setAlignment(Qt.AlignCenter)
        description.setWordWrap(True)
        description.setStyleSheet("""
            QLabel#DialogDescription {
                color: rgb(88, 110, 117);
                font-size: 12px;
                margin-bottom: 15px;
            }
        """)
        layout.addWidget(description)
        
        # Email input
        email_layout = QHBoxLayout()
        email_layout.addWidget(QLabel("Email:"))
        email_input = QLineEdit()
        email_input.setPlaceholderText("Enter your email address")
        email_input.setObjectName("ResetEmailInput")
        email_input.setStyleSheet("""
            QLineEdit {
                padding: 8px 12px;
                border: 2px solid rgb(131, 148, 150);
                border-radius: 6px;
                background-color: rgb(253, 246, 227);
                color: rgb(7, 54, 66);
            }
            QLineEdit:focus {
                border-color: rgb(211, 54, 130);
            }
        """)
        email_layout.addWidget(email_input)
        layout.addLayout(email_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("CancelButton")
        cancel_btn.clicked.connect(dialog.reject)
        
        reset_btn = QPushButton("Send Reset Link")
        reset_btn.setObjectName("ResetButton")
        reset_btn.clicked.connect(lambda: self.handle_password_reset(email_input.text(), dialog))
        
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(reset_btn)
        layout.addLayout(button_layout)
        
        # Apply button styling
        cancel_btn.setStyleSheet("""
            QPushButton#CancelButton {
                background-color: rgb(147, 161, 161);
                color: rgb(255, 255, 255);
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                min-width: 80px;
            }
            QPushButton#CancelButton:hover {
                background-color: rgb(88, 110, 117);
            }
        """)
        
        reset_btn.setStyleSheet("""
            QPushButton#ResetButton {
                background-color: rgb(42, 161, 152);
                color: rgb(255, 255, 255);
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                min-width: 120px;
            }
            QPushButton#ResetButton:hover {
                background-color: rgb(38, 139, 210);
            }
        """)
        
        # Apply dialog styling
        dialog.setStyleSheet("""
            QDialog {
                background-color: rgb(253, 246, 227);
                color: rgb(7, 54, 66);
            }
        """)
        
        dialog.exec_()
    
    def handle_password_reset(self, email, dialog):
        """Handle password reset request."""
        if not email or "@" not in email:
            self.show_error_message("Invalid Email", "Please enter a valid email address.")
            return
        
        # Simulate password reset process
        QApplication.setOverrideCursor(Qt.WaitCursor)
        QTimer.singleShot(2000, lambda: self.process_password_reset_result(email, dialog))
    
    def process_password_reset_result(self, email, dialog):
        """Process password reset result."""
        QApplication.restoreOverrideCursor()
        
        if email.lower() == "nonexistent@example.com":
            self.show_error_message(
                "Email Not Found", 
                "No account found with this email address.\n\n"
                "Please check your email address and try again."
            )
        else:
            dialog.accept()
            self.show_success_message(
                "Reset Link Sent", 
                f"A password reset link has been sent to {email}.\n\n"
                "Please check your email and follow the instructions to reset your password.\n"
                "The link will expire in 24 hours."
        )
    
    def browse_data_directory(self):
        """Browse for data directory."""
        directory = QFileDialog.getExistingDirectory(
            self, 
            "Select Data Directory",
            self.data_dir_input.text() or os.path.expanduser("~")
        )
        
        if directory:
            self.data_dir_input.setText(directory)
    
    def save_settings(self):
        """Save settings to QSettings."""
        # Save form data
        self.settings.setValue("email", self.email_input.text())
        self.settings.setValue("remember_me", self.remember_checkbox.isChecked())
        
        # Save security settings
        self.settings.setValue("twofa_enabled", self.twofa_checkbox.isChecked())
        self.settings.setValue("session_timeout", self.timeout_slider.value())
        self.settings.setValue("auto_logout", self.auto_logout_checkbox.isChecked())
        
        # Save privacy settings
        self.settings.setValue("data_collection", self.data_collection_checkbox.isChecked())
        self.settings.setValue("crash_reports", self.crash_reports_checkbox.isChecked())
        
        # Save storage settings
        self.settings.setValue("data_directory", self.data_dir_input.text())
        self.settings.setValue("storage_quota", self.quota_spinbox.value())
        self.settings.setValue("auto_cleanup", self.auto_cleanup_checkbox.isChecked())
        self.settings.setValue("cloud_sync", self.cloud_sync_checkbox.isChecked())
        self.settings.setValue("sync_frequency", self.sync_frequency_combo.currentText())
    
    def load_settings(self):
        """Load settings from QSettings."""
        # Load form data - keep email field empty for fresh start
        # self.email_input.setText(self.settings.value("email", ""))  # Commented out to keep email field empty
        self.remember_checkbox.setChecked(self.settings.value("remember_me", False, type=bool))
        
        # Load security settings
        self.twofa_checkbox.setChecked(self.settings.value("twofa_enabled", False, type=bool))
        self.timeout_slider.setValue(self.settings.value("session_timeout", 30, type=int))
        self.auto_logout_checkbox.setChecked(self.settings.value("auto_logout", False, type=bool))
        
        # Load privacy settings
        self.data_collection_checkbox.setChecked(self.settings.value("data_collection", True, type=bool))
        self.crash_reports_checkbox.setChecked(self.settings.value("crash_reports", True, type=bool))
        
        # Load storage settings
        self.data_dir_input.setText(self.settings.value("data_directory", ""))
        self.quota_spinbox.setValue(self.settings.value("storage_quota", 1000, type=int))
        self.auto_cleanup_checkbox.setChecked(self.settings.value("auto_cleanup", True, type=bool))
        self.cloud_sync_checkbox.setChecked(self.settings.value("cloud_sync", False, type=bool))
        
        # Load sync frequency
        sync_freq = self.settings.value("sync_frequency", "Every 15 minutes")
        index = self.sync_frequency_combo.findText(sync_freq)
        if index >= 0:
            self.sync_frequency_combo.setCurrentIndex(index)
    
    def apply_theme(self):
        """Apply Rose Solarized theme to the dialog."""
        # The theme is already applied globally in main.py
        # Here we just need to apply CSS classes to specific widgets
        
        # Apply panel styling to cards and panels
        for panel in self.findChildren(Panel):
            apply_panel_style(panel)
        
        # Apply button styling
        for button in self.findChildren(QPushButton):
            if isinstance(button, PrimaryButton):
                apply_primary_button_style(button)
            elif isinstance(button, SecondaryButton):
                apply_ghost_button_style(button)
            elif "Sign In" in button.text() or "Create Account" in button.text():
                apply_primary_button_style(button)
            elif "Cancel" in button.text():
                apply_ghost_button_style(button)
    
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
    
    def validate_create_email_realtime(self):
        """Real-time validation for create email field."""
        email = self.create_email_input.text()
        if email and "@" not in email:
            self.show_field_error("create_email", "Please enter a valid email address")
        else:
            self.clear_field_error("create_email")
    
    def validate_create_password_realtime(self):
        """Real-time validation for create password field."""
        password = self.create_password_input.text()
        if password:
            if len(password) < 8:
                self.show_field_error("create_password", "Password must be at least 8 characters")
            elif not re.search(r'[A-Z]', password):
                self.show_field_error("create_password", "Password must contain an uppercase letter")
            elif not re.search(r'[a-z]', password):
                self.show_field_error("create_password", "Password must contain a lowercase letter")
            elif not re.search(r'\d', password):
                self.show_field_error("create_password", "Password must contain a number")
            else:
                self.clear_field_error("create_password")
                # Also validate confirm password if it has content
                if self.confirm_password_input.text():
                    self.validate_confirm_password_realtime()
    
    def validate_confirm_password_realtime(self):
        """Real-time validation for confirm password field."""
        password = self.create_password_input.text()
        confirm = self.confirm_password_input.text()
        if confirm and password != confirm:
            self.show_field_error("confirm_password", "Passwords do not match")
        else:
            self.clear_field_error("confirm_password")
    
    def validate_fullname_realtime(self):
        """Real-time validation for full name field."""
        fullname = self.fullname_input.text()
        if fullname and len(fullname.strip()) < 2:
            self.show_field_error("fullname", "Name must be at least 2 characters")
        else:
            self.clear_field_error("fullname")
    
    def validate_terms_realtime(self):
        """Real-time validation for terms checkbox."""
        if not self.terms_checkbox.isChecked():
            # Apply error styling to checkbox
            self.terms_checkbox.setStyleSheet("""
                QCheckBox {
                    color: rgb(220, 53, 69);
                    font-weight: bold;
                }
                QCheckBox::indicator {
                    border: 2px solid rgb(220, 53, 69);
                }
            """)
        else:
            # Clear error styling
            self.terms_checkbox.setStyleSheet("")
    
    def ensure_input_fields_work(self):
        """Ensure all input fields are properly configured for input."""
        input_fields = [
            self.email_input,
            self.password_input,
            self.fullname_input,
            self.create_email_input,
            self.create_password_input,
            self.confirm_password_input
        ]
        
        for field in input_fields:
            if field:
                field.setEnabled(True)
                field.setReadOnly(False)
                field.setFocusPolicy(Qt.StrongFocus)
                # Clear any existing stylesheet that might interfere
                field.setStyleSheet("")
                # Ensure the field can receive focus
                field.setAttribute(Qt.WA_InputMethodEnabled, True)
    
    def clear_email_field(self):
        """Clear the email input field to ensure it's empty and ready for input."""
        if hasattr(self, 'email_input'):
            self.email_input.clear()
            self.email_input.setPlaceholderText("Enter your email address")
    
    def showEvent(self, event):
        """Handle dialog show event."""
        super().showEvent(event)
        # Ensure input fields work when dialog is shown
        QTimer.singleShot(100, self.ensure_input_fields_work)
        # Clear email field to ensure it's empty and ready for input
        QTimer.singleShot(150, self.clear_email_field)
    
    def keyPressEvent(self, event):
        """Handle key press events."""
        if event.key() == Qt.Key_Escape:
            self.cancel_dialog()
        else:
            super().keyPressEvent(event)


def main():
    """Demo function to test the authentication dialog."""
    app = QApplication(sys.argv)
    
    # Apply theme
    apply_theme_to_app(app)
    
    # Create dialog
    dialog = AuthDialog()
    
    # Connect signals
    dialog.authenticated.connect(lambda email: print(f"Authenticated: {email}"))
    dialog.demoRequested.connect(lambda: print("Demo requested"))
    dialog.cancelled.connect(lambda: print("Cancelled"))
    
    # Show dialog
    result = dialog.exec_()
    
    if result == QDialog.Accepted:
        print("Dialog accepted")
    else:
        print("Dialog rejected")
    
    return result


if __name__ == "__main__":
    main()
