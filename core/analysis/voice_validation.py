"""
Voice Detection and Quality Validation

This module provides simple, effective safeguards for voice detection
that work well with AGC (Automatic Gain Control).
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass


@dataclass
class VoiceValidationResult:
    """Result of voice validation analysis."""
    is_valid: bool
    confidence: float
    issues: List[str]
    recommendations: List[str]
    quality_score: float
    duration: float
    voice_activity_ratio: float
    noise_level: float
    signal_to_noise_ratio: float


class VoiceValidator:
    """Simple, effective voice validator that works with AGC."""
    
    def __init__(self):
        """Initialize the voice validator."""
        pass
        
    def validate_recording(self, audio_data: np.ndarray, 
                          sample_rate: int = 44100, agc_enabled: bool = False) -> VoiceValidationResult:
        """
        Validate a voice recording with a simple, effective approach.
        
        The key insight: If AGC is enabled, it's already handling gain adjustment,
        so we just need to check for basic signal presence and duration.
        """
        duration = len(audio_data) / sample_rate
        
        # Calculate basic signal metrics
        rms = np.sqrt(np.mean(audio_data**2))
        max_amplitude = np.max(np.abs(audio_data))
        
        # Simple duration check
        if duration < 0.5:
            return self._create_invalid_result(
                duration, rms, 
                "Recording too short", 
                "Record for at least 0.5 seconds"
            )
        
        if duration > 300.0:
            return self._create_invalid_result(
                duration, rms,
                "Recording too long",
                "Keep recordings under 5 minutes"
            )
        
        # The core validation logic
        if agc_enabled:
            # With AGC: Just check if there's any detectable signal
            # AGC handles the gain, so we trust it
            is_valid = rms > 1e-10  # Extremely low threshold - any signal counts
            confidence = min(1.0, rms * 10000)  # Scale confidence based on signal
            issues = [] if is_valid else ["No audio signal detected"]
            recommendations = [] if is_valid else ["Check microphone and speak into it"]
            
        else:
            # Without AGC: Use slightly higher threshold
            is_valid = rms > 1e-6  # Still very low threshold
            confidence = min(1.0, rms * 1000)
            issues = [] if is_valid else ["Very low audio signal"]
            recommendations = [] if is_valid else ["Speak louder or increase microphone gain"]
        
        # Check for severe clipping (warn but don't reject)
        if max_amplitude > 0.95:
            if not issues:  # Only add if no other issues
                issues.append("Audio clipping detected")
                recommendations.append("Reduce microphone gain or speak more quietly")
        
        print(f"DEBUG: Simple validation - duration: {duration:.2f}s, rms: {rms:.8f}, max: {max_amplitude:.4f}, valid: {is_valid}, agc: {agc_enabled}")
        
        return VoiceValidationResult(
            is_valid=is_valid,
            confidence=confidence,
            issues=issues,
            recommendations=recommendations,
            quality_score=confidence,
            duration=duration,
            voice_activity_ratio=min(1.0, rms * 1000),  # Simple estimate
            noise_level=0.0,  # Not calculated in simple mode
            signal_to_noise_ratio=0.0  # Not calculated in simple mode
        )
    
    def _create_invalid_result(self, duration: float, rms: float, 
                             issue: str, recommendation: str) -> VoiceValidationResult:
        """Create an invalid result with a single issue."""
        return VoiceValidationResult(
            is_valid=False,
            confidence=0.0,
            issues=[issue],
            recommendations=[recommendation],
            quality_score=0.0,
            duration=duration,
            voice_activity_ratio=0.0,
            noise_level=0.0,
            signal_to_noise_ratio=0.0
        )
        
    def get_validation_summary(self, result: VoiceValidationResult) -> str:
        """Get a human-readable validation summary."""
        if result.is_valid:
            return f"✅ Recording validated (Quality: {result.quality_score:.1%})"
        else:
            issues_text = "; ".join(result.issues)
            return f"❌ Recording issues: {issues_text}"
            
    def get_recommendations_text(self, result: VoiceValidationResult) -> str:
        """Get formatted recommendations text."""
        if not result.recommendations:
            return "No recommendations - recording quality is good."
            
        recommendations_text = "Recommendations:\n"
        for i, rec in enumerate(result.recommendations, 1):
            recommendations_text += f"{i}. {rec}\n"
            
        return recommendations_text


class VoiceDetectionPrompt:
    """Handles user prompts for voice detection issues."""
    
    @staticmethod
    def create_retry_dialog(validation_result: VoiceValidationResult) -> Dict[str, Any]:
        """Create a retry dialog configuration based on validation results."""
        dialog_config = {
            'title': 'Voice Detection Issue',
            'message': 'The recording has quality issues that may affect analysis accuracy.',
            'details': VoiceDetectionPrompt._format_issues(validation_result),
            'recommendations': validation_result.recommendations,
            'show_retry': True,
            'show_skip': True,
            'show_continue': validation_result.confidence > 0.3
        }
        
        return dialog_config
        
    @staticmethod
    def _format_issues(validation_result: VoiceValidationResult) -> str:
        """Format issues for display."""
        if not validation_result.issues:
            return "No specific issues detected."
            
        issues_text = "Issues detected:\n"
        for i, issue in enumerate(validation_result.issues, 1):
            issues_text += f"• {issue}\n"
            
        return issues_text
        
    @staticmethod
    def create_silence_dialog() -> Dict[str, Any]:
        """Create a dialog for silent recordings."""
        return {
            'title': 'No Voice Detected',
            'message': 'The recording appears to be silent or very quiet.',
            'details': 'Please check:\n• Microphone is connected and working\n• Microphone is not muted\n• Speak into the microphone\n• Check audio levels',
            'recommendations': [
                'Check microphone connection',
                'Ensure microphone is not muted',
                'Speak louder or closer to microphone',
                'Test microphone with another application'
            ],
            'show_retry': True,
            'show_skip': False,
            'show_continue': False
        }
        
    @staticmethod
    def create_noise_dialog(noise_level: float) -> Dict[str, Any]:
        """Create a dialog for noisy recordings."""
        return {
            'title': 'High Background Noise',
            'message': f'Background noise level is high ({noise_level:.1%}).',
            'details': 'This may affect analysis accuracy.',
            'recommendations': [
                'Record in a quieter environment',
                'Close windows and doors',
                'Turn off fans or air conditioning',
                'Use a noise-canceling microphone if available'
            ],
            'show_retry': True,
            'show_skip': True,
            'show_continue': noise_level < 0.8
        }


def validate_voice_recording(audio_data: np.ndarray, sample_rate: int = 44100) -> VoiceValidationResult:
    """
    Convenience function to validate a voice recording.
    
    Args:
        audio_data: Audio signal as numpy array
        sample_rate: Sample rate of the audio
        
    Returns:
        VoiceValidationResult with validation details
    """
    validator = VoiceValidator()
    return validator.validate_recording(audio_data, sample_rate)