"""
Custom Card widget with drop shadow and optional inner shadow effects.
"""

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QGraphicsDropShadowEffect, 
                             QApplication, QLabel, QPushButton, QHBoxLayout)
from PyQt5.QtCore import Qt, QRect
from PyQt5.QtGui import QPainter, QPainterPath, QLinearGradient, QColor, QPen
import os
try:
    from .theme_helper import get_theme_helper
except ImportError:
    # Fallback for when card.py is imported directly
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from theme_helper import get_theme_helper


class Card(QWidget):
    """
    A custom card widget with drop shadow and optional inner shadow effects.
    
    Features:
    - Outer transparent container with inner cardBody
    - Drop shadow effect
    - Optional inner shadow gradient ring
    - Configurable padding and content
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Set object name for styling
        self.setObjectName("cardRoot")
        
        # Initialize properties
        self._padding = 16
        self._inner_shadow = False
        self._content_widget = None
        
        # Get theme helper
        self._theme_helper = get_theme_helper()
        self._theme_helper.themeChanged.connect(self._on_theme_changed)
        
        # Create main layout
        self._main_layout = QVBoxLayout(self)
        self._main_layout.setContentsMargins(0, 0, 0, 0)
        self._main_layout.setSpacing(0)
        
        # Create inner card body
        self._card_body = QWidget()
        self._card_body.setObjectName("cardBody")
        
        # Add card body to main layout
        self._main_layout.addWidget(self._card_body)
        
        # Create layout for content
        self._content_layout = QVBoxLayout(self._card_body)
        self._content_layout.setContentsMargins(0, 0, 0, 0)
        self._content_layout.setSpacing(0)
        
        # Apply initial styling
        self._apply_styling()
        
        # Apply drop shadow effect
        self._apply_drop_shadow()
        
        # Override paint event for inner shadow
        self._card_body.paintEvent = self._paint_card_body
    
    def _apply_styling(self):
        """Apply theme-aware styling to the card body."""
        card_style = self._theme_helper.get_card_stylesheet(self._padding)
        self._card_body.setStyleSheet(card_style)
    
    def _apply_drop_shadow(self):
        """Apply drop shadow effect to the card with theme-aware color."""
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(28)
        shadow.setOffset(0, 6)
        
        # Get theme-appropriate shadow color
        shadow_color_str = self._theme_helper.get_drop_shadow_color()
        # Parse RGBA string to QColor
        if shadow_color_str.startswith("rgba("):
            rgba = shadow_color_str[5:-1].split(",")
            r, g, b, a = map(int, rgba)
            shadow.setColor(QColor(r, g, b, a))
        else:
            shadow.setColor(QColor(0, 0, 0, 70))  # Fallback
        
        self.setGraphicsEffect(shadow)
    
    def _on_theme_changed(self, is_dark_mode):
        """Handle theme changes to update styling."""
        self._apply_styling()
        self._apply_drop_shadow()
    
    def _paint_card_body(self, event):
        """Override paint event to draw inner shadow if enabled."""
        # Call the original paint event first
        QWidget.paintEvent(self._card_body, event)
        
        if not self._inner_shadow:
            return
        
        painter = QPainter(self._card_body)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Get the widget rect
        rect = self._card_body.rect()
        radius = 16
        
        # Create outer path (full rounded rect)
        outer_path = QPainterPath()
        outer_path.addRoundedRect(rect, radius, radius)
        
        # Create inner path (slightly smaller)
        inner_rect = rect.adjusted(2, 2, -2, -2)
        inner_path = QPainterPath()
        inner_path.addRoundedRect(inner_rect, radius - 2, radius - 2)
        
        # Create the ring path (outer - inner)
        ring_path = QPainterPath()
        ring_path.addPath(outer_path)
        ring_path.addPath(inner_path)
        
        # Create gradient for inner shadow
        gradient = QLinearGradient(0, 0, 0, rect.height())
        gradient.setColorAt(0, QColor(0, 0, 0, 30))
        gradient.setColorAt(0.3, QColor(0, 0, 0, 20))
        gradient.setColorAt(0.7, QColor(0, 0, 0, 10))
        gradient.setColorAt(1, QColor(0, 0, 0, 5))
        
        # Fill the ring with gradient
        painter.fillPath(ring_path, gradient)
        
        painter.end()
    
    def setContent(self, widget):
        """
        Set the content widget for the card.
        
        Args:
            widget: QWidget to display as content
        """
        # Remove existing content
        if self._content_widget:
            self._content_layout.removeWidget(self._content_widget)
            self._content_widget.setParent(None)
        
        # Add new content
        self._content_widget = widget
        if widget:
            self._content_layout.addWidget(widget)
    
    def setPadding(self, padding):
        """
        Set the padding for the card body.
        
        Args:
            padding (int): Padding in pixels
        """
        self._padding = padding
        # Apply theme-aware styling with new padding
        self._apply_styling()
    
    def setInnerShadow(self, enabled):
        """
        Enable or disable the inner shadow effect.
        
        Args:
            enabled (bool): Whether to show inner shadow
        """
        self._inner_shadow = enabled
        self._card_body.update()  # Trigger repaint


def load_stylesheet():
    """Load the cards.qss stylesheet."""
    stylesheet_path = os.path.join(os.path.dirname(__file__), '..', 'styles', 'cards.qss')
    if os.path.exists(stylesheet_path):
        with open(stylesheet_path, 'r') as f:
            return f.read()
    return ""


def main():
    """Demo application showing the Card widget functionality."""
    app = QApplication([])
    
    # Load stylesheet
    stylesheet = load_stylesheet()
    if stylesheet:
        app.setStyleSheet(stylesheet)
    
    # Create main window
    window = QWidget()
    window.setWindowTitle("Card Widget Demo")
    window.setGeometry(100, 100, 800, 600)
    window.setStyleSheet("""
        QWidget {
            background-color: #f0f0f0;
        }
    """)
    
    # Create main layout
    main_layout = QVBoxLayout(window)
    main_layout.setSpacing(20)
    main_layout.setContentsMargins(20, 20, 20, 20)
    
    # Create title
    title = QLabel("Card Widget Demo")
    title.setStyleSheet("""
        QLabel {
            font-size: 24px;
            font-weight: bold;
            color: #333;
            margin-bottom: 10px;
        }
    """)
    main_layout.addWidget(title)
    
    # Create horizontal layout for cards
    cards_layout = QHBoxLayout()
    cards_layout.setSpacing(20)
    
    # Card 1: Basic card with label
    card1 = Card()
    label1 = QLabel("Basic Card\nThis is a simple card with default settings.")
    label1.setStyleSheet("""
        QLabel {
            color: #333;
            font-size: 14px;
            line-height: 1.4;
        }
    """)
    label1.setAlignment(Qt.AlignCenter)
    card1.setContent(label1)
    cards_layout.addWidget(card1)
    
    # Card 2: Card with button and inner shadow
    card2 = Card()
    card2.setInnerShadow(True)
    
    button_layout = QVBoxLayout()
    button_layout.setSpacing(10)
    
    button_label = QLabel("Card with Inner Shadow")
    button_label.setStyleSheet("""
        QLabel {
            color: #333;
            font-size: 14px;
            font-weight: bold;
        }
    """)
    button_label.setAlignment(Qt.AlignCenter)
    
    button = QPushButton("Click Me!")
    button.setStyleSheet("""
        QPushButton {
            background-color: #007bff;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 6px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #0056b3;
        }
    """)
    
    button_layout.addWidget(button_label)
    button_layout.addWidget(button)
    
    content_widget = QWidget()
    content_widget.setLayout(button_layout)
    card2.setContent(content_widget)
    cards_layout.addWidget(card2)
    
    # Card 3: Card with custom padding
    card3 = Card()
    card3.setPadding(24)  # Larger padding
    
    label3 = QLabel("Custom Padding\nThis card has increased padding for more breathing room.")
    label3.setStyleSheet("""
        QLabel {
            color: #333;
            font-size: 14px;
            line-height: 1.4;
        }
    """)
    label3.setAlignment(Qt.AlignCenter)
    card3.setContent(label3)
    cards_layout.addWidget(card3)
    
    main_layout.addLayout(cards_layout)
    
    # Add controls section
    controls_label = QLabel("Controls")
    controls_label.setStyleSheet("""
        QLabel {
            font-size: 18px;
            font-weight: bold;
            color: #333;
            margin-top: 20px;
            margin-bottom: 10px;
        }
    """)
    main_layout.addWidget(controls_label)
    
    # Create control buttons
    controls_layout = QHBoxLayout()
    
    toggle_shadow_btn = QPushButton("Toggle Inner Shadow on Card 2")
    toggle_shadow_btn.setStyleSheet("""
        QPushButton {
            background-color: #28a745;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 6px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #1e7e34;
        }
    """)
    
    def toggle_inner_shadow():
        current = card2._inner_shadow
        card2.setInnerShadow(not current)
        toggle_shadow_btn.setText(f"{'Disable' if current else 'Enable'} Inner Shadow on Card 2")
    
    toggle_shadow_btn.clicked.connect(toggle_inner_shadow)
    controls_layout.addWidget(toggle_shadow_btn)
    
    # Padding control
    padding_btn = QPushButton("Cycle Padding on Card 3")
    padding_btn.setStyleSheet("""
        QPushButton {
            background-color: #ffc107;
            color: #212529;
            border: none;
            padding: 8px 16px;
            border-radius: 6px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #e0a800;
        }
    """)
    
    padding_values = [16, 24, 32, 8]
    current_padding_index = 1  # Start with 24
    
    def cycle_padding():
        nonlocal current_padding_index
        current_padding_index = (current_padding_index + 1) % len(padding_values)
        new_padding = padding_values[current_padding_index]
        card3.setPadding(new_padding)
        padding_btn.setText(f"Padding: {new_padding}px")
    
    padding_btn.setText(f"Padding: {padding_values[current_padding_index]}px")
    padding_btn.clicked.connect(cycle_padding)
    controls_layout.addWidget(padding_btn)
    
    controls_layout.addStretch()
    main_layout.addLayout(controls_layout)
    
    # Add stretch to push everything to top
    main_layout.addStretch()
    
    window.show()
    app.exec_()


if __name__ == "__main__":
    main()
