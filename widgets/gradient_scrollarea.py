"""
Custom GradientScrollArea with styled scrollbar and auto-hide functionality.
"""

from PyQt5.QtWidgets import (QScrollArea, QFrame, QWidget, QVBoxLayout, 
                             QLabel, QApplication, QHBoxLayout, QPushButton, QGraphicsDropShadowEffect)
from PyQt5.QtCore import Qt, QTimer, pyqtProperty
from PyQt5.QtGui import QPalette, QColor
import os
try:
    from .theme_helper import get_theme_helper
except ImportError:
    # Fallback for when gradient_scrollarea.py is imported directly
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from theme_helper import get_theme_helper


class GradientScrollArea(QScrollArea):
    """
    A custom scroll area with gradient-styled scrollbar and auto-hide functionality.
    
    Features:
    - Gradient-styled vertical scrollbar (pink→violet→blue)
    - Auto-hide scrollbar after inactivity
    - Configurable scrollbar width
    - Transparent viewport background
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Basic setup
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.NoFrame)
        
        # Initialize properties
        self._auto_hide = True
        self._scrollbar_width = 12
        self._hide_timer = QTimer()
        self._hide_timer.setSingleShot(True)
        self._hide_timer.timeout.connect(self._hide_scrollbar)
        
        # Get theme helper
        self._theme_helper = get_theme_helper()
        self._theme_helper.themeChanged.connect(self._on_theme_changed)
        
        # Configure viewport
        self._setup_viewport()
        
        # Apply initial styling
        self._apply_styling()
        
        # Install event filter for hover detection
        self.installEventFilter(self)
    
    def _load_stylesheet(self):
        """Load the cards.qss stylesheet."""
        stylesheet_path = os.path.join(os.path.dirname(__file__), '..', 'styles', 'cards.qss')
        if os.path.exists(stylesheet_path):
            with open(stylesheet_path, 'r') as f:
                return f.read()
        return ""
    
    def _setup_viewport(self):
        """Configure the viewport with transparent background."""
        viewport = self.viewport()
        viewport.setAttribute(Qt.WA_StyledBackground, True)
        viewport.setStyleSheet("background-color: transparent;")
    
    def _apply_styling(self):
        """Apply the gradient scrollbar styling with theme-aware colors."""
        # Get theme-appropriate scrollbar stylesheet
        scrollbar_style = self._theme_helper.get_scrollbar_stylesheet(self._scrollbar_width)
        
        # Apply complete styling
        self.setStyleSheet(f"""
            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
            
            {scrollbar_style}
        """)
    
    def _on_theme_changed(self, is_dark_mode):
        """Handle theme changes to update styling."""
        self._apply_styling()
    
    def eventFilter(self, obj, event):
        """Handle events for auto-hide functionality."""
        if event.type() in [event.Enter, event.MouseMove, event.Wheel]:
            self._show_scrollbar()
            if self._auto_hide:
                self._hide_timer.start(1200)  # 1200ms delay
        return super().eventFilter(obj, event)
    
    def _show_scrollbar(self):
        """Show the scrollbar."""
        vertical_bar = self.verticalScrollBar()
        horizontal_bar = self.horizontalScrollBar()
        
        if vertical_bar and vertical_bar.isVisible():
            vertical_bar.setVisible(True)
        if horizontal_bar and horizontal_bar.isVisible():
            horizontal_bar.setVisible(True)
    
    def _hide_scrollbar(self):
        """Hide the scrollbar if auto-hide is enabled."""
        if not self._auto_hide:
            return
        
        vertical_bar = self.verticalScrollBar()
        horizontal_bar = self.horizontalScrollBar()
        
        if vertical_bar and not vertical_bar.underMouse():
            vertical_bar.setVisible(False)
        if horizontal_bar and not horizontal_bar.underMouse():
            horizontal_bar.setVisible(False)
    
    @pyqtProperty(bool)
    def autoHide(self):
        """Get the auto-hide property."""
        return self._auto_hide
    
    @autoHide.setter
    def autoHide(self, value):
        """Set the auto-hide property."""
        self._auto_hide = value
        if not value:
            self._hide_timer.stop()
            self._show_scrollbar()
    
    def setAutoHideScrollbar(self, enabled):
        """
        Enable or disable auto-hide scrollbar functionality.
        
        Args:
            enabled (bool): Whether to enable auto-hide
        """
        self.autoHide = enabled
    
    def setScrollbarWidth(self, width):
        """
        Set the width of the scrollbar.
        
        Args:
            width (int): Width in pixels (default: 12)
        """
        self._scrollbar_width = width
        self._apply_styling()


def create_demo_content():
    """Create demo content for the scroll area."""
    content_widget = QWidget()
    layout = QVBoxLayout(content_widget)
    layout.setSpacing(15)
    layout.setContentsMargins(20, 20, 20, 20)
    
    # Add title
    title = QLabel("GradientScrollArea Demo")
    title.setStyleSheet("""
        QLabel {
            font-size: 24px;
            font-weight: bold;
            color: #333;
            margin-bottom: 10px;
        }
    """)
    layout.addWidget(title)
    
    # Add description
    desc = QLabel("""
    This is a demonstration of the GradientScrollArea widget with the following features:
    
    • Gradient-styled scrollbar (pink → violet → blue)
    • Auto-hide functionality (scrollbar disappears after 1.2 seconds of inactivity)
    • Configurable scrollbar width
    • Transparent viewport background
    • Smooth hover effects on scrollbar handles
    
    Scroll down to see more content and test the auto-hide behavior.
    """)
    desc.setStyleSheet("""
        QLabel {
            font-size: 14px;
            color: #666;
            line-height: 1.5;
            margin-bottom: 20px;
        }
    """)
    desc.setWordWrap(True)
    layout.addWidget(desc)
    
    # Add multiple sections to make scrolling necessary
    for i in range(1, 8):
        section = QWidget()
        section.setStyleSheet(f"""
            QWidget {{
                background-color: rgba({100 + i * 20}, {150 + i * 15}, {200 + i * 10}, 0.1);
                border: 2px solid rgba({100 + i * 20}, {150 + i * 15}, {200 + i * 10}, 0.3);
                border-radius: 10px;
                padding: 15px;
            }}
        """)
        
        section_layout = QVBoxLayout(section)
        section_layout.setSpacing(10)
        
        # Section title
        section_title = QLabel(f"Section {i}")
        section_title.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #333;
            }
        """)
        section_layout.addWidget(section_title)
        
        # Section content
        content_text = f"""
        This is section {i} of the demo content. The scrollbar should have a beautiful 
        gradient effect and will automatically hide after a period of inactivity.
        
        You can test the auto-hide functionality by scrolling and then moving your 
        mouse away from the scroll area. The scrollbar will disappear after 1.2 seconds.
        
        Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod 
        tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, 
        quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat.
        """
        
        content_label = QLabel(content_text)
        content_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                color: #555;
                line-height: 1.4;
            }
        """)
        content_label.setWordWrap(True)
        section_layout.addWidget(content_label)
        
        # Add some buttons for interactivity
        button_layout = QHBoxLayout()
        for j in range(3):
            btn = QPushButton(f"Button {j+1}")
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: rgba({100 + i * 20}, {150 + i * 15}, {200 + i * 10}, 0.8);
                    color: white;
                    border: none;
                    padding: 8px 16px;
                    border-radius: 6px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background-color: rgba({100 + i * 20}, {150 + i * 15}, {200 + i * 10}, 1.0);
                }}
            """)
            button_layout.addWidget(btn)
        
        button_layout.addStretch()
        section_layout.addLayout(button_layout)
        
        layout.addWidget(section)
    
    # Add stretch to push content to top
    layout.addStretch()
    
    return content_widget


