"""
Test configuration and fixtures for UI tests.

This module provides common fixtures and configuration for pytest-qt tests.
"""

import pytest
import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt


@pytest.fixture(scope="session")
def qt_app():
    """Create a QApplication instance for the test session."""
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
    yield app
    # Cleanup is handled by pytest-qt


@pytest.fixture
def qtbot_session(qt_app):
    """Provide a qtbot instance for the session."""
    from pytestqt.qtbot import QtBot
    return QtBot(qt_app)


@pytest.fixture
def test_mode():
    """Enable test mode for UI components."""
    os.environ['TEST_MODE'] = '1'
    yield
    if 'TEST_MODE' in os.environ:
        del os.environ['TEST_MODE']


@pytest.fixture
def sample_audio_data():
    """Provide sample audio data for testing."""
    import numpy as np
    
    # Generate 1 second of test audio at 44.1kHz
    sample_rate = 44100
    duration = 1.0
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    # Generate a simple sine wave with some noise
    frequency = 440  # A4 note
    audio_data = 0.3 * np.sin(2 * np.pi * frequency * t)
    audio_data += 0.1 * np.random.normal(0, 1, len(audio_data))
    
    return audio_data


@pytest.fixture
def mock_audio_file(tmp_path):
    """Create a mock WAV file for testing."""
    import wave
    import numpy as np
    
    # Create a simple test audio file
    sample_rate = 44100
    duration = 1.0
    t = np.linspace(0, duration, int(sample_rate * duration))
    audio_data = (0.3 * np.sin(2 * np.pi * 440 * t) * 32767).astype(np.int16)
    
    # Save as WAV file
    wav_file = tmp_path / "test_audio.wav"
    with wave.open(str(wav_file), 'w') as wav:
        wav.setnchannels(1)  # Mono
        wav.setsampwidth(2)  # 16-bit
        wav.setframerate(sample_rate)
        wav.writeframes(audio_data.tobytes())
    
    return str(wav_file)


@pytest.fixture
def mock_analysis_results():
    """Provide mock analysis results for testing."""
    return {
        'duration': 1.0,
        'rms_level': 0.3,
        'peak_level': 0.5,
        'sample_rate': 44100,
        'samples': 44100,
        'pitch_stability_score': 85.0,
        'breath_control_score': 78.0,
        'tone_quality_score': 82.0,
        'core_tone_quality': 'Good'
    }


@pytest.fixture(autouse=True)
def setup_test_environment():
    """Setup test environment before each test."""
    # Set test mode
    os.environ['TEST_MODE'] = '1'
    
    # Mock PyAudio if not available
    try:
        import pyaudio
    except ImportError:
        # Create a mock PyAudio module
        import types
        mock_pyaudio = types.ModuleType('pyaudio')
        mock_pyaudio.PyAudio = type('PyAudio', (), {})
        sys.modules['pyaudio'] = mock_pyaudio
    
    yield
    
    # Cleanup
    if 'TEST_MODE' in os.environ:
        del os.environ['TEST_MODE']


def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "ui: mark test as UI test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as integration test"
    )