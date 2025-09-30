"""
Primitive Components Demo

This demo showcases all the primitive components in the new UI system.
It demonstrates their usage, styling, and accessibility features.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                             QWidget, QScrollArea, QLineEdit, QComboBox, QCheckBox, 
                             QRadioButton, QSlider, QSpinBox, QTextEdit, QLabel,
                             QButtonGroup, QMessageBox)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon

# Import primitive components
from .header import Header, PageHeader, SectionHeader, CardHeader
from .form_group import FormGroup, SimpleFormGroup, GroupedFormGroup
from .toolbar import Toolbar, PageToolbar, SectionToolbar
from .panel import Panel, Card, ScrollablePanel, OutlinedPanel, FilledPanel
from .buttons import (PrimaryButton, SecondaryButton, LinkButton, 
                     DangerButton, SuccessButton)

# Import design system
from newui.theme_tokens import get_theme_tokens
from newui.theme_tokens import apply_theme_to_app


class PrimitiveDemo(QMainWindow):
    """Demo window showcasing all primitive components."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Primitive Components Demo")
        self.setGeometry(100, 100, 1000, 700)
        
        # Get design tokens
        self.tokens = get_theme_tokens()
        
        # Initialize UI
        self.init_ui()
        
        # Apply theme
        self.apply_theme()
    
    def init_ui(self):
        """Initialize the demo UI."""
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)
        
        # Create scroll area for content
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        # Create scroll content
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(30)
        
        # Add demo sections
        self.create_header_demo(scroll_layout)
        self.create_button_demo(scroll_layout)
        self.create_form_demo(scroll_layout)
        self.create_toolbar_demo(scroll_layout)
        self.create_panel_demo(scroll_layout)
        
        # Set scroll content
        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area)
    
    def create_header_demo(self, parent_layout):
        """Create header component demo."""
        # Section title
        section_title = SectionHeader("Headers", "Different header sizes and styles")
        parent_layout.addWidget(section_title)
        
        # Header examples
        headers_container = QWidget()
        headers_layout = QVBoxLayout(headers_container)
        headers_layout.setSpacing(15)
        
        # Page header
        page_header = PageHeader("Voice Analysis Tool", "Comprehensive voice therapy and analysis platform")
        headers_layout.addWidget(page_header)
        
        # Section header
        section_header = SectionHeader("Session Management", "Manage patient sessions and recordings")
        headers_layout.addWidget(section_header)
        
        # Card header
        card_header = CardHeader("Patient Information", "John Doe - Session 1")
        headers_layout.addWidget(card_header)
        
        # Small header
        small_header = Header("Quick Actions", "Common tasks and shortcuts", size="small")
        headers_layout.addWidget(small_header)
        
        parent_layout.addWidget(headers_container)
    
    def create_button_demo(self, parent_layout):
        """Create button component demo."""
        # Section title
        section_title = SectionHeader("Buttons", "Different button types and sizes")
        parent_layout.addWidget(section_title)
        
        # Button examples container
        buttons_container = QWidget()
        buttons_layout = QVBoxLayout(buttons_container)
        buttons_layout.setSpacing(20)
        
        # Button types
        types_layout = QHBoxLayout()
        types_layout.setSpacing(10)
        
        # Primary buttons
        primary_btn = PrimaryButton("Primary Action")
        primary_btn.clicked.connect(lambda: self.show_message("Primary button clicked"))
        types_layout.addWidget(primary_btn)
        
        # Secondary buttons
        secondary_btn = SecondaryButton("Secondary Action")
        secondary_btn.clicked.connect(lambda: self.show_message("Secondary button clicked"))
        types_layout.addWidget(secondary_btn)
        
        # Link buttons
        link_btn = LinkButton("Link Action")
        link_btn.clicked.connect(lambda: self.show_message("Link button clicked"))
        types_layout.addWidget(link_btn)
        
        # Danger buttons
        danger_btn = DangerButton("Delete")
        danger_btn.clicked.connect(lambda: self.show_message("Danger button clicked"))
        types_layout.addWidget(danger_btn)
        
        # Success buttons
        success_btn = SuccessButton("Confirm")
        success_btn.clicked.connect(lambda: self.show_message("Success button clicked"))
        types_layout.addWidget(success_btn)
        
        types_layout.addStretch()
        buttons_layout.addLayout(types_layout)
        
        # Button sizes
        sizes_layout = QHBoxLayout()
        sizes_layout.setSpacing(10)
        
        small_btn = PrimaryButton("Small", size="small")
        medium_btn = PrimaryButton("Medium", size="medium")
        large_btn = PrimaryButton("Large", size="large")
        
        sizes_layout.addWidget(small_btn)
        sizes_layout.addWidget(medium_btn)
        sizes_layout.addWidget(large_btn)
        sizes_layout.addStretch()
        
        buttons_layout.addLayout(sizes_layout)
        
        # Loading state demo
        loading_layout = QHBoxLayout()
        loading_layout.setSpacing(10)
        
        loading_btn = PrimaryButton("Loading Demo")
        loading_btn.clicked.connect(lambda: self.demo_loading(loading_btn))
        loading_layout.addWidget(loading_btn)
        
        loading_layout.addStretch()
        buttons_layout.addLayout(loading_layout)
        
        parent_layout.addWidget(buttons_container)
    
    def create_form_demo(self, parent_layout):
        """Create form component demo."""
        # Section title
        section_title = SectionHeader("Forms", "Form layouts with different field types")
        parent_layout.addWidget(section_title)
        
        # Form examples container
        forms_container = QWidget()
        forms_layout = QHBoxLayout(forms_container)
        forms_layout.setSpacing(20)
        
        # Simple form
        simple_form = SimpleFormGroup()
        simple_form.add_row("Name", QLineEdit())
        simple_form.add_row("Email", QLineEdit())
        simple_form.add_row("Age", QSpinBox())
        simple_form.add_row("Country", QComboBox())
        simple_form.get_field("Country").addItems(["USA", "Canada", "UK", "Australia"])
        
        forms_layout.addWidget(simple_form)
        
        # Grouped form
        grouped_form = GroupedFormGroup("Patient Information")
        grouped_form.add_row("Patient ID", QLineEdit())
        grouped_form.add_row("Date of Birth", QLineEdit())
        grouped_form.add_row("Gender", QComboBox())
        grouped_form.get_field("Gender").addItems(["Male", "Female", "Other"])
        grouped_form.add_row("Notes", QTextEdit())
        
        forms_layout.addWidget(grouped_form)
        
        parent_layout.addWidget(forms_container)
    
    def create_toolbar_demo(self, parent_layout):
        """Create toolbar component demo."""
        # Section title
        section_title = SectionHeader("Toolbars", "Action bars with left and right sections")
        parent_layout.addWidget(section_title)
        
        # Toolbar examples container
        toolbars_container = QWidget()
        toolbars_layout = QVBoxLayout(toolbars_container)
        toolbars_layout.setSpacing(15)
        
        # Page toolbar
        page_toolbar = PageToolbar("Voice Analysis Session")
        page_toolbar.add_left_action(PrimaryButton("← Back", size="small"), "back")
        page_toolbar.add_left_action(SecondaryButton("Menu", size="small"), "menu")
        page_toolbar.add_right_action(PrimaryButton("Save Session"), "save")
        page_toolbar.add_right_action(SecondaryButton("Export"), "export")
        page_toolbar.add_right_action(LinkButton("Help"), "help")
        
        toolbars_layout.addWidget(page_toolbar)
        
        # Section toolbar
        section_toolbar = SectionToolbar("Recording Controls")
        section_toolbar.add_left_action(PrimaryButton("🎤 Record"), "record")
        section_toolbar.add_left_action(SecondaryButton("⏸️ Pause"), "pause")
        section_toolbar.add_left_action(SecondaryButton("⏹️ Stop"), "stop")
        section_toolbar.add_right_action(SecondaryButton("▶️ Play"), "play")
        section_toolbar.add_right_action(LinkButton("Settings"), "settings")
        
        toolbars_layout.addWidget(section_toolbar)
        
        parent_layout.addWidget(toolbars_container)
    
    def create_panel_demo(self, parent_layout):
        """Create panel component demo."""
        # Section title
        section_title = SectionHeader("Panels", "Different panel styles and layouts")
        parent_layout.addWidget(section_title)
        
        # Panel examples container
        panels_container = QWidget()
        panels_layout = QHBoxLayout(panels_container)
        panels_layout.setSpacing(20)
        
        # Card panel
        card = Card("Patient Summary")
        card.add_widget(QLabel("Name: John Doe"))
        card.add_widget(QLabel("Age: 45"))
        card.add_widget(QLabel("Last Session: Dec 15, 2024"))
        card.add_widget(PrimaryButton("View Details", size="small"))
        panels_layout.addWidget(card)
        
        # Outlined panel
        outlined = OutlinedPanel("Session Notes")
        outlined.add_widget(QLabel("Session went well. Patient showed improvement in pitch range."))
        outlined.add_widget(QLabel("Next session scheduled for next week."))
        panels_layout.addWidget(outlined)
        
        # Filled panel
        filled = FilledPanel("Quick Actions")
        filled.add_widget(PrimaryButton("New Session", size="small"))
        filled.add_widget(SecondaryButton("Load Session", size="small"))
        filled.add_widget(LinkButton("View History", size="small"))
        panels_layout.addWidget(filled)
        
        parent_layout.addWidget(panels_container)
    
    def apply_theme(self):
        """Apply theme to the demo."""
        app = QApplication.instance()
        if app:
            apply_theme_to_app(app)
    
    def show_message(self, message: str):
        """Show a message box with the given message."""
        QMessageBox.information(self, "Button Clicked", message)
    
    def demo_loading(self, button: PrimaryButton):
        """Demo loading state for a button."""
        button.set_loading(True, "Processing...")
        
        # Simulate loading with a timer
        QTimer.singleShot(2000, lambda: button.set_loading(False))


def main():
    """Main function to run the demo."""
    app = QApplication(sys.argv)
    
    # Apply theme
    apply_theme_to_app(app)
    
    # Create and show demo
    demo = PrimitiveDemo()
    demo.show()
    
    # Run application
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
