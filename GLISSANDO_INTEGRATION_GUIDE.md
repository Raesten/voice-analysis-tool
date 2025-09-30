# GlissandoPage Integration Guide

## Overview

The `GlissandoPage` is a complete, standalone PyQt5 implementation of the Glissando Exercise interface designed for integration into a session wizard. It provides recording, analysis, visualization, and rating functionality with full accessibility support.

## Quick Integration

### 1. Basic Integration

```python
from glissando_page import GlissandoPage

# In your wizard class
def create_glissando_page(self):
    """Create the Glissando Exercise page."""
    page = GlissandoPage()
    
    # Connect to wizard navigation signals
    page.pageCompleteChanged.connect(self.on_page_complete_changed)
    
    return page

def on_page_complete_changed(self, is_complete):
    """Handle page completion status changes."""
    # Enable/disable Next button based on completion
    self.button(QWizard.NextButton).setEnabled(is_complete)
```

### 2. Wizard Page Registration

```python
from PyQt5.QtWidgets import QWizard

class SessionWizard(QWizard):
    def __init__(self):
        super().__init__()
        
        # Add the Glissando page
        self.glissando_page_id = self.addPage(self.create_glissando_page())
        
        # Set page titles
        self.setPageTitle(self.glissando_page_id, "Glissando Exercise")
        self.setPageSubTitle(self.glissando_page_id, "Slide your voice smoothly from low to high pitch")
```

### 3. Data Collection

```python
def collect_wizard_data(self):
    """Collect data from all wizard pages."""
    data = {}
    
    # Get Glissando page data
    glissando_page = self.page(self.glissando_page_id)
    if glissando_page:
        data['glissando'] = glissando_page.getPayload()
    
    return data
```

## API Reference

### Core Methods

#### `isComplete() -> bool`
Returns `True` if the page is complete and ready to proceed.

**Usage:**
```python
if glissando_page.isComplete():
    # Enable Next button
    wizard.button(QWizard.NextButton).setEnabled(True)
```

#### `validatePage() -> bool`
Validates the page data. Always returns `True` (no validation required).

**Usage:**
```python
# Called automatically by QWizard
is_valid = glissando_page.validatePage()
```

#### `getPayload() -> dict`
Returns a dictionary containing all page data.

**Returns:**
```python
{
    # Analysis results (if available)
    'mean_f0': '220.5 Hz',
    'pitch_range': '12.3 semitones',
    'max_f0': '440.2 Hz',
    'mean_db': '-12.3 dB',
    'duration': '5.2 s',
    'spectral_centroid': '2.1 kHz',
    
    # Clinician ratings
    'clinician_ratings': {
        'loudness': 3,
        'richness': 4,
        'breathy_tense': 2,
        'stability': 3
    },
    
    # Metadata
    'exercise_type': 'glissando',
    'page_complete': True,
    'timestamp': '2024-01-15T10:30:45.123456'
}
```

### Signals

#### `pageCompleteChanged(bool)`
Emitted when the page completion status changes.

**Usage:**
```python
glissando_page.pageCompleteChanged.connect(self.on_glissando_complete)

def on_glissando_complete(self, is_complete):
    """Handle Glissando page completion."""
    self.button(QWizard.NextButton).setEnabled(is_complete)
    if is_complete:
        print("Glissando exercise completed successfully!")
```

## Features

### Recording & Analysis
- **Real-time recording** with level meter and elapsed timer
- **TEST_MODE support** for development and testing
- **Automatic analysis** using psychoacoustic analyzer
- **Waveform and pitch contour visualization**

### UI/UX
- **Responsive design** (stacks vertically on narrow screens)
- **Accessibility support** with screen reader compatibility
- **Keyboard shortcuts** (Space for Record/Stop, Enter for Next)
- **Professional styling** with dark-mode support

### Data Management
- **Structured results** using `GlissandoResults` dataclass
- **Clinician ratings** with 1-5 scale sliders
- **Comprehensive payload** for wizard data collection

