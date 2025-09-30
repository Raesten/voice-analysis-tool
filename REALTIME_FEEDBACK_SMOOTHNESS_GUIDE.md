# Real-time Feedback Smoothness Configuration Guide

## Overview

The Voice Analysis Tool implements sophisticated smoothing algorithms for real-time audio feedback to provide smooth, responsive visual indicators without jittery or erratic behavior. This guide explains how to configure and customize the smoothness parameters.

## Smoothness Parameters

### 1. Level Meter Smoothness (`newui/session_wizard/exercise_step.py`)

#### Current Configuration:
```python
# Balanced smoothing parameters for responsiveness
self.smoothing_factor = 0.25  # More responsive smoothing
self.max_history = 20  # Fewer readings for faster response
self.update_timer.start(30)  # Update display every 30ms
```

#### Parameters Explained:

**`smoothing_factor` (0.0 - 1.0)**
- **0.1**: Very smooth, slow response (good for stable displays)
- **0.25**: Balanced smoothness (current default)
- **0.5**: More responsive, less smooth
- **0.8**: Very responsive, minimal smoothing

**`max_history` (5 - 50)**
- **5**: Very responsive, minimal smoothing
- **20**: Balanced (current default)
- **50**: Very smooth, slower response

**`update_timer` (10 - 100ms)**
- **10ms**: Very responsive, higher CPU usage
- **30ms**: Balanced (current default)
- **50ms**: Smoother, lower CPU usage
- **100ms**: Very smooth, lowest CPU usage

### 2. Audio Recorder Smoothness (`core/audio/recorder.py`)

#### Current Configuration:
```python
alpha = 0.3  # Smoothing factor (0.1 = very smooth, 0.5 = less smooth)
```

#### Parameters Explained:

**`alpha` (0.0 - 1.0)**
- **0.1**: Very smooth, slow response
- **0.3**: Balanced (current default)
- **0.5**: More responsive, less smooth
- **0.8**: Very responsive, minimal smoothing

## Customization Options

### Option 1: Quick Smoothness Adjustment

#### For Smoother Feedback (Less Jittery):
```python
# In LevelMeter class
self.smoothing_factor = 0.15  # More smooth
self.max_history = 30  # More history
self.update_timer.start(50)  # Slower updates

# In AudioRecorder class
alpha = 0.2  # More smooth
```

#### For More Responsive Feedback (Faster Response):
```python
# In LevelMeter class
self.smoothing_factor = 0.4  # More responsive
self.max_history = 10  # Less history
self.update_timer.start(20)  # Faster updates

# In AudioRecorder class
alpha = 0.5  # More responsive
```

### Option 2: Advanced Smoothness Configuration

#### Create a Smoothness Configuration Class:

```python
class SmoothnessConfig:
    """Configuration class for real-time feedback smoothness."""
    
    def __init__(self, profile="balanced"):
        self.profiles = {
            "ultra_smooth": {
                "level_smoothing_factor": 0.1,
                "level_max_history": 50,
                "level_update_interval": 100,
                "audio_alpha": 0.15,
                "description": "Ultra smooth, slow response"
            },
            "smooth": {
                "level_smoothing_factor": 0.2,
                "level_max_history": 30,
                "level_update_interval": 50,
                "audio_alpha": 0.25,
                "description": "Smooth, moderate response"
            },
            "balanced": {
                "level_smoothing_factor": 0.25,
                "level_max_history": 20,
                "level_update_interval": 30,
                "audio_alpha": 0.3,
                "description": "Balanced smoothness and responsiveness"
            },
            "responsive": {
                "level_smoothing_factor": 0.4,
                "level_max_history": 10,
                "level_update_interval": 20,
                "audio_alpha": 0.5,
                "description": "Responsive, less smooth"
            },
            "ultra_responsive": {
                "level_smoothing_factor": 0.6,
                "level_max_history": 5,
                "level_update_interval": 10,
                "audio_alpha": 0.7,
                "description": "Ultra responsive, minimal smoothing"
            }
        }
        
        self.current_profile = profile
        self.config = self.profiles[profile]
    
    def get_config(self):
        """Get current smoothness configuration."""
        return self.config
    
    def set_profile(self, profile):
        """Set smoothness profile."""
        if profile in self.profiles:
            self.current_profile = profile
            self.config = self.profiles[profile]
        else:
            raise ValueError(f"Unknown profile: {profile}")
    
    def list_profiles(self):
        """List available smoothness profiles."""
        return list(self.profiles.keys())
```

### Option 3: Dynamic Smoothness Adjustment

