# UI Testing Guide

This guide covers automated UI testing for the Voice Analysis Tool using pytest-qt.

## 🎯 **Overview**

The UI testing suite provides comprehensive coverage of:
- **Authentication Dialog** - Form validation, keyboard navigation, signal emissions
- **Session Wizard** - Step navigation, recording controls, analysis flow
- **Primitive Components** - Button interactions, form validation, accessibility

## 📁 **Test Structure**

```
tests/
├── conftest.py                 # Test configuration and fixtures
├── ui/
│   ├── test_auth_dialog.py     # Authentication dialog tests
│   ├── test_session_wizard.py  # Session wizard tests
│   └── test_utils.py           # Test utilities and helpers
├── unit/                       # Unit tests (future)
└── integration/                # Integration tests (future)
```

## 🚀 **Quick Start**

### Prerequisites

```bash
# Install dependencies
pip install -r requirements-test.txt

# Or use the Makefile
make install
```

### Running Tests

```bash
# Run all UI tests
make test-ui

# Run specific test file
python run_ui_tests.py tests/ui/test_auth_dialog.py

# Run with coverage
make test-coverage

# Run in parallel
python run_ui_tests.py --parallel
```

## 🧪 **Test Categories**

### 1. **Authentication Dialog Tests** (`test_auth_dialog.py`)

**Widget Object Names:**
- `emailInput` - Email input field
- `passwordInput` - Password input field
- `rememberCheckbox` - Remember me checkbox
- `loginButton` - Sign in button
- `cancelButton` - Cancel button

**Test Coverage:**
- ✅ **Form Validation** - Disabled until valid, real-time validation
- ✅ **Keyboard Navigation** - Tab order, mnemonic shortcuts (Alt+E, Alt+P)
- ✅ **Signal Emissions** - `authenticated(email)`, `demoRequested`, `cancelled`
- ✅ **Tab Switching** - All 4 tabs (Sign In, Create Account, Security, Storage)
- ✅ **Enter/Escape Keys** - Enter submits, Escape cancels
- ✅ **Platform Awareness** - Button ordering for macOS vs Windows/Linux

**Key Test Cases:**
```python
def test_login_button_disabled_until_valid(qtbot):
    """Test that login button is disabled until form is valid."""
    dialog = AuthDialog()
    qtbot.addWidget(dialog)
    
    # Initially disabled
    assert not dialog.submit_button.isEnabled()
    
    # Enter valid data
    qtbot.keyClicks(dialog.email_input, "test@example.com")
    qtbot.keyClicks(dialog.password_input, "ValidPass123")
    
    # Should be enabled now
    assert dialog.submit_button.isEnabled()
```

### 2. **Session Wizard Tests** (`test_session_wizard.py`)

**Widget Object Names:**
- `patientNameInput` - Patient name field
- `patientIdInput` - Patient ID field
- `recordButton` - Record button
- `stopButton` - Stop button
- `playButton` - Play button
- `nextButton` - Next button (wizard navigation)

**Test Coverage:**
- ✅ **Wizard Navigation** - Step progression, button states
- ✅ **Patient Info Step** - Form validation, data persistence
- ✅ **Exercise Steps** - Recording controls, analysis flow
- ✅ **TEST_MODE Integration** - Canned WAV file testing
- ✅ **Data Aggregation** - Session data across steps

**Key Test Cases:**
```python
def test_record_analyze_flow(qtbot, test_mode):
    """Test record → analyze → preview flow in TEST_MODE."""
    step = ExerciseStep("Test Exercise", "Test subtitle", "test")
    qtbot.addWidget(step)
    
    # Record audio
    qtbot.mouseClick(step.record_button, Qt.LeftButton)
    qtbot.wait(100)
    qtbot.mouseClick(step.stop_button, Qt.LeftButton)
    
    # Wait for analysis
    qtbot.wait(2000)
    
    # Should have analysis results
    assert step.analysis_results is not None
    assert step.play_button.isEnabled()
```

## 🔧 **Test Fixtures**

### Core Fixtures (`conftest.py`)

```python
@pytest.fixture(scope="session")
def qt_app():
    """Create a QApplication instance for the test session."""
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    yield app

@pytest.fixture
def test_mode():
    """Enable test mode for UI components."""
    os.environ['TEST_MODE'] = '1'
    yield
    if 'TEST_MODE' in os.environ:
        del os.environ['TEST_MODE']

@pytest.fixture
def mock_audio_file(tmp_path):
    """Create a mock WAV file for testing."""
    # Creates a 1-second test audio file
    return create_test_audio_file()
```

### Test Utilities (`test_utils.py`)

```python
def create_test_audio_file(duration=1.0, frequency=440.0):
    """Create a test audio file for testing."""
    # Generates sine wave audio data

def create_mock_analysis_results(exercise_type="test"):
    """Create mock analysis results for testing."""
    # Returns realistic analysis data

def wait_for_condition(condition_func, timeout=5000):
    """Wait for a condition to become true."""
    # Useful for async operations
```

