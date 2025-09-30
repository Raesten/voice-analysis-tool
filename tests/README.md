# Test Configuration and Fixtures

This directory contains the test configuration and fixtures for the Voice Analysis Tool project.

## Files

- `conftest.py` - Main test configuration with pytest fixtures
- `test_authentication_dialog.py` - Example test cases for AuthenticationDialog
- `test_metric_classes.py` - Existing test for metric classes

## Fixtures Available

### Core Fixtures

#### `qapp`
- **Scope**: Session
- **Purpose**: Provides a QApplication instance for the entire test session
- **Usage**: Automatically provided by pytest-qt

#### `qtbot`
- **Scope**: Function
- **Purpose**: pytest-qt bot for widget testing and interaction
- **Usage**: Automatically provided by pytest-qt

### Authentication Dialog Fixtures

#### `auth_dialog`
- **Scope**: Function
- **Purpose**: Provides a clean AuthenticationDialog instance
- **Features**:
  - Dialog is shown and ready for interaction
  - Proper cleanup after test
  - Uses temporary QSettings scope

#### `auth_dialog_compact`
- **Scope**: Function
- **Purpose**: Provides a compact mode AuthenticationDialog
- **Features**: Same as `auth_dialog` but in compact mode

#### `auth_dialog_with_parent`
- **Scope**: Function
- **Purpose**: Provides AuthenticationDialog with parent widget
- **Returns**: Tuple of (parent_widget, dialog)

### Utility Fixtures

#### `temporary_settings`
- **Scope**: Function (auto-use)
- **Purpose**: Isolates QSettings for each test
- **Features**:
  - Creates temporary directory for test settings
  - Clears existing settings
  - Automatic cleanup

#### `mock_audio_device`
- **Scope**: Function
- **Purpose**: Provides mock audio device information
- **Returns**: Dictionary with input/output device data

#### `test_data_dir`
- **Scope**: Function
- **Purpose**: Provides temporary directory for test data
- **Features**: Creates subdirectories for recordings, sessions, reports, exports

#### `sample_audio_file`
- **Scope**: Function
- **Purpose**: Provides a sample audio file for testing
- **Returns**: Path to mock audio file

#### `mock_session_data`
- **Scope**: Function
- **Purpose**: Provides mock session data structure
- **Returns**: Dictionary with sample session data

## Usage Examples

### Basic Dialog Testing

```python
def test_dialog_creation(auth_dialog):
    """Test that dialog is created properly."""
    assert auth_dialog.isVisible()
    assert auth_dialog.windowTitle() == "Voice Analysis Tool - Authentication"
```

### Widget Interaction Testing

```python
def test_form_validation(auth_dialog, qtbot):
    """Test form validation with user input."""
    email_input = auth_dialog.findChild(QLineEdit, "emailInput")
    password_input = auth_dialog.findChild(QLineEdit, "passwordInput")
    login_button = auth_dialog.findChild(QPushButton, "loginButton")
    
    # Enter valid email and password
    qtbot.keyClicks(email_input, "test@example.com")
    qtbot.keyClicks(password_input, "password123")
    
    # Login button should be enabled
    assert login_button.isEnabled()
```

### Settings Isolation Testing

```python
def test_settings_isolation(auth_dialog, temporary_settings):
    """Test that settings are properly isolated."""
    # Each test gets its own temporary settings directory
    assert os.path.exists(temporary_settings)
    # Settings won't interfere between tests
```

### Audio Testing

```python
def test_audio_functionality(mock_audio_device, sample_audio_file):
    """Test audio-related functionality."""
    assert len(mock_audio_device['input_devices']) > 0
    assert sample_audio_file.exists()
```

## Test Markers

The configuration automatically adds markers to tests based on their names:

- `@pytest.mark.gui` - Tests that interact with GUI components
- `@pytest.mark.audio` - Tests that involve audio functionality
- `@pytest.mark.slow` - Tests that might take longer to run
- `@pytest.mark.integration` - Integration tests

## Running Tests

### Run all tests
```bash
make test
# or
pytest
```

### Run specific test types
```bash
# Run only GUI tests
pytest -m gui

# Run only audio tests
pytest -m audio

# Skip slow tests
pytest -m "not slow"
```

### Run with coverage
```bash
make test-coverage
# or
pytest --cov=. --cov-report=html
```

## Utility Functions

The conftest.py also provides utility functions for common test operations:

- `wait_for_signal(qtbot, signal, timeout=5000)` - Wait for Qt signals
- `simulate_user_input(qtbot, widget, text, delay=0)` - Simulate typing
- `assert_widget_visible(qtbot, widget, timeout=1000)` - Assert widget visibility
- `assert_widget_enabled(qtbot, widget, timeout=1000)` - Assert widget enabled state

## QSettings Isolation

The `temporary_settings` fixture ensures that:

1. Each test gets its own temporary directory for settings
2. QSettings are cleared before each test
3. Settings don't interfere between tests
4. No real application settings are modified during testing
5. Temporary directories are cleaned up after tests

This prevents test pollution and ensures reliable, repeatable tests.
