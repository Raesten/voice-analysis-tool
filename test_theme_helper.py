"""
Test script for theme helper functionality.
"""

import sys
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPalette

from widgets.card import Card
from widgets.gradient_scrollarea import GradientScrollArea
from widgets.theme_helper import get_theme_helper


class ThemeTestWidget(QWidget):
    """Test widget for theme helper functionality."""
    
    def __init__(self):
        super().__init__()
        self.theme_helper = get_theme_helper()
        self.init_ui()
        self.setup_connections()
    
    def init_ui(self):
        """Initialize the test UI."""
        self.setWindowTitle("Theme Helper Test - Dark Mode Detection")
        self.setGeometry(100, 100, 1000, 700)
        
        # Set initial background based on theme
        self.update_background()
        
        # Create main layout
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("Theme Helper Test")
        title.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #333;
                margin-bottom: 10px;
            }
        """)
        main_layout.addWidget(title)
        
        # Theme info
        self.theme_info = QLabel()
        self.update_theme_info()
        main_layout.addWidget(self.theme_info)
        
        # Control buttons
        controls_layout = QHBoxLayout()
        
        self.toggle_theme_btn = QPushButton("Toggle Theme")
        self.toggle_theme_btn.setStyleSheet("""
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
        controls_layout.addWidget(self.toggle_theme_btn)
        
        self.force_dark_btn = QPushButton("Force Dark")
        self.force_dark_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #545b62;
            }
        """)
        controls_layout.addWidget(self.force_dark_btn)
        
        self.force_light_btn = QPushButton("Force Light")
        self.force_light_btn.setStyleSheet("""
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
        controls_layout.addWidget(self.force_light_btn)
        
        controls_layout.addStretch()
        main_layout.addLayout(controls_layout)
        
        # Create cards layout
        cards_layout = QHBoxLayout()
        
        # Card 1: Basic card
        self.card1 = Card()
        self.card1.setObjectName('testCard1')
        
        card1_content = QLabel("Basic Card\nTheme-aware styling")
        card1_content.setStyleSheet("""
            QLabel {
                color: #333;
                font-size: 14px;
                line-height: 1.4;
            }
        """)
        card1_content.setAlignment(Qt.AlignCenter)
        self.card1.setContent(card1_content)
        cards_layout.addWidget(self.card1)
        
        # Card 2: Card with scroll area
        self.card2 = Card()
        self.card2.setObjectName('testCard2')
        
        # Create scrollable content
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        
        for i in range(10):
            label = QLabel(f"Scrollable Item {i+1}\nThis is a test item for scrolling")
            label.setStyleSheet("""
                QLabel {
                    color: #333;
                    font-size: 14px;
                    padding: 10px;
                    background-color: rgba(0, 0, 0, 0.05);
                    border-radius: 4px;
                    margin: 2px;
                }
            """)
            scroll_layout.addWidget(label)
        
        scroll_layout.addStretch()
        
        self.scroll_area = GradientScrollArea()
        self.scroll_area.setWidget(scroll_content)
        self.card2.setContent(self.scroll_area)
        cards_layout.addWidget(self.card2)
        
        main_layout.addLayout(cards_layout)
        
        # Add stretch
        main_layout.addStretch()
    
    def setup_connections(self):
        """Setup signal connections."""
        self.toggle_theme_btn.clicked.connect(self.toggle_theme)
        self.force_dark_btn.clicked.connect(self.force_dark_theme)
        self.force_light_btn.clicked.connect(self.force_light_theme)
        
        # Connect to theme changes
        self.theme_helper.themeChanged.connect(self.on_theme_changed)
    
    def update_theme_info(self):
        """Update the theme information display."""
        is_dark = self.theme_helper.is_dark_mode()
        palette = QApplication.instance().palette()
        base_value = palette.color(QPalette.Base).value()
        
        theme_text = f"""
        Current Theme: {'Dark' if is_dark else 'Light'}
        Base Color Value: {base_value}
        Track Alpha: {'0.6' if is_dark else '0.3'}
        Shadow Color: {'Lighter' if is_dark else 'Standard'}
        """
        
        self.theme_info.setText(theme_text)
        self.theme_info.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #666;
                background-color: rgba(0, 0, 0, 0.05);
                padding: 10px;
                border-radius: 4px;
                font-family: monospace;
            }
        """)
    
    def update_background(self):
        """Update the background color based on theme."""
        is_dark = self.theme_helper.is_dark_mode()
        if is_dark:
            self.setStyleSheet("QWidget { background-color: #1e1e1e; }")
        else:
            self.setStyleSheet("QWidget { background-color: #f8f9fa; }")
    
    def on_theme_changed(self, is_dark_mode):
        """Handle theme changes."""
        print(f"Theme changed to: {'Dark' if is_dark_mode else 'Light'}")
        self.update_background()
        self.update_theme_info()
    
    def toggle_theme(self):
        """Toggle between light and dark themes."""
        # This is a simplified toggle - in a real app, you'd change the system theme
        current_palette = QApplication.instance().palette()
        if self.theme_helper.is_dark_mode():
            # Switch to light
            self.force_light_theme()
        else:
            # Switch to dark
            self.force_dark_theme()
    
    def force_dark_theme(self):
        """Force dark theme by modifying the palette."""
        palette = QApplication.instance().palette()
        palette.setColor(QPalette.Base, palette.color(QPalette.Window))
        palette.setColor(QPalette.Window, palette.color(QPalette.Base))
        QApplication.instance().setPalette(palette)
    
    def force_light_theme(self):
        """Force light theme by modifying the palette."""
        palette = QApplication.instance().palette()
        # Reset to default light palette
        from PyQt5.QtWidgets import QStyleFactory
        style = QStyleFactory.create('Fusion')
        if style:
            QApplication.instance().setStyle(style)
            QApplication.instance().setPalette(style.standardPalette())


def main():
    """Main test function."""
    app = QApplication(sys.argv)
    
    # Create and show test widget
    widget = ThemeTestWidget()
    widget.show()
    
    # Run the application
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
