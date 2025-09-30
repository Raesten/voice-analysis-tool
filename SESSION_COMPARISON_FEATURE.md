# Session Comparison Feature

## Overview

The Session Comparison feature allows clinicians to track patient progress over time by comparing multiple voice analysis sessions. This feature is essential for monitoring the effectiveness of voice therapy interventions, particularly for patients with depression or other conditions affecting voice quality.

## Key Features

### 1. Session Loading
- **Multiple Session Support**: Load 2 or more sessions for comparison
- **File Dialog**: Easy selection of session JSON files
- **Session Management**: View loaded sessions with metadata
- **Session Information**: Display patient details, dates, and exercise completion status

### 2. Comparison Visualizations

#### Bar Charts
- Side-by-side comparison of metrics between sessions
- Categories: Pitch Metrics, Intensity Metrics, Voice Quality, Clinician Ratings
- Clear visual representation of differences

#### Line Charts
- Progress tracking over time
- Trend analysis for key metrics
- Date-based x-axis for temporal visualization

#### Radar Charts
- Overall voice profile comparison
- Normalized metrics (0-1 scale)
- Multi-dimensional view of voice characteristics

#### Summary Tables
- Text-based comparison of all metrics
- Detailed numerical values
- Easy-to-read format for clinical notes

### 3. Exercise-Specific Analysis
- **All Exercises**: Compare across all vocal exercises
- **Individual Exercises**: Focus on specific exercises (Glissando, Core Tone, Song, Improvisation)
- **Exercise Filtering**: Only compare sessions with data for selected exercises

### 4. Progress Analysis
- **Trend Detection**: Automatic identification of positive/negative trends
- **Key Metrics**: Focus on clinically relevant parameters
- **Progress Summary**: Automated assessment of overall improvement
- **Clinical Indicators**: Based on research findings (e.g., Storm et al.)

## Key Metrics Tracked

### Acoustic Analysis
- **Pitch Metrics**: Mean F0, F0 range, F0 semitones, voicing ratio
- **Intensity Metrics**: Mean intensity, max intensity, intensity range
- **Voice Quality**: Jitter, shimmer, voice stability
- **Spectral Features**: Spectral centroid, formants
- **Timing**: Voice ratio, mean segment length

### Clinician Ratings
- **Loudness**: 1-10 scale (VOIAS methodology)
- **Richness**: Timbre fullness assessment
- **Breathiness/Tension**: Voice quality evaluation
- **Stability**: Consistency and fluctuation
- **Resonance Placement**: Vertical and horizontal positioning

## Clinical Significance

### Positive Progress Indicators
Based on research findings, the following trends indicate improvement:

1. **Pitch Range Expansion**: Increased F0 range suggests more expressive voice
2. **Higher Mean F0**: Indicates increased energy and engagement
3. **Increased Intensity**: Shows improved vocal energy
4. **Reduced Jitter/Shimmer**: Indicates more stable voice production
5. **Higher Clinician Ratings**: Subjective assessment improvements

### Depression Recovery Patterns
The system is designed to detect patterns associated with depression recovery:
- Voice becomes more expressive (expanded pitch range)
- Increased vocal energy (higher intensity)
- More stable voice production (reduced jitter)
- Improved subjective voice quality ratings

## Usage Instructions

### 1. Loading Sessions
1. Navigate to the "📊 Compare Sessions" tab
2. Click "📂 Load Session(s)" button
3. Select multiple session JSON files
4. Sessions will appear in the loaded sessions list

### 2. Generating Comparisons
1. Ensure at least 2 sessions are loaded
2. Select exercise type (All Exercises or specific exercise)
3. Choose chart type (Bar Chart, Line Chart, Radar Chart, or Summary Table)
4. Click "📊 Generate Comparison" button

### 3. Interpreting Results
- **Bar Charts**: Compare specific metrics between sessions
- **Line Charts**: View trends over time
- **Radar Charts**: See overall voice profile changes
- **Summary Tables**: Get detailed numerical comparisons
- **Progress Summary**: Read automated progress assessment

## Technical Implementation

### Architecture
- **SessionComparisonWidget**: Main comparison interface
- **Matplotlib Integration**: Professional chart generation
- **Session Data Model**: Structured data handling
- **Progress Analysis Engine**: Automated trend detection

### Data Flow
1. Load session files using file dialog
2. Parse session data using session_data module
3. Extract comparison metrics for each exercise
4. Generate visualizations using matplotlib
5. Perform trend analysis and progress assessment
6. Display results in scrollable interface

### File Structure
```
ui/analysis_widgets.py          # SessionComparisonWidget class
session/session_data.py         # Session data model
test_session_comparison.py      # Test script
demo_comparison.py              # Demo script
```

## Testing and Demo

### Test Script
Run `python test_session_comparison.py` to:
- Create sample sessions with realistic data
- Test all comparison features
- Verify chart generation
- Validate progress analysis

### Demo Script
Run `python demo_comparison.py` to:
- See before/after comparison example
- Understand clinical significance
- Learn how to use the interface
- View realistic improvement patterns

## Future Enhancements

### Planned Features
1. **Statistical Analysis**: Significance testing for changes
2. **Export Functionality**: Save comparison reports as PDF/CSV
3. **Custom Metrics**: User-defined comparison parameters
4. **Batch Processing**: Compare multiple patients
5. **Integration**: Connect with electronic health records

### Research Integration
- **Storm Study Patterns**: Implement specific depression recovery indicators
- **VOIAS Integration**: Enhanced subjective assessment tools
- **Longitudinal Analysis**: Multi-session trend analysis
- **Clinical Guidelines**: Evidence-based progress thresholds

## Clinical Notes

### Best Practices
1. **Regular Assessments**: Compare sessions at consistent intervals
2. **Multiple Exercises**: Use all available exercise data
3. **Combined Analysis**: Consider both objective and subjective measures
4. **Documentation**: Save comparison reports for clinical records

### Limitations
1. **Data Quality**: Results depend on consistent recording conditions
2. **Individual Variation**: Progress patterns vary between patients
3. **Clinical Judgment**: Automated analysis supplements, not replaces, clinical assessment
4. **Session Timing**: Regular intervals provide more reliable trend analysis

## Support and Troubleshooting

### Common Issues
1. **No Data**: Ensure sessions contain analysis results
2. **Chart Errors**: Check that sessions have compatible data
3. **Loading Issues**: Verify session file format and integrity
4. **Performance**: Large numbers of sessions may impact performance

### Error Messages
- "Insufficient Data": Need at least 2 sessions for comparison
- "Load Error": Session file format or corruption issues
- "Comparison Error": Data processing or visualization problems

## Conclusion

The Session Comparison feature provides a powerful tool for tracking patient progress in voice therapy. By combining objective acoustic analysis with subjective clinician ratings, it offers comprehensive insights into voice quality improvements over time. This feature is particularly valuable for monitoring depression recovery and other conditions affecting voice production.

The implementation follows clinical best practices and research findings, making it a valuable addition to the voice analysis toolkit for healthcare professionals.
