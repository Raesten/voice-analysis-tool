"""
Voice analysis data formatting and model utilities.

Provides formatting functions and data models for voice analysis results,
specifically designed for glissando exercise analysis.
"""

from dataclasses import dataclass
from typing import Optional, Union, Dict, Any
import numpy as np


def format_hz(value: Union[float, int, None]) -> str:
    """
    Format frequency value in Hz with appropriate precision.
    
    Args:
        value: Frequency value in Hz
        
    Returns:
        str: Formatted string with 'Hz' suffix
    """
    if value is None or np.isnan(value) or value == 0:
        return "-- Hz"
    
    # Round to appropriate precision based on magnitude
    if value < 10:
        return f"{value:.2f} Hz"
    elif value < 100:
        return f"{value:.1f} Hz"
    else:
        return f"{int(round(value))} Hz"


def format_db(value: Union[float, int, None]) -> str:
    """
    Format decibel value with appropriate precision.
    
    Args:
        value: Decibel value
        
    Returns:
        str: Formatted string with 'dB' suffix
    """
    if value is None or np.isnan(value):
        return "-- dB"
    
    # Round to 1 decimal place for dB values
    return f"{value:.1f} dB"


def format_s(value: Union[float, int, None]) -> str:
    """
    Format time value in seconds with appropriate precision.
    
    Args:
        value: Time value in seconds
        
    Returns:
        str: Formatted string with 's' suffix
    """
    if value is None or np.isnan(value):
        return "-- s"
    
    # Round to appropriate precision based on magnitude
    if value < 1:
        return f"{value:.2f} s"
    elif value < 10:
        return f"{value:.1f} s"
    else:
        return f"{int(round(value))} s"


def format_semitones(value: Union[float, int, None]) -> str:
    """
    Format semitone value with appropriate precision.
    
    Args:
        value: Semitone value
        
    Returns:
        str: Formatted string with 'st' suffix
    """
    if value is None or np.isnan(value):
        return "-- st"
    
    # Round to 1 decimal place for semitones
    return f"{value:.1f} st"


def format_khz(value: Union[float, int, None]) -> str:
    """
    Format frequency value in kHz with appropriate precision.
    
    Args:
        value: Frequency value in Hz (will be converted to kHz)
        
    Returns:
        str: Formatted string with 'kHz' suffix
    """
    if value is None or np.isnan(value) or value == 0:
        return "-- kHz"
    
    # Convert Hz to kHz
    khz_value = value / 1000.0
    
    # Round to appropriate precision
    if khz_value < 0.1:
        return f"{khz_value:.3f} kHz"
    elif khz_value < 1:
        return f"{khz_value:.2f} kHz"
    else:
        return f"{khz_value:.1f} kHz"


