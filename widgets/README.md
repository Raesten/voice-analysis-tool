# Widgets Package

This package contains reusable UI widgets built with PyQt5 for the Voice Analysis Tool.

## CollapsibleSection Widget

A reusable, accessible collapsible panel widget with smooth animations.

### Features

- **Smooth Animations**: 150ms expand/collapse animations with easing curves
- **Keyboard Navigation**: Space/Enter toggles when header is focused
- **Accessibility**: Full ARIA support with screen reader compatibility
- **Dark Mode Safe**: Uses palette colors, no hardcoded colors
- **Customizable Content**: Easy content widget integration
- **Tab Order**: Proper tab navigation into content when expanded

### API

```python
from widgets import CollapsibleSection

# Create a collapsible section
section = CollapsibleSection("My Section", start_open=True)

# Set content widget
content_widget = QWidget()
section.setContent(content_widget)

# Control state
section.setOpen(False)  # Collapse
is_open = section.isOpen()  # Check state

# Connect to toggle signal
section.toggled.connect(lambda state: print(f"Section {'opened' if state else 'closed'}"))
```

### Constructor Parameters

- `title` (str): The title text displayed in the header
- `start_open` (bool): Whether the section starts expanded (default: True)
- `parent` (QWidget): Parent widget (default: None)

### Methods

- `setContent(widget: QWidget)`: Set the content widget to display
- `isOpen() -> bool`: Check if the section is currently open
- `setOpen(open: bool)`: Set the open state of the section
- `apply_dark_mode_styling()`: Apply dark mode safe styling

### Signals

- `toggled(bool)`: Emitted when the section is toggled (True = opened, False = closed)

### Accessibility Features

- **ARIA Support**: Proper accessible names and descriptions
- **Keyboard Navigation**: Space/Enter toggles when focused
- **Screen Reader**: Announces state changes
- **Focus Management**: Tab order continues into content when open

### Styling

The widget uses palette colors for dark mode compatibility:

- Header background: `QPalette.Window`
- Header border: `QPalette.Mid`
- Hover effects: `QPalette.AlternateBase`
- Button colors: `QPalette.Highlight` and `QPalette.HighlightedText`
- Content background: `QPalette.Base`

### Example Usage

```python
import sys
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel
from widgets import CollapsibleSection

app = QApplication(sys.argv)

# Create main window
window = QWidget()
layout = QVBoxLayout(window)

# Create collapsible section
section = CollapsibleSection("My Settings", start_open=False)

# Create content
content = QWidget()
content_layout = QVBoxLayout(content)
content_layout.addWidget(QLabel("This is the content area"))
section.setContent(content)

# Apply styling
section.apply_dark_mode_styling()

# Add to layout
layout.addWidget(section)

window.show()
sys.exit(app.exec_())
```

### Demo

Run the demo to see the widget in action:

```bash
python3 widgets/collapsible_section.py
```

Or see a more comprehensive example:

```bash
python3 widgets/example_usage.py
```
