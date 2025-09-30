# Primitive Components

A comprehensive set of reusable primitive UI components for the Voice Analysis Tool, built with modern design principles and accessibility in mind.

## 🎯 Overview

These primitive components form the building blocks of the new UI system. They are designed to be:

- **Accessible**: Proper ARIA labels, keyboard navigation, screen reader support
- **Consistent**: Use design tokens for spacing, colors, and typography
- **Reusable**: Can be composed to build complex interfaces
- **Customizable**: Support different variants and sizes

## 📦 Components

### Headers
- **`Header`** - Base header with title and subtitle
- **`PageHeader`** - Large header for page titles
- **`SectionHeader`** - Medium header for sections
- **`CardHeader`** - Small header for cards

### Buttons
- **`PrimaryButton`** - Main action button (blue)
- **`SecondaryButton`** - Secondary action button (outlined)
- **`LinkButton`** - Text-only button (link style)
- **`DangerButton`** - Destructive action button (red)
- **`SuccessButton`** - Positive action button (green)

### Forms
- **`FormGroup`** - Form layout with labels and fields
- **`SimpleFormGroup`** - Basic form without group box
- **`GroupedFormGroup`** - Form with group box styling

### Toolbars
- **`Toolbar`** - Action bar with left and right sections
- **`PageToolbar`** - Toolbar for page headers
- **`SectionToolbar`** - Toolbar for sections

### Panels
- **`Panel`** - Base panel with consistent framing
- **`Card`** - Elevated panel (card style)
- **`ScrollablePanel`** - Panel with scrollable content
- **`OutlinedPanel`** - Panel with border emphasis
- **`FilledPanel`** - Panel with background emphasis

## 🚀 Quick Start

### Basic Usage

```python
from newui.primitives import (
    Header, PrimaryButton, SecondaryButton, FormGroup, 
    Toolbar, Panel, Card
)
from PyQt5.QtWidgets import QLineEdit, QApplication

# Create application
app = QApplication(sys.argv)

# Create components
header = Header("Welcome", "Voice Analysis Tool")
button = PrimaryButton("Start Session")
form = FormGroup()
form.add_row("Name", QLineEdit())

# Use in your layout
layout.addWidget(header)
layout.addWidget(button)
layout.addWidget(form)
```

### Advanced Usage

```python
# Create a page with header and toolbar
page_header = PageHeader("Session Management", "Manage patient sessions")
toolbar = PageToolbar("Session 1")
toolbar.add_left_action(PrimaryButton("← Back"), "back")
toolbar.add_right_action(SecondaryButton("Save"), "save")

# Create a form panel
form_panel = Card("Patient Information")
form = GroupedFormGroup("Details")
form.add_row("Name", QLineEdit())
form.add_row("Age", QSpinBox())
form_panel.add_widget(form)

# Create action buttons
actions = QHBoxLayout()
actions.addWidget(PrimaryButton("Save Session"))
actions.addWidget(SecondaryButton("Cancel"))
actions.addWidget(LinkButton("Help"))
```

## 🎨 Styling

All components use the design system tokens for consistent styling:

```python
from ui.design_tokens import get_tokens

tokens = get_tokens()

# Components automatically use:
# - Spacing tokens (4px grid)
# - Color tokens (light/dark theme)
# - Typography tokens (consistent fonts)
# - Component tokens (sizing)
```

### Custom Styling

```python
# Set button size
button = PrimaryButton("Click me", size="large")

# Set header alignment
header = Header("Title", "Subtitle")
header.alignment = Qt.AlignCenter

# Set panel variant
panel = Panel("Content", variant="elevated")
```

## ♿ Accessibility

All components include proper accessibility features:

```python
# Set accessible names
button.set_accessible_name("Save patient data")
button.set_accessible_description("Saves the current patient information")

# Headers automatically provide accessible names
header = Header("Patient List", "All registered patients")
# Accessible name: "Patient List, All registered patients"
```

## 📱 Responsive Design

Components adapt to different screen sizes:

```python
# Small screens
button = PrimaryButton("Save", size="small")

# Large screens  
button = PrimaryButton("Save", size="large")

# Panels automatically handle content overflow
scrollable_panel = ScrollablePanel("Long Content")
```

## 🧪 Testing

Run the test suite to verify components work correctly:

```bash
python test_primitives.py
```

Run the demo to see all components in action:

```bash
python newui/primitives/demo.py
```

## 📋 Component Reference

### Header Properties
- `title` - Main header text
- `subtitle` - Subtitle text
- `size` - Size variant ('small', 'medium', 'large')
- `alignment` - Text alignment

### Button Properties
- `text` - Button text
- `icon` - Button icon
- `size` - Size variant ('small', 'medium', 'large')
- `loading` - Loading state

### Form Properties
- `title` - Form title (for grouped forms)
- `rows` - List of (label, widget) tuples
- `show_group_box` - Whether to show group box

### Toolbar Properties
- `title` - Toolbar title
- `show_separator` - Whether to show separator line

### Panel Properties
- `title` - Panel title
- `variant` - Style variant ('default', 'elevated', 'outlined', 'filled')
- `scrollable` - Whether content is scrollable

## 🔧 Integration

### With Existing UI

```python
# Replace existing QPushButton
old_button = QPushButton("Save")
new_button = PrimaryButton("Save")

# Replace existing QGroupBox
old_group = QGroupBox("Settings")
new_panel = Card("Settings")

# Replace existing QFormLayout
old_form = QFormLayout()
new_form = SimpleFormGroup()
```

### With Design System

```python
# Apply theme
from ui.theme_loader import apply_theme_to_app
apply_theme_to_app(app)

# Use design tokens
from ui.design_tokens import get_tokens
tokens = get_tokens()
```

## 🐛 Troubleshooting

### Common Issues

1. **QApplication not created**: Make sure to create QApplication before creating widgets
2. **Styling not applied**: Ensure theme is loaded with `apply_theme_to_app()`
3. **Layout warnings**: These are normal and don't affect functionality

### Debug Mode

```python
# Enable debug output
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📈 Performance

- Components are lightweight and efficient
- Styling is applied via CSS for better performance
- Minimal memory footprint
- Fast rendering and updates

## 🔮 Future Enhancements

- More button variants (icon-only, floating action)
- Advanced form validation
- Animation support
- Theme customization
- Mobile-specific components

## 📄 License

Part of the Voice Analysis Tool project. See main project license for details.