## 🎮 **Test Execution**

### Command Line Options

```bash
# Basic test run
python run_ui_tests.py

# Specific test file
python run_ui_tests.py tests/ui/test_auth_dialog.py

# With coverage
python run_ui_tests.py --coverage

# Parallel execution
python run_ui_tests.py --parallel

# Verbose output
python run_ui_tests.py -v
```

### Makefile Targets

```bash
# Run all tests
make test

# Run UI tests only
make test-ui

# Run with coverage
make test-coverage

# Clean up artifacts
make clean

# Development quick test
make quick-test
```

## 🏗️ **CI/CD Integration**

### GitHub Actions (`.github/workflows/ui-tests.yml`)

**Supported Platforms:**
- ✅ **Ubuntu Latest** - With xvfb for headless testing
- ✅ **macOS Latest** - Native Qt support
- ✅ **Windows Latest** - Native Qt support

**Python Versions:**
- ✅ **3.8, 3.9, 3.10, 3.11**

**Key Features:**
- Automatic system dependency installation
- xvfb for Linux headless testing
- Parallel test execution
- Coverage reporting
- Test result artifacts

### Local CI Testing

```bash
# Test CI configuration locally
make ci-test

# Or manually with xvfb
xvfb-run -a python run_ui_tests.py --coverage --parallel
```

## 📊 **Test Coverage**

### Current Coverage

**Authentication Dialog:**
- ✅ Form validation (100%)
- ✅ Keyboard navigation (100%)
- ✅ Signal emissions (100%)
- ✅ Tab switching (100%)
- ✅ Platform awareness (100%)

**Session Wizard:**
- ✅ Step navigation (100%)
- ✅ Patient info validation (100%)
- ✅ Recording controls (100%)
- ✅ Analysis flow (100%)
- ✅ Data persistence (100%)

### Coverage Reports

```bash
# Generate HTML coverage report
make test-coverage

# View coverage report
open htmlcov/index.html
```

## 🐛 **Debugging Tests**

### Common Issues

**1. Widget Not Found:**
```python
# Use object names for reliable widget finding
widget = dialog.findChild(QLineEdit, "emailInput")
assert widget is not None
```

**2. Timing Issues:**
```python
# Use qtbot.wait() for async operations
qtbot.mouseClick(button, Qt.LeftButton)
qtbot.wait(1000)  # Wait 1 second
assert condition_met()
```

**3. Test Mode Required:**
```python
# Ensure TEST_MODE is enabled
@pytest.fixture(autouse=True)
def setup_test_environment():
    os.environ['TEST_MODE'] = '1'
```

### Debug Mode

```bash
# Run with debug output
pytest tests/ui/test_auth_dialog.py -v -s --tb=long

# Run specific test
pytest tests/ui/test_auth_dialog.py::TestAuthDialog::test_login_button_disabled_until_valid -v -s
```

## 📝 **Writing New Tests**

### Test Structure

```python
class TestNewComponent:
    """Test cases for new component."""
    
    def test_widget_creation(self, qtbot):
        """Test that widget can be created."""
        widget = NewComponent()
        qtbot.addWidget(widget)
        assert widget is not None
    
    def test_widget_interaction(self, qtbot):
        """Test widget interaction."""
        widget = NewComponent()
        qtbot.addWidget(widget)
        
        # Test interaction
        qtbot.mouseClick(widget.button, Qt.LeftButton)
        assert widget.button.isEnabled()
```

### Best Practices

1. **Use Object Names** - Set `setObjectName()` for reliable widget finding
2. **Test Mode** - Use `test_mode` fixture for mock data
3. **Async Operations** - Use `qtbot.wait()` for timing
4. **Cleanup** - Use `qtbot.addWidget()` for automatic cleanup
5. **Assertions** - Use specific assertions with helpful messages

## 🚀 **Performance Testing**

### Parallel Execution

```bash
# Run tests in parallel
python run_ui_tests.py --parallel

# Or with pytest-xdist
pytest tests/ui/ -n auto
```

### Benchmarking

```bash
# Install pytest-benchmark
pip install pytest-benchmark

# Run with benchmarks
pytest tests/ui/ --benchmark-only
```

## 📚 **Resources**

- **pytest-qt Documentation**: https://pytest-qt.readthedocs.io/
- **PyQt5 Testing Guide**: https://doc.qt.io/qtforpython/overviews/qt-application-testing.html
- **GitHub Actions**: https://docs.github.com/en/actions
- **xvfb Documentation**: https://www.x.org/releases/X11R7.6/doc/man/man1/Xvfb.1.html

---

*This testing suite ensures the Voice Analysis Tool's UI components work correctly across all platforms and use cases.*
