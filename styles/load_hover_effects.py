#!/usr/bin/env python3
"""
Global function to load hover effects after theme application.
This ensures hover effects are always applied regardless of which component loads the theme.
"""

import os
from PyQt5.QtWidgets import QApplication


def load_hover_effects():
    """Load hover effects and append to current application stylesheet."""
    app = QApplication.instance()
    if not app:
        return False
    
    try:
        # Get the path to the hover effects stylesheet
        current_dir = os.path.dirname(os.path.abspath(__file__))
        hover_qss_path = os.path.join(current_dir, "hover_effects_only.qss")
        
        if os.path.exists(hover_qss_path):
            with open(hover_qss_path, 'r', encoding='utf-8') as f:
                hover_qss = f.read()
            
            # Append to existing stylesheet instead of replacing
            current_style = app.styleSheet()
            app.setStyleSheet(current_style + "\n" + hover_qss)
            return True
        else:
            print(f"Warning: Hover effects stylesheet not found at {hover_qss_path}")
            return False
    except Exception as e:
        print(f"Error loading hover effects: {e}")
        return False


def ensure_hover_effects():
    """Ensure hover effects are loaded, even if theme has been applied."""
    return load_hover_effects()
