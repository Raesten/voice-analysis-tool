# Testing Guide

This document describes how to run tests for the Voice Analysis Tool project.

## Setup

1. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

## Running Tests

### Using Make (Recommended)
```bash
# Run tests with default configuration
make test

# Run tests with verbose output
make test-verbose

# Run tests with coverage report
make test-coverage

# Clean test artifacts
make clean-test
```

### Using Python Script
```bash
# Run the test runner script
python scripts/run_tests.py
```

### Using pytest directly
```bash
# Basic test run
pytest -q --maxfail=1 --disable-warnings --cov=. tests/ test_*.py

# With HTML coverage report
pytest -q --maxfail=1 --disable-warnings --cov=. --cov-report=html tests/ test_*.py
```

## Test Configuration

- **Quiet mode**: `-q` - minimal output
- **Max failures**: `--maxfail=1` - stop after first failure
- **No warnings**: `--disable-warnings` - suppress warning messages
- **Coverage**: `--cov=.` - measure code coverage for the entire project
- **Test discovery**: Automatically finds tests in `tests/` directory and `test_*.py` files

## Test Structure

Tests are organized as follows:
- `tests/` - Main test directory
- `test_*.py` - Test files in the root directory
- Tests follow pytest naming conventions

## Coverage Reports

After running tests with coverage, you can view detailed HTML reports in the `htmlcov/` directory:
```bash
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
```

## Test Markers

The project uses pytest markers for different test types:
- `@pytest.mark.unit` - Unit tests
- `@pytest.mark.integration` - Integration tests  
- `@pytest.mark.gui` - GUI tests requiring Qt
- `@pytest.mark.slow` - Slow running tests
- `@pytest.mark.audio` - Tests requiring audio processing

Run specific test types:
```bash
pytest -m unit  # Run only unit tests
pytest -m "not slow"  # Skip slow tests
```
