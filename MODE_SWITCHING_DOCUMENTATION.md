# Research vs Clinical Mode Toggle Documentation

## Overview

The Voice Analysis Tool now includes a comprehensive Research vs Clinical mode toggle that adjusts the interface for different use cases. This feature allows users to switch between a detailed research interface and a streamlined clinical interface.

## Features

### Mode Selection
- **Location**: Settings tab (⚙️ Settings)
- **Control**: Dropdown menu with "Clinical Mode" and "Research Mode" options
- **Persistence**: Mode selection is maintained during the session

### Clinical Mode
Clinical mode provides a streamlined interface focused on essential information for voice therapy practitioners:

#### Key Features:
- **Simplified Metrics**: Raw numerical values are replaced with clinical interpretations
- **Clinical Interpretations**: Automatic generation of clinical assessment text
- **Essential Visualizations**: Limited to basic waveform and spectrogram views
- **User-Friendly Labels**: Clear, non-technical language
- **Clinical Notes**: Dedicated panel for clinical observations

#### Example Clinical Interpretations:
- Instead of "Jitter: 0.0045", shows "Moderate stability"
- Instead of "Spectral Centroid: 1450.8 Hz", shows "Balanced timbre"
- Instead of raw pitch values, shows "Pitch within normal range"

#### Clinical Interpretation Panel:
The clinical interpretation panel provides:
- Voice analysis summary
- Clinical observations
- Treatment recommendations
- Progress tracking notes

### Research Mode
Research mode provides full detail and flexibility for researchers and advanced users:

#### Key Features:
- **Detailed Metrics**: Complete numerical values with precision
- **Advanced Visualizations**: Full spectrogram, formant analysis, and advanced plots
- **Export Capabilities**: Save plots and data for further analysis
- **Parameter Controls**: Adjust analysis parameters
- **Debug Information**: Access to intermediate analysis steps
- **Comprehensive Data**: All available metrics and classifications

#### Research-Specific Controls:
- Advanced spectrogram viewer
- Plot export functionality
- Analysis parameter editor
- Detailed numerical displays
- Full visualization options

## Implementation Details

### UI Components

#### Settings Tab Updates
```python
# Mode selection dropdown
self.mode_combo = QComboBox()
self.mode_combo.addItems(["Clinical Mode", "Research Mode"])
self.mode_combo.currentTextChanged.connect(self.on_mode_changed)

# Mode descriptions
self.mode_description = QLabel()
self.research_features_info = QLabel()
```

#### Analysis Widget Updates
The `ExerciseAnalysisWidget` class has been enhanced with:
- Mode-aware display logic
- Clinical interpretation generation
- Dynamic control visibility
- Simplified vs detailed metric display

### Key Methods

#### Mode Switching
```python
def on_mode_changed(self, mode_text):
    """Handle mode selection change."""
    self.research_mode = (mode_text == "Research Mode")
    self.update_analysis_widgets_for_mode()
```

#### Clinical Interpretation
```python
def update_clinical_interpretation(self):
    """Generate clinical interpretation based on analysis results."""
    # Analyzes pitch, intensity, voice quality
    # Generates clinical observations
    # Provides treatment recommendations
```

#### Widget Updates
```python
def update_for_mode(self, research_mode):
    """Update widget display based on mode."""
    # Show/hide research controls
    # Update visualization options
    # Adjust metric display format
```

## Usage Examples

### Switching Modes
1. Open the Voice Analysis Tool
2. Navigate to the Settings tab (⚙️ Settings)
3. Use the "Interface Mode" dropdown to select:
   - "Clinical Mode" for streamlined interface
   - "Research Mode" for detailed analysis
4. The interface updates immediately

### Clinical Mode Workflow
1. Record voice samples using the exercise tabs
2. View simplified metrics and clinical interpretations
3. Read the clinical interpretation panel for assessment
4. Use the streamlined visualizations for basic analysis

### Research Mode Workflow
1. Record voice samples using the exercise tabs
2. Access detailed numerical metrics
3. Use advanced visualizations and spectrograms
4. Export plots and data for further analysis
5. Adjust analysis parameters as needed

## Technical Specifications

### Mode-Specific Display Logic

#### Clinical Mode Display
- **Pitch**: "Low pitch range - may indicate depressive affect"
- **Intensity**: "Soft voice - possible vocal weakness"
- **Voice Quality**: "High instability - voice quality issues"
- **Spectral**: "Dull timbre" instead of "1450.8 Hz"

#### Research Mode Display
- **Pitch**: "185.3 Hz (Low pitch - possible depression indicator)"
- **Intensity**: "65.2 dB (Soft voice - possible depressive affect)"
- **Voice Quality**: "0.0045 (High instability - voice quality issues)"
- **Spectral**: "1450.8 Hz" with detailed analysis

### Visualization Options

#### Clinical Mode
- Waveform + Pitch
- Basic Spectrogram

#### Research Mode
- Waveform + Pitch
- Spectrogram
- Formant Analysis
- Advanced Spectrogram (separate window)
- Export capabilities

## Testing

### Test Scripts
- `test_mode_switching.py`: Automated tests for mode switching functionality
- `demo_mode_switching.py`: Interactive demo showing mode differences

### Manual Testing Checklist
- [ ] Mode toggle works in Settings tab
- [ ] Analysis widgets update when mode changes
- [ ] Clinical interpretations appear only in Clinical mode
- [ ] Research controls appear only in Research mode
- [ ] Visualization options change based on mode
- [ ] Metric displays show appropriate level of detail
- [ ] Mode persistence during session

## Future Enhancements

### Potential Improvements
1. **Mode-Specific Export Formats**: Different export options for each mode
2. **Customizable Clinical Templates**: Allow customization of clinical interpretations
3. **Mode-Specific Reports**: Generate different report formats
4. **Advanced Parameter Profiles**: Save different parameter sets for different modes
5. **Mode-Specific Help**: Context-sensitive help based on current mode

### Integration Opportunities
1. **User Preferences**: Remember user's preferred mode
2. **Session Templates**: Pre-configure sessions for specific modes
3. **Batch Processing**: Apply mode settings to multiple sessions
4. **API Integration**: Mode-aware API endpoints

## Troubleshooting

### Common Issues
1. **Mode not switching**: Check if analysis widgets have `update_for_mode` method
2. **Clinical interpretations not showing**: Ensure in Clinical mode and have analysis data
3. **Research controls not visible**: Verify in Research mode
4. **Visualization options limited**: Check current mode setting

### Debug Information
- Mode state is stored in `self.research_mode` boolean
- Analysis widgets check mode in `update_for_mode()` method
- Clinical interpretations generated in `update_clinical_interpretation()`

## Conclusion

The Research vs Clinical mode toggle provides a flexible interface that adapts to different user needs. Clinical users get a streamlined, interpretation-focused interface, while researchers get full access to detailed metrics and advanced analysis tools. This dual-mode approach makes the tool accessible to both clinical practitioners and research professionals.
