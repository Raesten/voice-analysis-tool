"""
Widget class management utilities for the Voice Analysis Application

This module provides functions to add CSS classes to PyQt widgets for styling purposes.
"""

from PyQt5.QtWidgets import QWidget, QApplication
from PyQt5.QtCore import QPropertyAnimation, QEasingCurve


def add_class(widget, name):
    """
    Add a CSS class to a widget for styling purposes.
    
    This function uses Qt's property system to add a 'class' property
    to the widget, which can then be targeted by QSS selectors.
    
    Args:
        widget: QWidget instance to add class to
        name: String name of the CSS class (e.g., 'panel', 'primary', 'ghost')
    """
    if not isinstance(widget, QWidget):
        raise ValueError("widget must be a QWidget instance")
    
    # Get existing classes
    existing_classes = widget.property('class') or ""
    if not isinstance(existing_classes, str):
        existing_classes = str(existing_classes) if existing_classes else ""
    
    # Split into list, add new class if not present
    classes = existing_classes.split() if existing_classes else []
    if name not in classes:
        classes.append(name)
        widget.setProperty('class', ' '.join(classes))
        
        # Force style refresh
        _refresh_widget_style(widget)


def remove_class(widget, name):
    """
    Remove a CSS class from a widget.
    
    Args:
        widget: QWidget instance to remove class from
        name: String name of the CSS class to remove
    """
    if not isinstance(widget, QWidget):
        raise ValueError("widget must be a QWidget instance")
    
    # Get existing classes
    existing_classes = widget.property('class') or ""
    if not isinstance(existing_classes, str):
        existing_classes = str(existing_classes) if existing_classes else ""
    
    # Split into list, remove class if present
    classes = existing_classes.split() if existing_classes else []
    if name in classes:
        classes.remove(name)
        widget.setProperty('class', ' '.join(classes))
        
        # Force style refresh
        _refresh_widget_style(widget)


def has_class(widget, name):
    """
    Check if a widget has a specific CSS class.
    
    Args:
        widget: QWidget instance to check
        name: String name of the CSS class to check for
        
    Returns:
        True if widget has the class, False otherwise
    """
    if not isinstance(widget, QWidget):
        return False
    
    existing_classes = widget.property('class') or ""
    if not isinstance(existing_classes, str):
        existing_classes = str(existing_classes) if existing_classes else ""
    
    classes = existing_classes.split() if existing_classes else []
    return name in classes


def toggle_class(widget, name):
    """
    Toggle a CSS class on a widget (add if not present, remove if present).
    
    Args:
        widget: QWidget instance to toggle class on
        name: String name of the CSS class to toggle
        
    Returns:
        True if class was added, False if class was removed
    """
    if has_class(widget, name):
        remove_class(widget, name)
        return False
    else:
        add_class(widget, name)
        return True


def set_classes(widget, classes):
    """
    Set multiple CSS classes on a widget at once.
    
    Args:
        widget: QWidget instance to set classes on
        classes: List of class names or space-separated string
    """
    if not isinstance(widget, QWidget):
        raise ValueError("widget must be a QWidget instance")
    
    if isinstance(classes, list):
        class_string = ' '.join(classes)
    else:
        class_string = str(classes)
    
    widget.setProperty('class', class_string)
    _refresh_widget_style(widget)


def clear_classes(widget):
    """
    Remove all CSS classes from a widget.
    
    Args:
        widget: QWidget instance to clear classes from
    """
    if not isinstance(widget, QWidget):
        raise ValueError("widget must be a QWidget instance")
    
    widget.setProperty('class', '')
    _refresh_widget_style(widget)


def get_classes(widget):
    """
    Get all CSS classes from a widget.
    
    Args:
        widget: QWidget instance to get classes from
        
    Returns:
        List of class names
    """
    if not isinstance(widget, QWidget):
        return []
    
    existing_classes = widget.property('class') or ""
    if not isinstance(existing_classes, str):
        existing_classes = str(existing_classes) if existing_classes else ""
    
    return existing_classes.split() if existing_classes else []


def _refresh_widget_style(widget):
    """
    Force a widget to refresh its style by unpolishing and polishing it.
    
    Args:
        widget: QWidget instance to refresh
    """
    if not isinstance(widget, QWidget):
        return
    
    # Get the application's style
    app = QApplication.instance()
    if app is None:
        return
    
    style = app.style()
    if style is None:
        return
    
    # Unpolish and polish the widget to force style refresh
    style.unpolish(widget)
    style.polish(widget)
    
    # Also refresh child widgets
    for child in widget.findChildren(QWidget):
        style.unpolish(child)
        style.polish(child)


# Convenience functions for common styling patterns
def apply_panel_style(widget):
    """Apply panel styling to a widget (adds 'panel' class)."""
    add_class(widget, 'panel')


def apply_primary_button_style(widget):
    """Apply primary button styling to a widget."""
    add_class(widget, 'primary')


def apply_ghost_button_style(widget):
    """Apply ghost button styling to a widget."""
    add_class(widget, 'ghost')


def apply_destructive_button_style(widget):
    """Apply destructive button styling to a widget."""
    add_class(widget, 'destructive')


def apply_title_style(widget):
    """Apply title text styling to a widget."""
    add_class(widget, 'title')


def apply_subtitle_style(widget):
    """Apply subtitle text styling to a widget."""
    add_class(widget, 'subtitle')


def apply_caption_style(widget):
    """Apply caption text styling to a widget."""
    add_class(widget, 'caption')


def apply_sidebar_style(widget):
    """Apply sidebar styling to a widget."""
    add_class(widget, 'sidebar')


def apply_chart_container_style(widget):
    """Apply chart container styling to a widget."""
    add_class(widget, 'chart-container')
