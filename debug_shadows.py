#!/usr/bin/env python3
"""
Debug script to test shadow effects on buttons and panels.
"""

import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, QLabel, QPushButton
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from styles.effects import apply_shadow
from newui.theme_tokens import apply_theme_to_app, get_theme_tokens


class ShadowDebugWindow(QMainWindow):
    """Debug window to test shadow effects."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Shadow Debug Test")
        self.setGeometry(100, 100, 600, 400)
        
        # Get theme tokens
        self.tokens = get_theme_tokens()
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create main layout
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(30)
        
        # Title
        title = QLabel("Shadow Debug Test")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50; margin: 20px 0;")
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)
        
        # Test different shadow approaches
        self.test_shadow_approaches(main_layout)
        
        # Add stretch
        main_layout.addStretch()
    
    def test_shadow_approaches(self, parent_layout):
        """Test different shadow application approaches."""
        
        # Test 1: Basic QColor shadow
        test1_layout = QHBoxLayout()
        test1_label = QLabel("Test 1 - Basic QColor:")
        test1_btn = QPushButton("Basic Shadow")
        test1_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                border-radius: 20px;
                padding: 10px 20px;
                font-weight: bold;
            }
        """)
        
        # Apply shadow with QColor
        apply_shadow(test1_btn, blur=15, x_offset=0, y_offset=3, color=QColor(0, 0, 0, 100))
        test1_layout.addWidget(test1_label)
        test1_layout.addWidget(test1_btn)
        parent_layout.addLayout(test1_layout)
        
        # Test 2: String color shadow
        test2_layout = QHBoxLayout()
        test2_label = QLabel("Test 2 - String Color:")
        test2_btn = QPushButton("String Shadow")
        test2_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 20px;
                padding: 10px 20px;
                font-weight: bold;
            }
        """)
        
        # Apply shadow with string color
        apply_shadow(test2_btn, blur=15, x_offset=0, y_offset=3, color="rgba(0, 0, 0, 0.3)")
        test2_layout.addWidget(test2_label)
        test2_layout.addWidget(test2_btn)
        parent_layout.addLayout(test2_layout)
        
        # Test 3: Theme color shadow
        test3_layout = QHBoxLayout()
        test3_label = QLabel("Test 3 - Theme Color:")
        test3_btn = QPushButton("Theme Shadow")
        test3_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                border-radius: 20px;
                padding: 10px 20px;
                font-weight: bold;
            }
        """)
        
        # Apply shadow with theme color
        print(f"Shadow color from theme: {self.tokens.colors.shadow_light}")
        apply_shadow(test3_btn, blur=15, x_offset=0, y_offset=3, color=self.tokens.colors.shadow_light)
        test3_layout.addWidget(test3_label)
        test3_layout.addWidget(test3_btn)
        parent_layout.addLayout(test3_layout)
        
        # Test 4: Panel with shadow
        test4_layout = QHBoxLayout()
        test4_label = QLabel("Test 4 - Panel Shadow:")
        test4_panel = QWidget()
        test4_panel.setStyleSheet("""
            QWidget {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 12px;
                padding: 20px;
            }
        """)
        test4_panel.setFixedSize(200, 100)
        
        # Apply shadow to panel
        apply_shadow(test4_panel, blur=20, x_offset=0, y_offset=4, color=QColor(0, 0, 0, 80))
        test4_layout.addWidget(test4_label)
        test4_layout.addWidget(test4_panel)
        parent_layout.addLayout(test4_layout)


def main():
    """Main function to run the debug test."""
    # Enable high DPI scaling
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    # Create application
    app = QApplication(sys.argv)
    app.setApplicationName("Shadow Debug Test")
    
    # Apply theme
    apply_theme_to_app(app)
    
    # Create and show window
    window = ShadowDebugWindow()
    window.show()
    
    # Run application
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
