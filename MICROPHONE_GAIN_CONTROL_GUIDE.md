# Microphone Gain Control Integration Guide

## Overview

This guide documents the implementation of system native microphone gain control access in the Voice Analysis Tool application. The feature allows users to control their system's microphone gain settings directly from within the application.

## Features Implemented

### 🎤 Core Functionality
- **Cross-platform microphone gain control** (Windows, macOS, Linux)
- **Real-time microphone level monitoring** with visual feedback
- **Device selection and management**
- **Automatic Gain Control (AGC) integration**
- **System audio settings access**

### 🖥️ User Interface Components
- **Microphone Settings Dialog** - Accessible from main application menu
- **Microphone Control Widget** - Reusable component for gain control
- **Session Wizard Integration** - Microphone setup step
- **Real-time Level Meter** - Visual feedback during recording

## Technical Implementation

### 1. Core Module: `microphone_system.py`

**Location**: `core/audio/microphone_system.py`

**Key Features**:
- Cross-platform microphone gain control
- Device enumeration and selection
- System audio settings integration
- Real-time monitoring capabilities

**Platform Support**:
- **Windows**: PowerShell-based volume control
- **macOS**: AppleScript-based system preferences access
- **Linux**: ALSA/PulseAudio integration

**Key Methods**:
```python
# Get/set microphone gain
get_microphone_gain(device_id=None) -> float
set_microphone_gain(gain, device_id=None) -> bool

# Device management
get_available_devices() -> List[Dict]
get_default_device() -> Dict
set_default_device(device_id) -> bool

# System integration
open_system_audio_settings() -> bool
get_system_info() -> Dict
```

### 2. UI Component: `microphone_control.py`

**Location**: `newui/primitives/microphone_control.py`

**Components**:
- `MicrophoneGainSlider` - Custom gain control slider
- `MicrophoneLevelMeter` - Real-time level visualization
- `MicrophoneControlWidget` - Main control interface

**Features**:
- Visual gain control with percentage display
- Real-time level monitoring with color coding
- Device selection dropdown
- AGC toggle control
- System settings access button

### 3. Audio Recorder Integration

**Location**: `core/audio/recorder.py`

**Enhancements**:
- System microphone gain integration
- Real-time level monitoring with system gain
- Device selection support
- AGC with system gain awareness

**New Methods**:
```python
# System gain control
set_use_system_gain(use_system: bool)
get_system_microphone_gain() -> float
set_system_microphone_gain(gain: float) -> bool

# Device management
get_available_microphones() -> List[Dict]
set_microphone_device(device_id: int) -> bool
```

### 4. Main Application Integration

**Location**: `newui/app.py`

**New Features**:
- Microphone Settings menu item
- Microphone Settings button on main interface
- Settings dialog with full control interface
- Integration with existing audio system

### 5. Session Wizard Integration

**Location**: `newui/session_wizard/microphone_setup_step.py`

**Features**:
- Pre-session microphone configuration
- Microphone testing functionality
- Visual level monitoring during setup
- Configuration validation

## Usage Guide

### Accessing Microphone Settings

#### Method 1: Main Application Menu
1. Open the Voice Analysis Tool
2. Go to **Tools** → **Microphone Settings**
3. Configure your microphone settings
4. Click **OK** to save

#### Method 2: Main Interface Button
1. Click the **🎤 Microphone Settings** button on the main screen
2. Adjust settings as needed
3. Save configuration

#### Method 3: Session Wizard
1. Start a new session
2. Complete the microphone setup step
3. Test and configure your microphone
4. Proceed to recording

### Microphone Control Interface

#### Device Selection
- **Dropdown Menu**: Select from available microphone devices
- **Refresh Button**: Update device list
- **Default Device**: Automatically detects system default

#### Gain Control
- **Slider**: Adjust microphone gain (0-100%)
- **Real-time Display**: Shows current gain percentage
- **System Integration**: Controls actual system microphone gain

#### Level Monitoring
- **Visual Meter**: Real-time audio level display
- **Color Coding**: 
  - Green: Good level (0-70%)
  - Yellow: High level (70-90%)
  - Red: Very high level (90-100%)
- **Peak Indicator**: Shows peak levels with decay