def load_stylesheet():
    """Load the cards.qss stylesheet."""
    stylesheet_path = os.path.join(os.path.dirname(__file__), '..', 'styles', 'cards.qss')
    if os.path.exists(stylesheet_path):
        with open(stylesheet_path, 'r') as f:
            return f.read()
    return ""


def main():
    """Demo application showing the GradientScrollArea widget functionality."""
    app = QApplication([])
    
    # Load stylesheet
    stylesheet = load_stylesheet()
    if stylesheet:
        app.setStyleSheet(stylesheet)
    
    # Create main window
    window = QWidget()
    window.setWindowTitle("GradientScrollArea Demo")
    window.setGeometry(100, 100, 900, 700)
    window.setStyleSheet("""
        QWidget {
            background-color: #f8f9fa;
        }
    """)
    
    # Create main layout
    main_layout = QVBoxLayout(window)
    main_layout.setContentsMargins(20, 20, 20, 20)
    main_layout.setSpacing(15)
    
    # Create controls
    controls_layout = QHBoxLayout()
    
    # Auto-hide toggle
    auto_hide_btn = QPushButton("Toggle Auto-Hide")
    auto_hide_btn.setStyleSheet("""
        QPushButton {
            background-color: #007bff;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 6px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #0056b3;
        }
    """)
    
    # Width control
    width_btn = QPushButton("Cycle Width")
    width_btn.setStyleSheet("""
        QPushButton {
            background-color: #28a745;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 6px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #1e7e34;
        }
    """)
    
    controls_layout.addWidget(auto_hide_btn)
    controls_layout.addWidget(width_btn)
    controls_layout.addStretch()
    
    main_layout.addLayout(controls_layout)
    
    # Create the gradient scroll area
    scroll_area = GradientScrollArea()
    scroll_area.setMinimumHeight(500)
    
    # Create and set content
    content = create_demo_content()
    scroll_area.setWidget(content)
    
    main_layout.addWidget(scroll_area)
    
    # Connect control buttons
    def toggle_auto_hide():
        current = scroll_area.autoHide
        scroll_area.setAutoHideScrollbar(not current)
        auto_hide_btn.setText(f"{'Disable' if current else 'Enable'} Auto-Hide")
    
    width_values = [8, 12, 16, 20]
    current_width_index = 1  # Start with 12
    
    def cycle_width():
        nonlocal current_width_index
        current_width_index = (current_width_index + 1) % len(width_values)
        new_width = width_values[current_width_index]
        scroll_area.setScrollbarWidth(new_width)
        width_btn.setText(f"Width: {new_width}px")
    
    width_btn.setText(f"Width: {width_values[current_width_index]}px")
    
    auto_hide_btn.clicked.connect(toggle_auto_hide)
    width_btn.clicked.connect(cycle_width)
    
    window.show()
    app.exec_()


if __name__ == "__main__":
    main()
