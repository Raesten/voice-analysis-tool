# Clinician Rating Interface (VOIAS-1 Subjective Assessment)

This document describes the implementation of the manual rating interface for subjective voice assessment following Storm's VOIAS methodology.

## Overview

The clinician rating interface provides a standardized way for clinicians to input qualitative ratings for voice samples alongside objective metrics. This implementation follows Storm's VOIAS-1 subjective assessment protocol using 5-point Likert scales.

## Features

### Rating Parameters

The interface includes four main rating scales plus resonance placement:

1. **Loudness** (1-5 scale)
   - 1: "Very soft/quiet"
   - 3: Normal/balanced
   - 5: "Very loud/strong"

2. **Richness (Timbre fullness)** (1-5 scale)
   - 1: "Very flat/thin"
   - 3: Normal/balanced
   - 5: "Very full/rich"

3. **Breathiness vs Tension** (1-5 scale)
   - 1: "Very breathy"
   - 3: Modal/normal voice
   - 5: "Very tense/pressed"

4. **Stability (Fluctuation)** (1-5 scale)
   - 1: "Constantly varied/unstable"
   - 3: Normal/balanced
   - 5: "Very consistent/stable"

5. **Resonance Placement** (Dropdown selection)
   - Vertical: Head / Throat / Chest
   - Horizontal: Front / Center / Back

### User Interface Design

**Visual Elements:**
- Horizontal sliders with tick marks at positions 1, 2, 3, 4, 5
- Clear labels showing extreme descriptors at slider ends
- Current value display next to each parameter name
- Professional clinical styling with appropriate colors
- Organized in grouped sections for easy navigation

**Interaction:**
- Real-time value updates as sliders are moved
- Immediate visual feedback for current ratings
- Signal-based updates for integration with other components
- Reset functionality to return to neutral values

## Technical Implementation

### ClinicianRatingWidget Class

**Location**: `ui/analysis_widgets.py`

**Key Methods:**
- `update_rating_value(key, value)`: Updates individual rating values
- `get_ratings()`: Returns current ratings as dictionary
- `set_ratings(ratings)`: Sets ratings from dictionary
- `reset_ratings()`: Resets all ratings to neutral (3) values

**Signals:**
- `ratings_changed`: Emitted when any rating changes

### Integration with Main Window

**Location**: `ui/main_window.py`

**Features:**
- Rating widget added to each exercise tab
- Automatic rating storage and retrieval
- Signal connections for real-time updates
- Methods for accessing rating data

**Key Methods:**
- `get_rating_widget(exercise_name)`: Returns appropriate rating widget
- `on_ratings_changed(exercise_name, ratings)`: Handles rating updates
- `get_all_ratings()`: Returns all ratings across exercises
- `set_ratings_for_exercise(exercise_name, ratings)`: Sets specific exercise ratings

## Data Structure

### Rating Dictionary Format

```python
{
    'loudness': 3,                    # 1-5 scale
    'richness': 3,                    # 1-5 scale
    'breathiness_tension': 3,         # 1-5 scale
    'stability': 3,                   # 1-5 scale
    'resonance': 'Throat/Center'      # Vertical/Horizontal
}
```

### Storage

Ratings are stored in the main window's `clinician_ratings` dictionary:
```python
self.clinician_ratings = {
    'glissando': {...},
    'core_tone': {...},
    'song': {...},
    'improvisation': {...}
}
```

## Usage

### For Clinicians

1. **Record Audio**: Use recording controls in any exercise tab
2. **Review Analysis**: View objective analysis results
3. **Rate Voice Quality**: Adjust sliders based on subjective assessment
4. **Set Resonance**: Choose appropriate resonance placement
5. **Review Ratings**: Current values are displayed in real-time

### For Developers

1. **Access Ratings**: Use `get_all_ratings()` to retrieve all ratings
2. **Set Ratings**: Use `set_ratings_for_exercise()` to programmatically set values
3. **Monitor Changes**: Connect to `ratings_changed` signal for real-time updates
4. **Customize Interface**: Modify slider ranges, labels, or add new parameters

## Clinical Workflow Integration

### Typical Assessment Process