#### Advanced Features
- **AGC Toggle**: Enable/disable automatic gain control
- **System Settings**: Open native system audio settings
- **Test Function**: Test microphone functionality

## Platform-Specific Implementation

### Windows
- **Method**: PowerShell commands for volume control
- **Fallback**: Windows API via ctypes
- **Settings**: Windows Sound settings panel

### macOS
- **Method**: AppleScript for system preferences
- **Fallback**: System profiler integration
- **Settings**: macOS Sound preferences

### Linux
- **Primary**: PulseAudio (pactl commands)
- **Fallback**: ALSA (amixer commands)
- **Settings**: Various audio control panels

## Testing

### Test Script
**Location**: `test_microphone_gain.py`

**Features**:
- Standalone microphone gain testing
- System information display
- Gain control demonstration
- Device management testing

**Usage**:
```bash
python test_microphone_gain.py
```

### Integration Testing
1. **Device Detection**: Verify all microphones are detected
2. **Gain Control**: Test gain adjustment functionality
3. **Level Monitoring**: Verify real-time level display
4. **System Integration**: Test system settings access
5. **Cross-platform**: Test on different operating systems

## Configuration Options

### Microphone System Settings
```python
# Enable/disable system gain control
recorder.set_use_system_gain(True)

# Set specific gain value
recorder.set_system_microphone_gain(0.75)  # 75%

# Select microphone device
recorder.set_microphone_device(device_id)
```

### AGC Configuration
```python
# Enable AGC
recorder.set_agc_enabled(True)

# Set target level
recorder.set_agc_target_level(0.7)  # 70%

# Set sensitivity
recorder.set_agc_sensitivity(0.1)  # Slow response
```

## Troubleshooting

### Common Issues

#### 1. No Microphones Detected
- **Check**: Audio drivers are installed
- **Verify**: Microphone is connected and enabled
- **Try**: Refresh device list

#### 2. Gain Control Not Working
- **Check**: Application has audio permissions
- **Verify**: System audio settings are accessible
- **Try**: Restart application

#### 3. Level Meter Not Updating
- **Check**: Microphone is selected and active
- **Verify**: Audio input is working
- **Try**: Test microphone functionality

#### 4. System Settings Won't Open
- **Windows**: Check PowerShell execution policy
- **macOS**: Verify accessibility permissions
- **Linux**: Install required audio tools (pactl, amixer)

### Debug Information
Enable debug output by setting:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Future Enhancements

### Planned Features
- **Preset Management**: Save/load microphone configurations
- **Profile System**: Different settings for different users
- **Advanced AGC**: More sophisticated automatic gain control
- **Audio Quality Metrics**: Real-time quality assessment
- **Calibration Tools**: Microphone calibration utilities

### Integration Opportunities
- **Voice Analysis**: Use gain data in analysis algorithms
- **Session Management**: Store microphone settings per session
- **Reporting**: Include microphone configuration in reports
- **Clinical Workflow**: Integrate with clinical assessment tools

## API Reference

### MicrophoneSystemSettings Class

```python
class MicrophoneSystemSettings(QObject):
    # Signals
    gain_changed = pyqtSignal(float)
    device_changed = pyqtSignal(str)
    settings_updated = pyqtSignal(dict)
    
    # Core methods
    def get_microphone_gain(self, device_id=None) -> float
    def set_microphone_gain(self, gain, device_id=None) -> bool
    def get_available_devices(self) -> List[Dict]
    def get_default_device(self) -> Dict
    def set_default_device(self, device_id) -> bool
    def open_system_audio_settings(self) -> bool
    def get_system_info(self) -> Dict
```

### MicrophoneControlWidget Class

```python
class MicrophoneControlWidget(QGroupBox):
    # Signals
    gain_changed = pyqtSignal(float)
    device_changed = pyqtSignal(str)
    settings_opened = pyqtSignal()
    
    # Methods
    def get_current_gain(self) -> float
    def set_gain(self, gain) -> None
    def get_current_device(self) -> int
    def update_level(self, level) -> None
    def cleanup(self) -> None
```

## Conclusion

The microphone gain control integration provides comprehensive access to system microphone settings with a user-friendly interface. The implementation is cross-platform compatible and integrates seamlessly with the existing voice analysis workflow.

For technical support or feature requests, please refer to the main project documentation or contact the development team.