@dataclass
class GlissandoResults:
    """
    Data class for glissando exercise analysis results.
    
    Contains all key metrics for glissando voice analysis with proper
    typing and default values.
    """
    mean_f0: Optional[float] = None
    min_f0: Optional[float] = None
    max_f0: Optional[float] = None
    pitch_range: Optional[float] = None  # in semitones
    mean_db: Optional[float] = None
    duration: Optional[float] = None
    spectral_centroid: Optional[float] = None
    
    def __post_init__(self):
        """Calculate derived values after initialization."""
        # Calculate pitch range if min and max are available
        if (self.min_f0 is not None and self.max_f0 is not None and 
            self.min_f0 > 0 and self.max_f0 > 0):
            # Convert Hz to semitones
            self.pitch_range = 12 * np.log2(self.max_f0 / self.min_f0)
    
    def to_formatted_dict(self) -> Dict[str, str]:
        """
        Convert results to formatted dictionary for display.
        
        Returns:
            Dict[str, str]: Dictionary with formatted string values
        """
        return {
            'Mean F0': format_hz(self.mean_f0),
            'Min F0': format_hz(self.min_f0),
            'Max F0': format_hz(self.max_f0),
            'Pitch Range': format_semitones(self.pitch_range),
            'Mean dB': format_db(self.mean_db),
            'Duration': format_s(self.duration),
            'Spectral Centroid': format_khz(self.spectral_centroid)
        }
    
    def to_analysis_dict(self) -> Dict[str, Any]:
        """
        Convert results to analysis dictionary for storage.
        
        Returns:
            Dict[str, Any]: Dictionary with raw values for analysis
        """
        return {
            'mean_f0': self.mean_f0,
            'min_f0': self.min_f0,
            'max_f0': self.max_f0,
            'pitch_range': self.pitch_range,
            'mean_db': self.mean_db,
            'duration': self.duration,
            'spectral_centroid': self.spectral_centroid
        }
    
    @classmethod
    def from_analysis_dict(cls, data: Dict[str, Any]) -> 'GlissandoResults':
        """
        Create GlissandoResults from analysis dictionary.
        
        Args:
            data: Analysis results dictionary
            
        Returns:
            GlissandoResults: Populated results object
        """
        # Map common analysis keys to our fields
        field_mapping = {
            'mean_f0': ['mean_f0', 'f0_mean', 'pitch_mean'],
            'min_f0': ['min_f0', 'f0_min', 'pitch_min'],
            'max_f0': ['max_f0', 'f0_max', 'pitch_max'],
            'pitch_range': ['pitch_range', 'f0_range', 'range_semitones'],
            'mean_db': ['mean_db', 'mean_intensity', 'rms_db'],
            'duration': ['duration', 'length', 'time'],
            'spectral_centroid': ['spectral_centroid', 'centroid', 'spectral_center']
        }
        
        # Extract values using field mapping
        extracted = {}
        for field, possible_keys in field_mapping.items():
            value = None
            for key in possible_keys:
                if key in data and data[key] is not None:
                    value = data[key]
                    break
            extracted[field] = value
        
        return cls(**extracted)
    
    def get_quality_assessment(self) -> Dict[str, Any]:
        """
        Get quality assessment based on glissando metrics.
        
        Returns:
            Dict[str, Any]: Quality assessment with scores and recommendations
        """
        assessment = {
            'overall_quality': 'Unknown',
            'pitch_range_score': 0,
            'smoothness_score': 0,
            'recommendations': []
        }
        
        # Assess pitch range
        if self.pitch_range is not None:
            if self.pitch_range >= 12:  # 1 octave or more
                assessment['pitch_range_score'] = 100
                assessment['overall_quality'] = 'Excellent'
            elif self.pitch_range >= 8:  # 8+ semitones
                assessment['pitch_range_score'] = 75
                assessment['overall_quality'] = 'Good'
            elif self.pitch_range >= 5:  # 5+ semitones
                assessment['pitch_range_score'] = 50
                assessment['overall_quality'] = 'Fair'
            else:
                assessment['pitch_range_score'] = 25
                assessment['overall_quality'] = 'Needs Improvement'
                assessment['recommendations'].append("Work on expanding pitch range")
        
        # Assess duration
        if self.duration is not None:
            if self.duration >= 4.0:
                assessment['recommendations'].append("Good duration")
            elif self.duration < 2.0:
                assessment['recommendations'].append("Try to sustain the glissando longer")
        
        # Assess spectral characteristics
        if self.spectral_centroid is not None:
            if self.spectral_centroid > 2000:  # Bright sound
                assessment['recommendations'].append("Bright vocal quality detected")
            elif self.spectral_centroid < 1000:  # Dark sound
                assessment['recommendations'].append("Dark vocal quality detected")
        
        return assessment


def create_glissando_summary(results: GlissandoResults) -> str:
    """
    Create a formatted summary string for glissando results.
    
    Args:
        results: GlissandoResults object
        
    Returns:
        str: Formatted summary string
    """
    formatted = results.to_formatted_dict()
    assessment = results.get_quality_assessment()
    
    summary = f"""Glissando Analysis Summary:

PITCH CHARACTERISTICS:
• Mean F0: {formatted['Mean F0']}
• Range: {formatted['Pitch Range']} ({formatted['Min F0']} - {formatted['Max F0']})
• Duration: {formatted['Duration']}

AUDIO QUALITY:
• Mean Level: {formatted['Mean dB']}
• Spectral Centroid: {formatted['Spectral Centroid']}

ASSESSMENT:
• Overall Quality: {assessment['overall_quality']}
• Pitch Range Score: {assessment['pitch_range_score']}/100

"""
    
    if assessment['recommendations']:
        summary += "RECOMMENDATIONS:\n"
        for rec in assessment['recommendations']:
            summary += f"• {rec}\n"
    
    return summary


# Example usage and testing
if __name__ == "__main__":
    # Test formatting functions
    print("Testing formatting functions:")
    print(f"format_hz(220.5): {format_hz(220.5)}")
    print(f"format_hz(0): {format_hz(0)}")
    print(f"format_hz(None): {format_hz(None)}")
    print(f"format_db(-12.3): {format_db(-12.3)}")
    print(f"format_s(5.2): {format_s(5.2)}")
    print(f"format_semitones(12.3): {format_semitones(12.3)}")
    print(f"format_khz(2100): {format_khz(2100)}")
    
    # Test GlissandoResults
    print("\nTesting GlissandoResults:")
    results = GlissandoResults(
        mean_f0=220.5,
        min_f0=100.0,
        max_f0=400.0,
        mean_db=-12.3,
        duration=5.2,
        spectral_centroid=2100.0
    )
    
    print("Formatted dict:")
    for key, value in results.to_formatted_dict().items():
        print(f"  {key}: {value}")
    
    print("\nQuality assessment:")
    assessment = results.get_quality_assessment()
    for key, value in assessment.items():
        print(f"  {key}: {value}")
    
    print("\nSummary:")
    print(create_glissando_summary(results))