1. **Recording Phase**: Clinician records voice sample
2. **Analysis Phase**: Objective metrics are computed automatically
3. **Subjective Assessment**: Clinician rates voice quality using sliders
4. **Review Phase**: Both objective and subjective data are available
5. **Documentation**: Ratings are stored with session data

### VOIAS Methodology Compliance

The implementation follows Storm's VOIAS-1 protocol:
- **5-point Likert scales** with neutral center position
- **Clear extreme descriptors** for each parameter
- **Standardized parameters** matching VOIAS assessment criteria
- **Professional interface** suitable for clinical use

## Testing

### Test Script

Run the standalone test:
```bash
python3 test_rating_interface.py
```

This tests:
- Slider functionality and value updates
- Resonance dropdown selections
- Rating storage and retrieval
- Reset functionality
- Signal emissions

### Integration Test

Run the full application demo:
```bash
python3 demo_rating_interface.py
```

This demonstrates:
- Complete workflow integration
- Real-time rating updates
- Professional interface design
- Clinical assessment process

## Error Handling

### Robust Design

- **Default Values**: All ratings initialize to neutral (3)
- **Range Validation**: Sliders are constrained to 1-5 range
- **Signal Safety**: All signal connections are properly managed
- **Data Integrity**: Rating storage is atomic and consistent

### Edge Cases

- **Missing Widgets**: Graceful handling of missing rating widgets
- **Invalid Data**: Safe handling of malformed rating data
- **UI Updates**: Thread-safe updates to rating displays

## Future Enhancements

### Planned Features

1. **Rating History**: Track rating changes over time
2. **Comparison Views**: Side-by-side rating comparisons
3. **Export Functionality**: Save ratings to CSV/JSON
4. **Custom Scales**: User-configurable rating parameters
5. **Validation Rules**: Clinical validation of rating combinations

### Research Mode Features

1. **Extended Scales**: 7-point or 10-point rating scales
2. **Additional Parameters**: More detailed voice quality measures
3. **Statistical Analysis**: Rating reliability and consistency measures
4. **Batch Rating**: Rate multiple samples simultaneously

## Performance Considerations

### Optimization

- **Signal Efficiency**: Minimal signal emissions for performance
- **UI Responsiveness**: Non-blocking rating updates
- **Memory Usage**: Efficient storage of rating data
- **Update Frequency**: Debounced updates for smooth interaction

### Scalability

- **Multiple Exercises**: Efficient handling of multiple exercise ratings
- **Large Sessions**: Memory-efficient storage for long sessions
- **Real-time Updates**: Responsive interface for rapid rating changes

## Accessibility

### Design Considerations

- **Clear Labels**: Descriptive text for all parameters
- **Visual Feedback**: Obvious current value display
- **Intuitive Layout**: Logical organization of rating controls
- **Professional Styling**: Clean, clinical-grade interface design

### Usability

- **Quick Input**: Efficient slider-based rating entry
- **Error Prevention**: Constrained input ranges prevent invalid values
- **Reset Functionality**: Easy return to neutral values
- **Real-time Feedback**: Immediate visual confirmation of changes

## Conclusion

The clinician rating interface provides a comprehensive, professional tool for subjective voice assessment that:

✅ **Follows VOIAS methodology** with standardized 5-point scales
✅ **Integrates seamlessly** with objective analysis results
✅ **Provides intuitive interface** for clinical assessment
✅ **Supports real-time updates** and data storage
✅ **Maintains professional standards** for clinical use
✅ **Enables comprehensive voice evaluation** combining objective and subjective measures

The implementation successfully bridges the gap between objective acoustic analysis and subjective clinical assessment, providing clinicians with a powerful tool for comprehensive voice evaluation following established research protocols.

## Next Steps

1. **Clinical Validation**: Test with real clinical users
2. **Rating Reliability**: Implement inter-rater reliability measures
3. **Data Integration**: Connect ratings with session management
4. **Report Generation**: Include ratings in analysis reports
5. **Training Materials**: Create clinician training documentation

The foundation is now in place for a complete voice assessment system that combines objective acoustic analysis with standardized subjective clinical ratings.
