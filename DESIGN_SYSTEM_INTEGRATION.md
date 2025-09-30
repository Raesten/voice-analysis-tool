# Design System Integration Guide

## Overview

This guide shows how to integrate the Voice Analysis Tool design system into your PyQt/PySide application. The design system provides consistent spacing, typography, colors, and component styling with automatic dark mode support.

## Files Created

- `ui/design_tokens.py` - Design tokens and color system
- `ui/theme.qss` - QSS theme file using design tokens
- `ui/theme_loader.py` - Theme loader with dark mode detection
- `ui/design_system_examples.py` - Usage examples and demo

## Quick Start

### 1. Basic Integration

```python
from PyQt5.QtWidgets import QApplication
from ui.theme_loader import apply_theme_to_app

# Create application
app = QApplication(sys.argv)

# Apply theme
if apply_theme_to_app(app):
    print("Theme applied successfully")
else:
    print("Failed to apply theme")

# Your application code here...
```

### 2. Advanced Integration with Theme Manager

```python
from PyQt5.QtWidgets import QApplication, QMainWindow
from ui.theme_loader import get_theme_manager
from ui.design_tokens import get_tokens

class MyMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Get theme manager
        self.theme_manager = get_theme_manager()
        
        # Apply theme
        self.theme_manager.apply_theme(QApplication.instance())
        
        # Connect to theme changes
        self.theme_manager.get_loader().theme_changed.connect(self.on_theme_changed)
        
        # Initialize UI
        self.init_ui()
    
    def on_theme_changed(self, is_dark):
        print(f"Theme changed to: {'dark' if is_dark else 'light'}")
```

## Design Tokens Usage

### Spacing Tokens

```python
from ui.design_tokens import get_tokens

tokens = get_tokens()

# Use spacing tokens
spacing = tokens.spacing.lg  # 16px
margin = tokens.spacing.md   # 12px
padding = tokens.spacing.sm  # 8px

# Apply in code
widget.setContentsMargins(spacing, spacing, spacing, spacing)
layout.setSpacing(tokens.spacing.md)
```

### Color Tokens

```python
# Get colors
primary_color = tokens.colors.primary
background_color = tokens.colors.background
text_color = tokens.colors.text_primary

# Use in styling
button.setStyleSheet(f"""
    QPushButton {{
        background-color: {primary_color};
        color: white;
    }}
""")
```

### Typography Tokens

```python
# Get typography
font_size = tokens.typography.lg  # 16px
font_weight = tokens.typography.semibold  # 600

# Apply to widget
font = QFont()
font.setPointSize(font_size)
font.setWeight(font_weight)
label.setFont(font)
```

### Component Tokens

```python
# Get component dimensions
button_height = tokens.components.button['height_md']  # 40px
input_height = tokens.components.input['height']       # 40px

# Apply to widgets
button.setMinimumHeight(button_height)
input_field.setMinimumHeight(input_height)
```

## Theme Management

### Switching Themes

```python
from ui.theme_loader import get_theme_manager

# Get theme manager
theme_manager = get_theme_manager()

# Switch to dark mode
theme_manager.set_dark_mode(True)

# Switch to light mode
theme_manager.set_dark_mode(False)

# Toggle theme
theme_manager.toggle_theme()

# Set auto theme (follows system)
theme_manager.get_loader().set_auto_theme()
```

### Theme Detection

```python
# Check current theme
is_dark = theme_manager.is_dark_mode()
current_theme = theme_manager.get_current_theme()

# Get theme info
theme_info = theme_manager.get_loader().get_theme_info()
print(f"Current theme: {theme_info['current_theme']}")
print(f"Available themes: {theme_info['available_themes']}")
```

## Styled Components

### Creating Styled Buttons

```python
from ui.design_system_examples import StyledButton

# Create buttons with different types and sizes
primary_btn = StyledButton("Primary", "primary", "medium")
secondary_btn = StyledButton("Secondary", "secondary", "small")
danger_btn = StyledButton("Delete", "danger", "large")
```

### Creating Styled Inputs

```python
from ui.design_system_examples import StyledInput

# Create styled input fields
name_input = StyledInput("Enter your name...")
email_input = StyledInput("Enter your email...")
```

### Creating Styled Cards

```python
from ui.design_system_examples import StyledCard

# Create styled card
card = StyledCard("Card Title")
# Add content to card...
```

## Custom Styling

### Using CSS Variables in QSS

```python
# The theme.qss file uses CSS variables that are automatically injected
# You can reference these in your custom QSS:

custom_style = """
    QWidget {
        background-color: var(--color-surface);
        color: var(--color-text-primary);
        font-size: var(--font-size-md);
    }
    
    QPushButton {
        background-color: var(--color-primary);
        border-radius: var(--radius-md);
        padding: var(--spacing-sm) var(--spacing-lg);
    }
"""
```