## Configuration

### Environment Variables

```bash
# Enable test mode (uses bundled audio file)
export TEST_MODE=1

# Disable test mode (uses real microphone)
unset TEST_MODE
```

### Styling

The page automatically loads `glissando.qss` for styling. Customize by modifying the stylesheet:

```css
/* Customize group box appearance */
QGroupBox {
    border-radius: 12px;  /* Change from 8px */
    padding: 16px;        /* Change from 12px */
}

/* Customize button appearance */
QPushButton {
    min-height: 36px;     /* Change from 32px */
}
```

## Testing

### Running Tests

```bash
# Run all GlissandoPage tests
python3 -m pytest tests/ui/test_glissando_page.py -v

# Run specific test
python3 -m pytest tests/ui/test_glissando_page.py::TestGlissandoPage::test_recording_workflow -v
```

### Test Coverage

- ✅ Page initialization and widget presence
- ✅ Complete recording workflow
- ✅ Analysis integration and results display
- ✅ Plot canvas verification
- ✅ Clinician slider interactions
- ✅ Keyboard shortcuts
- ✅ Page completion signals
- ✅ Responsive layout
- ✅ Accessibility features

## Dependencies

### Required Packages

```txt
PyQt5>=5.15.0
numpy>=1.20.0
matplotlib>=3.5.0
soundfile>=0.10.0
pytest-qt>=4.0.0
```

### Optional Packages

```txt
parselmouth>=0.4.0  # For advanced voice analysis
librosa>=0.9.0      # For audio processing
```

## Troubleshooting

### Common Issues

1. **Microphone not working**
   - Check system audio permissions
   - Use `TEST_MODE=1` for development

2. **Analysis errors**
   - Ensure `core.analysis.psychoacoustic_analyzer` is available
   - Check audio file format compatibility

3. **Styling not applied**
   - Verify `glissando.qss` is in the same directory
   - Check file permissions

4. **Tests failing**
   - Ensure `fixtures/sine_gliss.wav` exists
   - Check PyQt5 and pytest-qt installation

### Debug Mode

```python
# Enable debug output
import logging
logging.basicConfig(level=logging.DEBUG)

# Create page with debug info
page = GlissandoPage()
print(f"Page complete: {page.isComplete()}")
print(f"Payload: {page.getPayload()}")
```

## Example Integration

### Complete Wizard Example

```python
from PyQt5.QtWidgets import QWizard, QWizardPage
from glissando_page import GlissandoPage

class VoiceAssessmentWizard(QWizard):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Voice Assessment")
        
        # Add pages
        self.glissando_id = self.addPage(self.create_glissando_page())
        
        # Connect signals
        self.currentIdChanged.connect(self.on_page_changed)
    
    def create_glissando_page(self):
        """Create the Glissando Exercise page."""
        page = GlissandoPage()
        page.pageCompleteChanged.connect(self.on_glissando_complete)
        return page
    
    def on_glissando_complete(self, is_complete):
        """Handle Glissando page completion."""
        self.button(QWizard.NextButton).setEnabled(is_complete)
    
    def on_page_changed(self, page_id):
        """Handle page changes."""
        if page_id == self.glissando_id:
            # Update Next button state
            glissando_page = self.page(self.glissando_id)
            self.button(QWizard.NextButton).setEnabled(glissando_page.isComplete())
    
    def get_session_data(self):
        """Collect all session data."""
        data = {}
        
        # Get Glissando data
        glissando_page = self.page(self.glissando_id)
        if glissando_page:
            data['glissando'] = glissando_page.getPayload()
        
        return data

# Usage
if __name__ == "__main__":
    app = QApplication(sys.argv)
    wizard = VoiceAssessmentWizard()
    wizard.show()
    sys.exit(app.exec_())
```

This integration guide provides everything needed to successfully integrate the GlissandoPage into a PyQt5 wizard application.