#### Based on Audio Level:
```python
def adaptive_smoothing_factor(self, current_level):
    """Adjust smoothing based on audio level."""
    if current_level < 0.1:  # Very quiet
        return 0.1  # More smoothing for quiet audio
    elif current_level < 0.5:  # Moderate level
        return 0.25  # Balanced smoothing
    else:  # Loud audio
        return 0.4  # More responsive for loud audio
```

#### Based on System Performance:
```python
def performance_based_smoothing(self, cpu_usage, memory_usage):
    """Adjust smoothing based on system performance."""
    if cpu_usage > 80 or memory_usage > 80:
        # High system load - use more smoothing
        return 0.15, 50  # More smooth, slower updates
    elif cpu_usage < 30 and memory_usage < 30:
        # Low system load - can be more responsive
        return 0.35, 20  # More responsive, faster updates
    else:
        # Normal load - balanced
        return 0.25, 30  # Balanced
```

## Implementation Examples

### Example 1: Ultra Smooth for Clinical Use
```python
# For therapy sessions where smooth, stable feedback is preferred
smoothness_config = SmoothnessConfig("ultra_smooth")
config = smoothness_config.get_config()

# Apply to LevelMeter
self.smoothing_factor = config["level_smoothing_factor"]
self.max_history = config["level_max_history"]
self.update_timer.start(config["level_update_interval"])

# Apply to AudioRecorder
alpha = config["audio_alpha"]
```

### Example 2: Responsive for Real-time Training
```python
# For real-time vocal training where immediate feedback is needed
smoothness_config = SmoothnessConfig("ultra_responsive")
config = smoothness_config.get_config()

# Apply configurations...
```

### Example 3: User-Configurable Smoothness
```python
# Add to settings dialog
smoothness_slider = QSlider(Qt.Horizontal)
smoothness_slider.setRange(0, 4)  # 0=ultra_smooth, 4=ultra_responsive
smoothness_slider.setValue(2)  # Default to balanced
smoothness_slider.valueChanged.connect(self.update_smoothness)

def update_smoothness(self, value):
    profiles = ["ultra_smooth", "smooth", "balanced", "responsive", "ultra_responsive"]
    profile = profiles[value]
    self.smoothness_config.set_profile(profile)
    self.apply_smoothness_config()
```

## Performance Considerations

### CPU Usage vs Smoothness Trade-off:
- **Higher smoothness** = Lower CPU usage, slower response
- **Lower smoothness** = Higher CPU usage, faster response
- **Balanced** = Moderate CPU usage, good response

### Memory Usage:
- **Larger history** = More memory usage, smoother response
- **Smaller history** = Less memory usage, more responsive

### Update Frequency:
- **Faster updates** = More CPU usage, more responsive
- **Slower updates** = Less CPU usage, less responsive

## Recommended Settings by Use Case

### Clinical Therapy Sessions:
- **Profile**: "smooth" or "ultra_smooth"
- **Reason**: Stable, non-distracting feedback for clients

### Real-time Vocal Training:
- **Profile**: "responsive" or "ultra_responsive"
- **Reason**: Immediate feedback for technique improvement

### Research/Data Collection:
- **Profile**: "balanced"
- **Reason**: Good balance of smoothness and responsiveness

### Low-end Hardware:
- **Profile**: "ultra_smooth"
- **Reason**: Lower CPU usage, stable performance

### High-end Hardware:
- **Profile**: "ultra_responsive"
- **Reason**: Can handle higher CPU usage for better responsiveness

## Troubleshooting

### If Feedback is Too Jittery:
1. Increase `smoothing_factor` (0.25 → 0.15)
2. Increase `max_history` (20 → 30)
3. Decrease update frequency (30ms → 50ms)

### If Feedback is Too Slow:
1. Decrease `smoothing_factor` (0.25 → 0.4)
2. Decrease `max_history` (20 → 10)
3. Increase update frequency (30ms → 20ms)

### If CPU Usage is Too High:
1. Increase `smoothing_factor` (0.25 → 0.15)
2. Decrease update frequency (30ms → 50ms)
3. Use "ultra_smooth" profile

## Testing Smoothness

### Visual Test:
1. Record audio with steady input
2. Observe level meter behavior
3. Adjust parameters until desired smoothness

### Performance Test:
1. Monitor CPU usage during recording
2. Adjust parameters to balance smoothness and performance
3. Test on different hardware configurations

This guide provides comprehensive control over real-time feedback smoothness, allowing you to optimize the experience for different use cases and hardware configurations.
