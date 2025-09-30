from PyQt5.QtWidgets import QGraphicsDropShadowEffect
from PyQt5.QtGui import QColor

def apply_shadow(widget, blur=20, x_offset=0, y_offset=2, color=QColor(0,0,0,80)):
    """Apply a soft drop shadow effect to a widget."""
    effect = QGraphicsDropShadowEffect(widget)
    effect.setBlurRadius(blur)
    effect.setXOffset(x_offset)
    effect.setYOffset(y_offset)
    
    # Convert string color to QColor if needed
    if isinstance(color, str):
        # Handle rgba string format
        if color.startswith('rgba('):
            # Extract rgba values from string like "rgba(0, 0, 0, 0.1)"
            rgba_str = color[5:-1]  # Remove "rgba(" and ")"
            r, g, b, a = map(float, rgba_str.split(', '))
            color = QColor(int(r), int(g), int(b), int(a * 255))
        else:
            # Handle hex color format
            color = QColor(color)
    
    effect.setColor(color)
    widget.setGraphicsEffect(effect)

def get_rounded_corner_style(radius=8, background_color="white", border_color="transparent", border_width=0):
    """Generate CSS style for rounded corners."""
    return f"""
        QWidget {{
            background-color: {background_color};
            border: {border_width}px solid {border_color};
            border-radius: {radius}px;
        }}
    """

def get_button_rounded_style(radius=6, background_color="#f0f0f0", hover_color="#e0e0e0", 
                           pressed_color="#d0d0d0", text_color="black"):
    """Generate CSS style for rounded buttons with hover effects."""
    return f"""
        QPushButton {{
            background-color: {background_color};
            color: {text_color};
            border: none;
            border-radius: {radius}px;
            padding: 8px 16px;
            font-weight: 500;
        }}
        QPushButton:hover {{
            background-color: {hover_color};
        }}
        QPushButton:pressed {{
            background-color: {pressed_color};
        }}
    """

def get_panel_rounded_style(radius=12, background_color="white", border_color="#e0e0e0", 
                           border_width=1, padding=16):
    """Generate CSS style for rounded panels."""
    return f"""
        QWidget {{
            background-color: {background_color};
            border: {border_width}px solid {border_color};
            border-radius: {radius}px;
            padding: {padding}px;
        }}
    """
