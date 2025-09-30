# VS Code Debug Setup Summary

This document summarizes the VS Code debug configuration for PyQt testing with headless mode and test mode enabled.

## 🎯 **VS Code Configuration Files Created**

### **1. `.vscode/launch.json`** - Debug Configurations
- **Pytest current file (qt)**: Run tests for current file with headless mode
- **Pytest current file (qt) - Debug**: Run tests with debugger
- **Pytest all tests (qt)**: Run all tests with headless mode
- **Pytest stable tests (qt)**: Run only stable tests
- **Run main application**: Run main application normally
- **Run main application (test mode)**: Run main application with test mode

### **2. `.vscode/tasks.json`** - VS Code Tasks
- **Run tests on save**: Automatically run tests when files are saved
- **Run all tests (qt)**: Run all tests with headless mode
- **Run stable tests (qt)**: Run only stable tests
- **Run tests with coverage**: Run tests with coverage reporting
- **Run main application**: Run main application
- **Run main application (test mode)**: Run main application with test mode
- **Install dependencies**: Install Python dependencies
- **Generate test audio**: Generate test audio file

### **3. `.vscode/settings.json`** - VS Code Settings
- **Python Configuration**: Pytest enabled, proper interpreter path
- **Linting**: Flake8 enabled with custom configuration
- **Formatting**: Black formatter with custom line length
- **Environment Variables**: QT_QPA_PLATFORM=offscreen, TEST_MODE=1
- **File Exclusions**: Exclude test artifacts and cache files
- **Type Checking**: Basic type checking with PyQt5 support

### **4. `.vscode/keybindings.json`** - Keyboard Shortcuts
- **Ctrl+Shift+T**: Run tests on save
- **Ctrl+Shift+A**: Run all tests (qt)
- **Ctrl+Shift+S**: Run stable tests (qt)
- **Ctrl+Shift+C**: Run tests with coverage
- **Ctrl+Shift+R**: Run main application
- **Ctrl+Shift+D**: Run main application (test mode)
- **F5**: Start debugging current test file
- **Ctrl+F5**: Start without debugging current test file

### **5. `.vscode/run_pytest.py`** - Pytest Runner Script
- **Headless Configuration**: Sets QT_QPA_PLATFORM=offscreen
- **Test Mode**: Sets TEST_MODE=1
- **Environment Setup**: Proper Python path configuration
- **Argument Handling**: Passes through pytest arguments

### **6. `.vscode/test_watcher.py`** - Test Watcher Script
- **File Watching**: Monitors test files for changes
- **Auto-Run**: Automatically runs tests when files are saved
- **Debouncing**: Prevents rapid test execution
- **Headless Mode**: Runs tests with headless configuration

## ✅ **Debug Configurations**

### **Pytest current file (qt)**
```json
{
    "name": "Pytest current file (qt)",
    "type": "python",
    "request": "launch",
    "program": "${workspaceFolder}/.vscode/run_pytest.py",
    "args": [
        "-k",
        "${fileBasenameNoExtension}",
        "-v",
        "--tb=short"
    ],
    "console": "integratedTerminal",
    "cwd": "${workspaceFolder}",
    "env": {
        "QT_QPA_PLATFORM": "offscreen",
        "TEST_MODE": "1",
        "PYTHONPATH": "${workspaceFolder}"
    },
    "justMyCode": false,
    "stopOnEntry": false,
    "python": "${command:python.interpreterPath}"
}
```

### **Pytest current file (qt) - Debug**
```json
{
    "name": "Pytest current file (qt) - Debug",
    "type": "python",
    "request": "launch",
    "program": "${workspaceFolder}/.vscode/run_pytest.py",
    "args": [
        "-k",
        "${fileBasenameNoExtension}",
        "-v",
        "--tb=short",
        "--pdb"
    ],
    "console": "integratedTerminal",
    "cwd": "${workspaceFolder}",
    "env": {
        "QT_QPA_PLATFORM": "offscreen",
        "TEST_MODE": "1",
        "PYTHONPATH": "${workspaceFolder}"
    },
    "justMyCode": false,
    "stopOnEntry": false,
    "python": "${command:python.interpreterPath}"
}
```

## 🚀 **Usage Instructions**

### **Running Tests**

#### **Method 1: Debug Panel**
1. Open VS Code
2. Go to Run and Debug panel (Ctrl+Shift+D)
3. Select "Pytest current file (qt)" from dropdown
4. Click the play button or press F5

#### **Method 2: Keyboard Shortcuts**
- **F5**: Run current test file with debugging
- **Ctrl+F5**: Run current test file without debugging
- **Ctrl+Shift+T**: Run tests on save
- **Ctrl+Shift+A**: Run all tests
- **Ctrl+Shift+S**: Run stable tests
- **Ctrl+Shift+C**: Run tests with coverage

#### **Method 3: Command Palette**
1. Press Ctrl+Shift+P
2. Type "Tasks: Run Task"
3. Select desired task (e.g., "Run tests on save")

#### **Method 4: Terminal**
```bash
# Run all tests
python3 run_tests.py

# Run specific file
python3 run_tests.py --file tests/test_auth_dialog.py

# Run with pattern
python3 run_tests.py --pattern "test_dialog"

# Run stable tests
python3 run_tests.py --stable

# Run with coverage
python3 run_tests.py --coverage

# Run with debugger
python3 run_tests.py --debug
```

