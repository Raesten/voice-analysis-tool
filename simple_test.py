#!/usr/bin/env python3
"""
Simple test to verify PyQt5 is working
"""

import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QPushButton, QVBoxLayout, QWidget
from PyQt5.QtCore import Qt

def main():
    app = QApplication(sys.argv)
    
    # Create a simple window
    window = QMainWindow()
    window.setWindowTitle("Test Window")
    window.setGeometry(100, 100, 400, 300)
    
    # Create central widget
    central_widget = QWidget()
    window.setCentralWidget(central_widget)
    
    # Create layout
    layout = QVBoxLayout(central_widget)
    
    # Add a label
    label = QLabel("Hello! This is a test window.")
    label.setAlignment(Qt.AlignCenter)
    layout.addWidget(label)
    
    # Add a button
    button = QPushButton("Click me!")
    button.clicked.connect(lambda: print("Button clicked!"))
    layout.addWidget(button)
    
    # Show the window
    window.show()
    
    print("Window should be visible now. Press Ctrl+C to exit.")
    
    # Start the event loop
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()