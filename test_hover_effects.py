#!/usr/bin/env python3
"""
Test script to verify hover effects on all button types.
"""

import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QToolButton, QCheckBox, 
                             QRadioButton, QComboBox, QSpinBox, QSlider, 
                             QGroupBox, QLabel, QTabWidget, QMenuBar, QMenu,
                             QWizard, QWizardPage)
from PyQt5.QtCore import Qt

class HoverTestWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Button Hover Effects Test")
        self.setGeometry(100, 100, 800, 600)
        
        # Load global stylesheet
        global_qss_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "styles", "global_buttons.qss")
        if os.path.exists(global_qss_path):
            with open(global_qss_path, 'r', encoding='utf-8') as f:
                global_qss = f.read()
            self.setStyleSheet(global_qss)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Add menu bar
        menubar = self.menuBar()
        file_menu = menubar.addMenu('File')
        file_menu.addAction('Test Action')
        
        # Create tabs
        tab_widget = QTabWidget()
        layout.addWidget(tab_widget)
        
        # Tab 1: Basic Buttons
        basic_tab = QWidget()
        basic_layout = QVBoxLayout(basic_tab)
        
        # QPushButton
        basic_layout.addWidget(QLabel("QPushButton:"))
        push_btn = QPushButton("Push Button")
        basic_layout.addWidget(push_btn)
        
        # QToolButton
        basic_layout.addWidget(QLabel("QToolButton:"))
        tool_btn = QToolButton()
        tool_btn.setText("Tool Button")
        basic_layout.addWidget(tool_btn)
        
        # QCheckBox
        basic_layout.addWidget(QLabel("QCheckBox:"))
        check_box = QCheckBox("Check Box")
        basic_layout.addWidget(check_box)
        
        # QRadioButton
        basic_layout.addWidget(QLabel("QRadioButton:"))
        radio_btn = QRadioButton("Radio Button")
        basic_layout.addWidget(radio_btn)
        
        basic_layout.addStretch()
        tab_widget.addTab(basic_tab, "Basic Buttons")
        
        # Tab 2: Input Controls
        input_tab = QWidget()
        input_layout = QVBoxLayout(input_tab)
        
        # QComboBox
        input_layout.addWidget(QLabel("QComboBox:"))
        combo = QComboBox()
        combo.addItems(["Option 1", "Option 2", "Option 3"])
        input_layout.addWidget(combo)
        
        # QSpinBox
        input_layout.addWidget(QLabel("QSpinBox:"))
        spin_box = QSpinBox()
        spin_box.setRange(0, 100)
        input_layout.addWidget(spin_box)
        
        # QSlider
        input_layout.addWidget(QLabel("QSlider:"))
        slider = QSlider(Qt.Horizontal)
        slider.setRange(0, 100)
        input_layout.addWidget(slider)
        
        input_layout.addStretch()
        tab_widget.addTab(input_tab, "Input Controls")
        
        # Tab 3: Groups and Labels
        group_tab = QWidget()
        group_layout = QVBoxLayout(group_tab)
        
        # QGroupBox
        group_box = QGroupBox("Group Box")
        group_box_layout = QVBoxLayout(group_box)
        group_box_layout.addWidget(QLabel("Content inside group box"))
        group_layout.addWidget(group_box)
        
        # Clickable QLabel
        clickable_label = QLabel("Clickable Label (hover me!)")
        clickable_label.setProperty("clickable", "true")
        group_layout.addWidget(clickable_label)
        
        # Clickable QFrame
        from PyQt5.QtWidgets import QFrame
        clickable_frame = QFrame()
        clickable_frame.setProperty("clickable", "true")
        clickable_frame.setFrameStyle(QFrame.StyledPanel)
        clickable_frame.setMinimumHeight(50)
        clickable_frame_layout = QVBoxLayout(clickable_frame)
        clickable_frame_layout.addWidget(QLabel("Clickable Frame"))
        group_layout.addWidget(clickable_frame)
        
        group_layout.addStretch()
        tab_widget.addTab(group_tab, "Groups & Labels")
        
        # Tab 4: Custom Buttons
        custom_tab = QWidget()
        custom_layout = QVBoxLayout(custom_tab)
        
        # Import custom button classes
        try:
            from newui.primitives.buttons import BaseButton, PrimaryButton, SecondaryButton, LinkButton, DangerButton, SuccessButton
            
            custom_layout.addWidget(QLabel("Custom Button Classes:"))
            
            # BaseButton
            base_btn = BaseButton("Base Button")
            custom_layout.addWidget(base_btn)
            
            # PrimaryButton
            primary_btn = PrimaryButton("Primary Button")
            custom_layout.addWidget(primary_btn)
            
            # SecondaryButton
            secondary_btn = SecondaryButton("Secondary Button")
            custom_layout.addWidget(secondary_btn)
            
            # LinkButton
            link_btn = LinkButton("Link Button")
            custom_layout.addWidget(link_btn)
            
            # DangerButton
            danger_btn = DangerButton("Danger Button")
            custom_layout.addWidget(danger_btn)
            
            # SuccessButton
            success_btn = SuccessButton("Success Button")
            custom_layout.addWidget(success_btn)
            
        except ImportError:
            custom_layout.addWidget(QLabel("Custom button classes not available"))
        
        custom_layout.addStretch()
        tab_widget.addTab(custom_tab, "Custom Buttons")
        
        # Tab 5: Wizard Buttons
        wizard_tab = QWidget()
        wizard_layout = QVBoxLayout(wizard_tab)
        
        # Create a simple wizard for testing
        wizard = QWizard()
        wizard.setWindowTitle("Test Wizard")
        
        # Page 1
        page1 = QWizardPage()
        page1.setTitle("Page 1")
        page1.setSubTitle("Test wizard navigation buttons")
        wizard.addPage(page1)
        
        # Page 2
        page2 = QWizardPage()
        page2.setTitle("Page 2")
        page2.setSubTitle("Navigate between pages to test button hover effects")
        wizard.addPage(page2)
        
        wizard_layout.addWidget(QLabel("Wizard Navigation Buttons:"))
        wizard_layout.addWidget(wizard)
        
        tab_widget.addTab(wizard_tab, "Wizard Buttons")

def main():
    app = QApplication(sys.argv)
    window = HoverTestWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