### Programmatic Styling with Tokens

```python
def create_custom_widget():
    tokens = get_tokens()
    
    widget = QWidget()
    widget.setStyleSheet(f"""
        QWidget {{
            background-color: {tokens.colors.surface};
            border: 1px solid {tokens.colors.border};
            border-radius: {tokens.radius.lg}px;
            padding: {tokens.spacing.lg}px;
        }}
    """)
    
    return widget
```

## Integration in Main Application

### main.py Integration

```python
#!/usr/bin/env python3
import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt

# Import theme system
from ui.theme_loader import apply_theme_to_app
from ui.design_tokens import init_tokens

def main():
    # Enable high DPI scaling
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    # Create application
    app = QApplication(sys.argv)
    app.setApplicationName("Voice Analysis Tool")
    
    # Initialize design tokens
    tokens = init_tokens()
    
    # Apply theme
    if not apply_theme_to_app(app):
        print("Warning: Failed to apply theme")
    
    # Create main window
    from ui.main_window import MainWindow
    window = MainWindow()
    window.show()
    
    # Run application
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
```

### Widget Integration

```python
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QPushButton
from ui.design_tokens import get_tokens

class MyWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.tokens = get_tokens()
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Use tokens for spacing
        layout.setSpacing(self.tokens.spacing.md)
        layout.setContentsMargins(
            self.tokens.spacing.lg,
            self.tokens.spacing.lg,
            self.tokens.spacing.lg,
            self.tokens.spacing.lg
        )
        
        # Create styled button
        button = QPushButton("Click me")
        button.setProperty("buttonType", "primary")
        button.setProperty("buttonSize", "medium")
        
        layout.addWidget(button)
```

## Best Practices

### 1. Always Use Design Tokens

```python
# ❌ Don't hardcode values
widget.setStyleSheet("padding: 16px; color: #2c5aa0;")

# ✅ Use design tokens
tokens = get_tokens()
widget.setStyleSheet(f"""
    padding: {tokens.spacing.lg}px;
    color: {tokens.colors.primary};
""")
```

### 2. Use CSS Variables in QSS

```css
/* ❌ Don't hardcode in QSS */
QPushButton {
    background-color: #2c5aa0;
    padding: 8px 16px;
}

/* ✅ Use CSS variables */
QPushButton {
    background-color: var(--color-primary);
    padding: var(--spacing-sm) var(--spacing-lg);
}
```

### 3. Handle Theme Changes

```python
class MyWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.tokens = get_tokens()
        
        # Connect to theme changes
        self.tokens.theme_changed.connect(self.on_theme_changed)
    
    def on_theme_changed(self, is_dark):
        # Update any theme-dependent styling
        self.update_styling()
    
    def update_styling(self):
        # Reapply styling with current theme
        pass
```

### 4. Use Component Properties

```python
# Set component properties for automatic styling
button.setProperty("buttonType", "primary")
button.setProperty("buttonSize", "large")

# The QSS will automatically apply the correct styling
```

## Troubleshooting

### Theme Not Applying

1. Check that the theme.qss file exists
2. Verify the file path in theme_loader.py
3. Check console for error messages
4. Ensure QApplication is created before applying theme

### Colors Not Updating

1. Make sure you're using design tokens, not hardcoded colors
2. Check that theme_changed signal is connected
3. Verify CSS variables are being injected correctly

### Styling Not Working

1. Check QSS syntax
2. Verify CSS variable names match those in design_tokens.py
3. Use Qt Designer or similar tool to debug QSS
4. Check that widget properties are set correctly

## Advanced Usage

### Custom Theme Files

```python
# Load custom theme file
theme_loader = ThemeLoader()
theme_loader.load_custom_theme("my_custom_theme")
```

### Runtime Theme Switching

```python
# Create theme toggle button
def create_theme_toggle():
    button = QPushButton("Toggle Theme")
    button.clicked.connect(lambda: get_theme_manager().toggle_theme())
    return button
```

### Platform-Specific Styling

```python
# The design system automatically handles platform differences
# But you can add custom platform-specific styling:

import platform

if platform.system() == "Darwin":  # macOS
    # Add macOS-specific styling
    pass
elif platform.system() == "Windows":
    # Add Windows-specific styling
    pass
```

## Demo Application

Run the demo to see the design system in action:

```bash
python ui/design_system_examples.py
```

This will open a demo window showing all the design system components and theme switching functionality.

## Support

For issues or questions about the design system:

1. Check the examples in `design_system_examples.py`
2. Review the design tokens in `design_tokens.py`
3. Test with the demo application
4. Check console output for error messages
