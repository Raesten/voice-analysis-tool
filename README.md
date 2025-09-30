# Voice Analysis Tool

A comprehensive voice analysis application built with Python and PyQt5, designed for acoustic analysis, session management, and report generation. This tool leverages Praat (via parselmouth) and librosa for accurate voice analysis, making it suitable for both research and clinical applications.

## Features

### 🎤 Audio Recording & Playback
- Real-time audio recording with level monitoring
- High-quality audio playback with controls
- Support for multiple audio formats (WAV, MP3, FLAC)
- Configurable sample rates and audio parameters

### 📊 Comprehensive Voice Analysis
- **Fundamental Frequency (Pitch) Analysis**: Mean F0, F0 range, voicing ratio, pitch stability
- **Formant Analysis**: F1-F5 formant frequencies and ratios
- **Voice Quality Assessment**: Jitter, shimmer, and composite quality scores
- **Intensity Analysis**: Loudness measurements and dynamics
- **Spectral Features**: Spectral centroid, rolloff, MFCC coefficients
- **Rhythm Analysis**: Onset detection, tempo estimation, timing patterns

### 📁 Session Management
- Create and manage multiple analysis sessions
- Patient/subject identification and tracking
- Session notes and tagging system
- Load and save session data
- Session comparison and history

### 📄 Report Generation
- **PDF Reports**: Professional reports with charts and analysis results
- **CSV Export**: Raw data export for further statistical analysis
- **Visualizations**: Waveforms, spectrograms, pitch contours, formant spaces
- **Interdisciplinary-friendly**: Clear, non-technical summaries for diverse teams

### 🖥️ Modern GUI
- Clean, intuitive PyQt5 interface
- Real-time audio visualization
- Tabbed interface for organized workflow
- Customizable analysis parameters
- Progress indicators for long operations

## Installation

### Prerequisites
- Python 3.8 or higher
- Git (for version control)

### Setup Instructions

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd voice-analysis-tool
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify installation**:
   ```bash
   python main.py
   ```

### Dependencies

The application requires the following Python packages:

- **PyQt5**: GUI framework
- **praat-parselmouth**: Python interface to Praat for voice analysis
- **librosa**: Audio and music analysis
- **sounddevice**: Audio recording and playback
- **numpy & scipy**: Scientific computing
- **matplotlib**: Data visualization
- **pandas**: Data manipulation
- **reportlab**: PDF report generation

## Usage

### Starting the Application

```bash
python main.py
```

### Basic Workflow

1. **Create a New Session**:
   - Go to the "Sessions" tab
   - Click "New Session"
   - Enter session details (name, patient ID, description)

2. **Record Audio**:
   - Switch to the "Recording" tab
   - Click "Record" to start recording
   - Monitor the input level meter
   - Click "Stop" when finished

3. **Analyze Recording**:
   - Click "Analyze" to perform voice analysis
   - View results in the "Analysis" tab
   - Examine detailed metrics and visualizations

4. **Generate Reports**:
   - Go to the "Reports" tab
   - Click "Generate PDF Report" for a comprehensive report
   - Use "Export CSV Data" for raw data export

### Advanced Features

#### Session Management
- **Load Existing Sessions**: Use "Load Session" to open previously saved sessions
- **Session Comparison**: Compare multiple recordings within a session
- **Patient Tracking**: Use patient IDs to organize sessions by subject

#### Analysis Customization
- **Parameter Adjustment**: Modify analysis parameters in the settings
- **Multiple Recordings**: Add multiple recordings to a single session
- **Batch Analysis**: Analyze all recordings in a session at once

#### Data Export
- **PDF Reports**: Professional reports suitable for sharing
- **CSV Data**: Raw numerical data for statistical analysis
- **Session Backup**: Complete session data export/import

## Project Structure

```
voice-analysis-tool/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── .gitignore             # Git ignore rules
├── audio/                 # Audio processing modules
│   ├── __init__.py
│   ├── recorder.py        # Audio recording functionality
│   └── player.py          # Audio playback functionality
├── analysis/              # Voice analysis modules
│   ├── __init__.py
│   └── voice_analyzer.py  # Core analysis algorithms
├── session/               # Session management
│   ├── __init__.py
│   └── session_manager.py # Session data structures
├── ui/                    # User interface modules
│   ├── __init__.py
│   ├── main_window.py     # Main application window
│   ├── audio_widgets.py   # Audio visualization widgets
│   └── analysis_widgets.py # Analysis result widgets
├── report/                # Report generation
│   ├── __init__.py
│   └── pdf_generator.py   # PDF report creation
├── recordings/            # Audio file storage
├── sessions/              # Session data storage
└── reports/               # Generated reports
```

## Technical Details

### Analysis Methods
- **Pitch Extraction**: Praat's autocorrelation method for robust F0 detection
- **Formant Analysis**: Burg's method for accurate formant frequency estimation
- **Voice Quality**: Praat-based jitter and shimmer calculations
- **Spectral Analysis**: librosa-based spectral feature extraction
- **Rhythm Analysis**: Onset detection and timing pattern analysis

### Audio Specifications
- **Sample Rate**: 44.1 kHz (configurable)
- **Channels**: Mono (stereo support available)
- **Bit Depth**: 16-bit (configurable)
- **Format**: WAV (primary), MP3, FLAC support

### Performance Considerations
- **Real-time Processing**: Optimized for real-time audio recording
- **Memory Management**: Efficient handling of large audio files
- **Analysis Speed**: Parallel processing where possible
- **Storage**: Compressed session data storage

## Troubleshooting

### Common Issues

1. **Audio Device Not Found**:
   - Check microphone permissions
   - Verify audio device is connected
   - Try different audio backends (sounddevice vs PyAudio)

2. **Analysis Errors**:
   - Ensure audio file is not corrupted
   - Check that audio contains voiced speech
   - Verify Praat installation (for parselmouth)

3. **GUI Issues**:
   - Update PyQt5 to latest version
   - Check display scaling settings
   - Verify graphics drivers

4. **Memory Issues**:
   - Reduce audio file size
   - Close other applications
   - Increase system memory

### Getting Help

- Check the application logs in the `logs/` directory
- Verify all dependencies are correctly installed
- Ensure audio files are in supported formats
- Check system audio permissions

## Contributing

### Development Setup

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

### Code Style

- Follow PEP 8 guidelines
- Use type hints where appropriate
- Document functions and classes
- Write clear commit messages

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- **Praat**: For robust voice analysis algorithms
- **librosa**: For comprehensive audio analysis tools
- **PyQt5**: For the modern GUI framework
- **parselmouth**: For Python-Praat integration

## Version History

- **v1.0.0**: Initial release with core functionality
  - Audio recording and playback
  - Comprehensive voice analysis
  - Session management
  - PDF report generation
  - Modern PyQt5 interface

## Future Enhancements

- [ ] Real-time analysis during recording
- [ ] Advanced visualization options
- [ ] Plugin system for custom analyses
- [ ] Cloud storage integration
- [ ] Mobile app companion
- [ ] Machine learning-based voice classification
- [ ] Multi-language support
- [ ] Advanced statistical analysis tools

---

For questions, issues, or contributions, please refer to the project repository or contact the development team.
