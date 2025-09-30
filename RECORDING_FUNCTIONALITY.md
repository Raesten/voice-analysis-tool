# Audio Recording Functionality

## Overview

The Voice Analysis Tool now includes comprehensive audio recording functionality for all four vocal exercises. Each exercise tab has dedicated recording controls that allow users to record, stop, and play back audio recordings.

## Features Implemented

### 🎤 Recording Controls
- **Record Button**: Starts recording for each exercise
- **Stop Button**: Stops recording and saves to WAV file
- **Play Button**: Plays back the recorded audio
- **Visual Feedback**: Real-time status updates and duration display

### 📁 File Management
- **Unique Filenames**: Each recording gets a timestamped filename
- **Organized Storage**: All recordings saved to `recordings/` directory
- **Format**: WAV files at 44.1 kHz, mono, 16-bit

### 🎯 Exercise-Specific Recording
- **Glissando**: `recordings/glissando_YYYYMMDD_HHMMSS.wav`
- **Core Tone**: `recordings/core_tone_YYYYMMDD_HHMMSS.wav`
- **Song**: `recordings/song_YYYYMMDD_HHMMSS.wav`
- **Improvisation**: `recordings/improvisation_YYYYMMDD_HHMMSS.wav`

## Technical Implementation

### Core Components

#### 1. SimpleRecorder Class (`audio/recording_utils.py`)
```python
class SimpleRecorder:
    def start_recording(self, filename)
    def stop_recording(self)
    def is_currently_recording(self)
    def get_recording_duration(self)
    def get_audio_data(self)
```

#### 2. Recording Methods in MainWindow
- `record_glissando()` - Start glissando recording
- `record_core_tone()` - Start core tone recording
- `record_song()` - Start song recording
- `record_improvisation()` - Start improvisation recording
- `stop_recording()` - Stop current recording
- `play_glissando()` - Play glissando recording
- `play_core_tone()` - Play core tone recording
- `play_song()` - Play song recording
- `play_improvisation()` - Play improvisation recording

#### 3. UI State Management
- **Recording State**: Buttons enabled/disabled based on recording status
- **Visual Feedback**: Status labels show recording progress
- **Duration Display**: Real-time duration updates during recording

## Usage Instructions

### Recording Audio
1. **Select Exercise Tab**: Choose Glissando, Core Tone, Song, or Improvisation
2. **Click Record**: Press the "🎤 Record [Exercise]" button
3. **Speak/Sing**: Perform the vocal exercise
4. **Stop Recording**: Press the "⏹ Stop Recording" button
5. **Save Confirmation**: A dialog will confirm the recording was saved

### Playing Back Audio
1. **Select Exercise Tab**: Go to the tab with your recording
2. **Click Play**: Press the "▶ Play" button
3. **Audio Playback**: The recorded audio will play through speakers

### File Management
- **Location**: All recordings are saved in the `recordings/` directory
- **Naming**: Files are automatically named with exercise type and timestamp
- **Format**: Standard WAV files compatible with most audio software

## Recording Specifications

### Audio Parameters
- **Sample Rate**: 44.1 kHz
- **Channels**: Mono (1 channel)
- **Bit Depth**: 16-bit
- **Format**: WAV (uncompressed)

### File Naming Convention
```
recordings/{exercise_name}_{YYYYMMDD_HHMMSS}.wav
```

Examples:
- `recordings/glissando_20240927_142354.wav`
- `recordings/core_tone_20240927_142401.wav`
- `recordings/song_20240927_142408.wav`
- `recordings/improvisation_20240927_142415.wav`

## Error Handling

### Common Issues and Solutions

#### 1. "No Recording" Error
- **Cause**: Trying to play before recording
- **Solution**: Record audio first, then play

#### 2. "Recording Error" Dialog
- **Cause**: Audio device issues or permissions
- **Solution**: Check microphone permissions and audio device settings

#### 3. "Failed to Save Recording"
- **Cause**: Disk space or permission issues
- **Solution**: Check disk space and write permissions for recordings directory

#### 4. GUI Freezing During Recording
- **Cause**: Recording blocking the main thread
- **Solution**: Recording runs in separate thread (already implemented)

## Testing

### Automated Tests
- `test_recording.py` - Comprehensive recording functionality test
- `test_simple_recording.py` - Basic recording test without GUI

### Manual Testing
1. Run the application: `python3 main.py`
2. Test each exercise tab recording
3. Verify WAV files are created in `recordings/` directory
4. Test playback functionality
5. Check file sizes (should be > 0 bytes)

## Future Enhancements

### Planned Features
- **Waveform Display**: Real-time waveform visualization during recording
- **Level Meter**: Input level monitoring
- **Recording Quality**: Configurable sample rates and bit depths
- **Batch Recording**: Record multiple exercises in sequence
- **Audio Analysis**: Automatic analysis after recording

### Technical Improvements
- **Audio Compression**: Support for compressed formats (MP3, OGG)
- **Cloud Storage**: Optional cloud backup of recordings
- **Session Management**: Integration with session management system
- **Metadata**: Recording metadata (duration, quality, etc.)

## Troubleshooting

### Audio Device Issues
- Check microphone permissions in system settings
- Verify audio device is connected and working
- Test with external audio application first

### File System Issues
- Ensure `recordings/` directory exists and is writable
- Check available disk space
- Verify file permissions

### Performance Issues
- Close other audio applications
- Check system resources
- Restart the application if needed

---

The recording functionality is now fully implemented and ready for use. Users can record high-quality audio for all four vocal exercises with intuitive controls and reliable file management.