### **Test Watcher**
```bash
# Start test watcher
python3 .vscode/test_watcher.py

# The watcher will automatically run tests when test files are saved
```

## 🔧 **Environment Configuration**

### **Headless Mode**
- **QT_QPA_PLATFORM=offscreen**: Ensures Qt runs headless
- **TEST_MODE=1**: Enables test mode for automated testing
- **PYTHONPATH**: Set to workspace root for proper imports

### **Python Configuration**
- **Interpreter**: Uses VS Code's Python interpreter
- **Pytest**: Enabled with custom arguments
- **Linting**: Flake8 with custom configuration
- **Formatting**: Black with 127 character line length

### **File Exclusions**
- **Cache Files**: __pycache__, .pytest_cache
- **Coverage Files**: .coverage, coverage.xml, htmlcov
- **Build Files**: build, dist directories

## 📊 **Test Execution Examples**

### **Running Authentication Dialog Tests**
```bash
# Using VS Code debug configuration
# Select "Pytest current file (qt)" and run

# Using command line
python3 run_tests.py --file tests/test_auth_dialog.py

# Using pytest directly
QT_QPA_PLATFORM=offscreen TEST_MODE=1 python3 -m pytest tests/test_auth_dialog.py -v
```

### **Running Stable Tests**
```bash
# Using VS Code task
# Ctrl+Shift+P -> "Tasks: Run Task" -> "Run stable tests (qt)"

# Using command line
python3 run_tests.py --stable

# Using pytest directly
QT_QPA_PLATFORM=offscreen TEST_MODE=1 python3 -m pytest tests/test_auth_dialog.py tests/test_auth_dialog_signals.py tests/test_smoke_main_minimal.py tests/test_record_analyze_simple.py -v
```

### **Running with Coverage**
```bash
# Using VS Code task
# Ctrl+Shift+P -> "Tasks: Run Task" -> "Run tests with coverage"

# Using command line
python3 run_tests.py --coverage

# Using pytest directly
QT_QPA_PLATFORM=offscreen TEST_MODE=1 python3 -m pytest tests/ --cov=. --cov-report=html --cov-report=term-missing
```

## 🎯 **Key Features**

### **One-Click Debug**
- **F5**: Start debugging current test file
- **Ctrl+F5**: Run current test file without debugging
- **Automatic Configuration**: Headless mode and test mode enabled

### **Test on Save**
- **Automatic**: Tests run when test files are saved
- **Debounced**: Prevents rapid test execution
- **Headless**: Runs with proper headless configuration

### **Multiple Test Levels**
- **Current File**: Run tests for currently open file
- **All Tests**: Run entire test suite
- **Stable Tests**: Run only stable, reliable tests
- **Pattern Matching**: Run tests matching specific patterns

### **Coverage Integration**
- **HTML Reports**: Generated in htmlcov/ directory
- **Terminal Output**: Coverage summary in terminal
- **Artifact Management**: Coverage reports saved as artifacts

## 🚀 **Benefits**

### **For Developers**
- **Fast Feedback**: Quick test execution with one click
- **Debug Support**: Full debugging capabilities for tests
- **Auto-Run**: Tests run automatically on file save
- **Multiple Levels**: Different test execution levels

### **For Testing**
- **Headless Mode**: No display required for testing
- **Test Mode**: Automated testing without user interaction
- **Coverage**: Comprehensive coverage reporting
- **Stable Tests**: Reliable test subset for CI/CD

### **For Development Workflow**
- **Integrated**: Seamless integration with VS Code
- **Configurable**: Customizable settings and shortcuts
- **Efficient**: Optimized for PyQt testing workflow
- **Maintainable**: Clear configuration and documentation

## 📝 **Configuration Files**

### **VS Code Configuration**
- `.vscode/launch.json` - Debug configurations
- `.vscode/tasks.json` - VS Code tasks
- `.vscode/settings.json` - VS Code settings
- `.vscode/keybindings.json` - Keyboard shortcuts

### **Test Scripts**
- `.vscode/run_pytest.py` - Pytest runner script
- `.vscode/test_watcher.py` - Test watcher script
- `run_tests.py` - Command line test runner

### **Test Files**
- `tests/test_auth_dialog.py` - Authentication dialog tests
- `tests/test_auth_dialog_signals.py` - Authentication signal tests
- `tests/test_smoke_main_minimal.py` - Minimal smoke tests
- `tests/test_record_analyze_simple.py` - Simple record-analyze tests

## 🎉 **Key Achievements**

1. **One-Click Debug**: F5 to run current test file with debugging
2. **Test on Save**: Automatic test execution when files are saved
3. **Headless Mode**: Proper headless configuration for all tests
4. **Test Mode**: Automated testing without user interaction
5. **Multiple Levels**: Different test execution levels
6. **Coverage Integration**: Comprehensive coverage reporting
7. **VS Code Integration**: Seamless integration with VS Code
8. **Keyboard Shortcuts**: Quick access to common operations
9. **Command Line Support**: Command line test runner
10. **Test Watcher**: Automatic test execution on file changes

The VS Code debug setup provides a comprehensive testing environment with one-click debug capabilities, automatic test execution, and full headless mode support for PyQt testing. The configuration is optimized for the Voice Analysis Tool's testing workflow and includes multiple test execution levels and coverage reporting.
