#!/usr/bin/env python3
"""
CollapsibleSection Widget for PyQt5

A reusable, accessible collapsible panel widget with smooth animations.
Features:
- Smooth expand/collapse animations
- Keyboard navigation support
- Full accessibility support
- Dark-mode safe styling
- Customizable content area

Author: Voice Analysis Tool
Version: 1.0.0
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QToolButton, 
    QScrollArea, QFrame, QLabel, QPushButton, QLineEdit,
    QTextEdit, QApplication, QSizePolicy
)
from PyQt5.QtCore import (
    Qt, QPropertyAnimation, QEasingCurve, pyqtSignal, 
    QRect, QTimer, QSize
)
from PyQt5.QtGui import QPalette, QFont


class CollapsibleSection(QWidget):
    """
    A collapsible section widget with smooth animations and accessibility support.
    
    API:
        - CollapsibleSection(title: str, start_open: bool = True, parent=None)
        - setContent(widget: QWidget) -> None
        - isOpen() -> bool
        - setOpen(open: bool) -> None
        - toggled(bool) -> signal emitted when section is toggled
    """
    
    toggled = pyqtSignal(bool)
    
    def __init__(self, title: str, start_open: bool = True, parent=None):
        super().__init__(parent)
        
        self._is_open = start_open
        self._content_widget = None
        self._animation_duration = 150
        
        self._setup_ui(title)
        self._setup_animations()
        self._setup_accessibility(title)
        self._setup_keyboard_navigation()
        
        # Set initial state
        self.setOpen(start_open)
        
        # Ensure content area visibility matches initial state
        self._update_content_visibility()
        
        # Force show/hide based on initial state
        if start_open:
            self.content_area.show()
        else:
            self.content_area.hide()
    
    def _setup_ui(self, title: str):
        """Set up the user interface components."""
        self.setLayout(QVBoxLayout())
        self.layout().setContentsMargins(0, 0, 0, 0)
        self.layout().setSpacing(0)
        
        # Create header frame
        self.header_frame = QFrame()
        self.header_frame.setFrameStyle(QFrame.NoFrame)
        self.header_frame.setObjectName("collapsibleHeaderFrame")
        self.header_frame.setCursor(Qt.PointingHandCursor)
        
        # Header layout
        header_layout = QHBoxLayout(self.header_frame)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(8)
        
        # Toggle button (now acts as the entire pill button)
        self.toggle_button = QToolButton()
        self.toggle_button.setArrowType(Qt.RightArrow if not self._is_open else Qt.DownArrow)
        self.toggle_button.setCheckable(True)
        self.toggle_button.setChecked(self._is_open)
        self.toggle_button.setAutoRaise(False)
        self.toggle_button.setFocusPolicy(Qt.TabFocus)
        self.toggle_button.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.toggle_button.setText(title)
        self.toggle_button.setObjectName("collapsibleHeader")
        
        # Add to header layout
        header_layout.addWidget(self.toggle_button)
        header_layout.addStretch()
        
        # Content area
        self.content_area = QScrollArea()
        self.content_area.setWidgetResizable(True)
        self.content_area.setFrameStyle(QFrame.NoFrame)
        self.content_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.content_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.content_area.setObjectName("collapsibleContent")
        
        # Content container
        self.content_container = QWidget()
        self.content_container.setObjectName("collapsibleContentContainer")
        self.content_area.setWidget(self.content_container)
        
        # Add to main layout
        self.layout().addWidget(self.header_frame)
        self.layout().addWidget(self.content_area)
        
        # Connect toggle button
        self.toggle_button.clicked.connect(self._on_toggle_clicked)
        
        # Make the entire header frame clickable
        self.header_frame.mousePressEvent = self._on_header_clicked
        
        # Install event filter for keyboard navigation
        self.toggle_button.installEventFilter(self)
    
    def _setup_animations(self):
        """Set up smooth expand/collapse animations."""
        # Animation for content area height
        self.height_animation = QPropertyAnimation(self.content_area, b"maximumHeight")
        self.height_animation.setDuration(self._animation_duration)
        self.height_animation.setEasingCurve(QEasingCurve.OutCubic)
        
        # Animation for minimum height
        self.min_height_animation = QPropertyAnimation(self.content_area, b"minimumHeight")
        self.min_height_animation.setDuration(self._animation_duration)
        self.min_height_animation.setEasingCurve(QEasingCurve.OutCubic)
        
        # Connect animation finished signal
        self.height_animation.finished.connect(self._on_animation_finished)
    
    def _setup_accessibility(self, title: str):
        """Set up accessibility features."""
        # Set accessible names and descriptions
        self.setAccessibleName(f"Collapsible section: {title}")
        self.toggle_button.setAccessibleName(f"Toggle {title} section")
        self.toggle_button.setAccessibleDescription(f"Button to expand or collapse {title} section")
        
        # Update accessible description based on state
        self._update_accessibility_description()
    
    def _setup_keyboard_navigation(self):
        """Set up keyboard navigation."""
        # Enable tab focus for content when open
        self.content_area.setFocusPolicy(Qt.TabFocus if self._is_open else Qt.NoFocus)
    
    def _update_accessibility_description(self):
        """Update accessibility description based on current state."""
        state = "expanded" if self._is_open else "collapsed"
        self.setAccessibleDescription(f"Section is {state}. Press Space or Enter to toggle.")
        self.toggle_button.setAccessibleDescription(f"Currently {state}. Press to toggle.")
    
    def _on_toggle_clicked(self):
        """Handle toggle button click."""
        self.setOpen(not self._is_open)
    
    def _on_header_clicked(self, event):
        """Handle header frame click."""
        if event.button() == Qt.LeftButton:
            self.setOpen(not self._is_open)
            event.accept()
        else:
            event.ignore()
    
    def _on_animation_finished(self):
        """Handle animation finished event."""
        if not self._is_open:
            # Hide content when collapsed
            self.content_area.setVisible(False)
        else:
            # Show content when expanded
            self.content_area.setVisible(True)
    
    def _update_content_visibility(self):
        """Update content visibility based on current state."""
        if self._is_open:
            self.content_area.setVisible(True)
            self.content_area.show()
        else:
            self.content_area.setVisible(False)
            self.content_area.hide()
    
    def setContent(self, widget: QWidget):
        """
        Set the content widget for the collapsible section.
        
        Args:
            widget: The widget to display in the content area
        """
        # Clear existing content
        if self._content_widget:
            self._content_widget.setParent(None)
        
        self._content_widget = widget
        if widget:
            # Set up content layout
            content_layout = QVBoxLayout(self.content_container)
            content_layout.setContentsMargins(8, 8, 8, 8)
            content_layout.addWidget(widget)
            
            # Update content area size
            self._update_content_size()
    
    def _update_content_size(self):
        """Update the content area size based on content."""
        if not self._content_widget:
            return
        
        # Force the content to update its layout
        self.content_container.updateGeometry()
        self.content_container.adjustSize()
        
        # Get the actual size of the content
        content_size = self.content_container.sizeHint()
        self._content_height = max(content_size.height(), 0)
        
        # Update height constraints based on current state
        if not self._is_open:
            # Collapsed - set to 0 height
            self.content_area.setMaximumHeight(0)
            self.content_area.setMinimumHeight(0)
        else:
            # Open - ensure full expansion
            if self._content_height > 0:
                self.content_area.setMaximumHeight(self._content_height + 20)
                self.content_area.setMinimumHeight(self._content_height)
            else:
                # Fallback for when content height is 0
                self.content_area.setMaximumHeight(200)
                self.content_area.setMinimumHeight(100)
    
    def isOpen(self) -> bool:
        """
        Check if the section is currently open.
        
        Returns:
            bool: True if open, False if collapsed
        """
        return self._is_open
    
    def setOpen(self, open_state: bool):
        """
        Set the open state of the section.
        
        Args:
            open_state: True to open, False to collapse
        """
        if self._is_open == open_state:
            return
        
        self._is_open = open_state
        
        # Update toggle button
        self.toggle_button.setArrowType(Qt.DownArrow if open_state else Qt.RightArrow)
        self.toggle_button.setChecked(open_state)
        
        # Update accessibility
        self._update_accessibility_description()
        
        # Update keyboard navigation
        self.content_area.setFocusPolicy(Qt.TabFocus if open_state else Qt.NoFocus)
        
        # Update content visibility immediately
        self._update_content_visibility()
        
        # Update content size when opening
        if open_state:
            self._update_content_size()
            # Force immediate visibility update
            QTimer.singleShot(5, self._force_content_visibility)
        
        # Animate the change
        self._animate_state_change(open_state)
        
        # Emit signal
        self.toggled.emit(open_state)
    
    def _animate_state_change(self, open_state: bool):
        """Animate the state change."""
        if not self._content_widget:
            return
        
        if open_state:
            # Expanding - ensure full expansion
            self.content_area.setVisible(True)
            
            # Remove all height constraints first
            self.content_area.setMaximumHeight(16777215)  # Very large number
            self.content_area.setMinimumHeight(0)
            
            # Force content to update its size
            self.content_container.updateGeometry()
            self.content_container.adjustSize()
            
            # Force layout updates
            self.content_area.updateGeometry()
            self.updateGeometry()
            
            # Ensure the scroll area resizes to content
            self.content_area.setWidgetResizable(True)
            
            # Force the content to be visible and properly sized
            QTimer.singleShot(10, self._force_content_visibility)
        else:
            # Collapsing - animate to 0 height
            self.height_animation.setStartValue(self.content_area.height())
            self.height_animation.setEndValue(0)
            self.min_height_animation.setStartValue(self.content_area.height())
            self.min_height_animation.setEndValue(0)
            
            # Start animations
            self.height_animation.start()
            self.min_height_animation.start()
        
        # For testing, immediately update visibility without animation
        if hasattr(self, '_testing_mode') and self._testing_mode:
            self._update_content_visibility()
    
    def _force_content_visibility(self):
        """Force all content to be visible and properly sized."""
        if self._is_open and self._content_widget:
            # Ensure content is visible
            self.content_area.setVisible(True)
            self.content_container.setVisible(True)
            
            # Remove any height constraints that might be limiting visibility
            self.content_area.setMaximumHeight(16777215)
            self.content_area.setMinimumHeight(0)
            
            # Force content to update its size
            self.content_container.updateGeometry()
            self.content_container.adjustSize()
            
            # Ensure the scroll area can resize to content
            self.content_area.setWidgetResizable(True)
            
            # Force layout updates
            self.content_area.updateGeometry()
            self.updateGeometry()
            
            # Update parent layout if available
            if self.parent():
                self.parent().updateGeometry()
    
    def _ensure_full_expansion(self):
        """Ensure the section is fully expanded after a delay."""
        if self._is_open and self._content_widget:
            # Force another layout update to ensure proper sizing
            self.content_container.updateGeometry()
            self.content_container.adjustSize()
            
            # Get updated content size
            content_height = self.content_container.sizeHint().height()
            if content_height > 0:
                # Set explicit height again to ensure full expansion
                self.content_area.setMaximumHeight(content_height + 20)
                self.content_area.setMinimumHeight(content_height)
                
                # Force layout updates
                self.content_area.updateGeometry()
                self.updateGeometry()
    
    def keyPressEvent(self, event):
        """Handle key press events for accessibility."""
        if event.key() in (Qt.Key_Space, Qt.Key_Return, Qt.Key_Enter):
            if self.toggle_button.hasFocus():
                self._on_toggle_clicked()
                event.accept()
                return
        
        super().keyPressEvent(event)
    
    def eventFilter(self, obj, event):
        """Event filter for handling key events on child widgets."""
        if event.type() == event.KeyPress:
            if event.key() in (Qt.Key_Space, Qt.Key_Return, Qt.Key_Enter):
                if obj == self.toggle_button:
                    self._on_toggle_clicked()
                    return True
        return super().eventFilter(obj, event)
    
    def load_qss_styling(self, qss_file_path: str):
        """Load QSS styling from file."""
        try:
            with open(qss_file_path, 'r', encoding='utf-8') as f:
                qss_content = f.read()
            
            # Apply QSS to the widget
            self.setStyleSheet(qss_content)
        except FileNotFoundError:
            print(f"QSS file not found: {qss_file_path}")
        except Exception as e:
            print(f"Error loading QSS file: {e}")
    
    def apply_dark_mode_styling(self):
        """Apply dark mode safe styling using palette colors."""
        # Get current palette
        palette = self.palette()
        
        # Style the header frame
        header_style = f"""
        QFrame {{
            background-color: {palette.color(QPalette.Window).name()};
            border: 1px solid {palette.color(QPalette.Mid).name()};
            border-radius: 4px;
        }}
        QFrame:hover {{
            background-color: {palette.color(QPalette.AlternateBase).name()};
        }}
        """
        self.header_frame.setStyleSheet(header_style)
        
        # Style the toggle button
        button_style = f"""
        QToolButton {{
            background-color: transparent;
            border: none;
            color: {palette.color(QPalette.WindowText).name()};
        }}
        QToolButton:hover {{
            background-color: {palette.color(QPalette.Highlight).name()};
            color: {palette.color(QPalette.HighlightedText).name()};
        }}
        QToolButton:pressed {{
            background-color: {palette.color(QPalette.Dark).name()};
        }}
        """
        self.toggle_button.setStyleSheet(button_style)
        
        # Style the content area
        content_style = f"""
        QScrollArea {{
            background-color: {palette.color(QPalette.Base).name()};
            border: 1px solid {palette.color(QPalette.Mid).name()};
            border-top: none;
            border-radius: 0 0 4px 4px;
        }}
        """
        self.content_area.setStyleSheet(content_style)


def create_demo_content():
    """Create demo content for testing the collapsible section."""
    # Create a demo widget with various controls
    demo_widget = QWidget()
    layout = QVBoxLayout(demo_widget)
    layout.setSpacing(8)
    
    # Add some demo controls
    layout.addWidget(QLabel("This is demo content inside the collapsible section."))
    
    # Text input
    text_input = QLineEdit()
    text_input.setPlaceholderText("Enter some text...")
    layout.addWidget(text_input)
    
    # Text area
    text_area = QTextEdit()
    text_area.setPlaceholderText("Enter longer text here...")
    text_area.setMaximumHeight(100)
    layout.addWidget(text_area)
    
    # Buttons
    button_layout = QHBoxLayout()
    button1 = QPushButton("Button 1")
    button2 = QPushButton("Button 2")
    button_layout.addWidget(button1)
    button_layout.addWidget(button2)
    layout.addLayout(button_layout)
    
    # More content to test scrolling
    for i in range(5):
        label = QLabel(f"Demo item {i + 1} - This is some longer text to test scrolling behavior.")
        layout.addWidget(label)
    
    layout.addStretch()
    return demo_widget


if __name__ == "__main__":
    """Demo application for the CollapsibleSection widget."""
    import sys
    
    app = QApplication(sys.argv)
    
    # Create main window
    window = QWidget()
    window.setWindowTitle("CollapsibleSection Demo")
    window.setGeometry(100, 100, 400, 600)
    
    # Main layout
    main_layout = QVBoxLayout(window)
    main_layout.setSpacing(10)
    
    # Create collapsible sections
    section1 = CollapsibleSection("Basic Information", start_open=True)
    section1.setContent(create_demo_content())
    
    section2 = CollapsibleSection("Advanced Settings", start_open=False)
    section2.setContent(create_demo_content())
    
    section3 = CollapsibleSection("Help & Documentation", start_open=False)
    section3.setContent(create_demo_content())
    
    # Apply dark mode styling
    section1.apply_dark_mode_styling()
    section2.apply_dark_mode_styling()
    section3.apply_dark_mode_styling()
    
    # Add sections to layout
    main_layout.addWidget(section1)
    main_layout.addWidget(section2)
    main_layout.addWidget(section3)
    main_layout.addStretch()
    
    # Connect signals for demonstration
    section1.toggled.connect(lambda state: print(f"Section 1 toggled: {'open' if state else 'closed'}"))
    section2.toggled.connect(lambda state: print(f"Section 2 toggled: {'open' if state else 'closed'}"))
    section3.toggled.connect(lambda state: print(f"Section 3 toggled: {'open' if state else 'closed'}"))
    
    # Show window
    window.show()
    
    # Run application
    sys.exit(app.exec_())
