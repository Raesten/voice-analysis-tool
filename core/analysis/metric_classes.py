"""
Individual Metric Classes for Voice Analysis

This module provides individual classes for each analysis metric,
making them easily testable and maintainable.
"""

import numpy as np
import librosa
import parselmouth
from parselmouth.praat import call
from typing import Dict, Any, Optional, Tuple
from abc import ABC, abstractmethod
import warnings

warnings.filterwarnings('ignore')


class BaseMetric(ABC):
    """Base class for all analysis metrics."""
    
    def __init__(self, name: str, parameters: Dict[str, Any] = None):
        self.name = name
        self.parameters = parameters or {}
    
    @abstractmethod
    def compute(self, audio_data: np.ndarray, sample_rate: int, 
                sound: Optional[parselmouth.Sound] = None, 
                results: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Compute the metric.
        
        Args:
            audio_data: Audio data as numpy array
            sample_rate: Sample rate of the audio
            sound: Optional Praat Sound object
            results: Optional existing results for dependency resolution
            
        Returns:
            Dictionary containing metric results
        """
        pass
    
    def validate_input(self, audio_data: np.ndarray, sample_rate: int) -> bool:
        """Validate input data."""
        if audio_data is None or len(audio_data) == 0:
            return False
        if sample_rate <= 0:
            return False
        return True


class BasicInfoMetric(BaseMetric):
    """Basic audio information metrics."""
    
    def compute(self, audio_data: np.ndarray, sample_rate: int, 
                sound: Optional[parselmouth.Sound] = None, 
                results: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Compute basic audio information."""
        if not self.validate_input(audio_data, sample_rate):
            return {self.name: None}
        
        duration = len(audio_data) / sample_rate
        
        return {
            self.name: duration if self.name == "duration" else sample_rate if self.name == "sample_rate" else None,
            "rms_amplitude": float(np.sqrt(np.mean(audio_data**2))),
            "zero_crossing_rate": float(np.mean(librosa.feature.zero_crossing_rate(audio_data)[0])),
            "amplitude_range": [float(np.min(audio_data)), float(np.max(audio_data))],
            "samples": len(audio_data)
        }


class PitchMetric(BaseMetric):
    """Fundamental frequency analysis metrics."""
    
    def compute(self, audio_data: np.ndarray, sample_rate: int, 
                sound: Optional[parselmouth.Sound] = None, 
                results: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Compute pitch-related metrics."""
        if not self.validate_input(audio_data, sample_rate) or sound is None:
            return {self.name: None}
        
        try:
            # Get pitch analysis parameters
            pitch_floor = self.parameters.get("pitch_floor", 50.0)
            pitch_ceiling = self.parameters.get("pitch_ceiling", 500.0)
            
            # Extract pitch
            pitch = sound.to_pitch_ac(
                time_step=0.01,
                pitch_floor=pitch_floor,
                pitch_ceiling=pitch_ceiling
            )
            
            # Get pitch values
            pitch_values = pitch.selected_array['frequency']
            pitch_values = pitch_values[pitch_values > 0]  # Remove unvoiced frames
            
            if len(pitch_values) == 0:
                return {
                    self.name: None,
                    "mean_f0": 0.0,
                    "min_f0": 0.0,
                    "max_f0": 0.0,
                    "f0_std": 0.0,
                    "f0_range": 0.0,
                    "voicing_ratio": 0.0
                }
            
            # Calculate statistics
            mean_f0 = float(np.mean(pitch_values))
            min_f0 = float(np.min(pitch_values))
            max_f0 = float(np.max(pitch_values))
            f0_std = float(np.std(pitch_values))
            f0_range = max_f0 - min_f0
            
            # Calculate voicing ratio
            total_frames = len(pitch.selected_array['frequency'])
            voiced_frames = len(pitch_values)
            voicing_ratio = voiced_frames / total_frames if total_frames > 0 else 0.0
            
            return {
                self.name: mean_f0 if self.name == "mean_f0" else f0_range if self.name == "f0_range" else f0_std if self.name == "f0_std" else voicing_ratio,
                "mean_f0": mean_f0,
                "min_f0": min_f0,
                "max_f0": max_f0,
                "f0_std": f0_std,
                "f0_range": f0_range,
                "voicing_ratio": voicing_ratio
            }
            
        except Exception as e:
            print(f"Pitch analysis error: {e}")
            return {self.name: None}


class IntensityMetric(BaseMetric):
    """Intensity analysis metrics."""
    
    def compute(self, audio_data: np.ndarray, sample_rate: int, 
                sound: Optional[parselmouth.Sound] = None, 
                results: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Compute intensity-related metrics."""
        if not self.validate_input(audio_data, sample_rate) or sound is None:
            return {self.name: None}
        
        try:
            # Extract intensity
            intensity = sound.to_intensity()
            intensity_values = intensity.values[0]
            intensity_values = intensity_values[intensity_values > 0]  # Remove silence
            
            if len(intensity_values) == 0:
                return {
                    self.name: None,
                    "mean_intensity": 0.0,
                    "min_intensity": 0.0,
                    "max_intensity": 0.0,
                    "intensity_std": 0.0,
                    "intensity_range": 0.0
                }
            
            # Calculate statistics
            mean_intensity = float(np.mean(intensity_values))
            min_intensity = float(np.min(intensity_values))
            max_intensity = float(np.max(intensity_values))
            intensity_std = float(np.std(intensity_values))
            intensity_range = max_intensity - min_intensity
            
            return {
                self.name: mean_intensity if self.name == "mean_intensity" else intensity_range if self.name == "intensity_range" else intensity_std,
                "mean_intensity": mean_intensity,
                "min_intensity": min_intensity,
                "max_intensity": max_intensity,
                "intensity_std": intensity_std,
                "intensity_range": intensity_range
            }
            
        except Exception as e:
            print(f"Intensity analysis error: {e}")
            return {self.name: None}


class SpectralMetric(BaseMetric):
    """Spectral analysis metrics."""
    
    def compute(self, audio_data: np.ndarray, sample_rate: int, 
                sound: Optional[parselmouth.Sound] = None, 
                results: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Compute spectral features."""
        if not self.validate_input(audio_data, sample_rate):
            return {self.name: None}
        
        try:
            # Spectral centroid
            spectral_centroids = librosa.feature.spectral_centroid(y=audio_data, sr=sample_rate)[0]
            spectral_centroid = float(np.mean(spectral_centroids))
            
            # Spectral rolloff
            spectral_rolloff = librosa.feature.spectral_rolloff(y=audio_data, sr=sample_rate)[0]
            spectral_rolloff_mean = float(np.mean(spectral_rolloff))
            
            # Spectral bandwidth
            spectral_bandwidth = librosa.feature.spectral_bandwidth(y=audio_data, sr=sample_rate)[0]
            spectral_bandwidth_mean = float(np.mean(spectral_bandwidth))
            
            # MFCCs
            n_mfcc = self.parameters.get("n_mfcc", 13)
            mfccs = librosa.feature.mfcc(y=audio_data, sr=sample_rate, n_mfcc=n_mfcc)
            mfcc_means = [float(x) for x in np.mean(mfccs, axis=1)]
            mfcc_stds = [float(x) for x in np.std(mfccs, axis=1)]
            
            return {
                self.name: spectral_centroid if self.name == "spectral_centroid" else spectral_rolloff_mean if self.name == "spectral_rolloff" else spectral_bandwidth_mean if self.name == "spectral_bandwidth" else {"mean": mfcc_means, "std": mfcc_stds},
                "spectral_centroid": spectral_centroid,
                "spectral_rolloff": spectral_rolloff_mean,
                "spectral_bandwidth": spectral_bandwidth_mean,
                "mfccs": {"mean": mfcc_means, "std": mfcc_stds}
            }
            
        except Exception as e:
            print(f"Spectral analysis error: {e}")
            return {self.name: None}


class FormantMetric(BaseMetric):
    """Formant analysis metrics."""
    
    def compute(self, audio_data: np.ndarray, sample_rate: int, 
                sound: Optional[parselmouth.Sound] = None, 
                results: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Compute formant frequencies."""
        if not self.validate_input(audio_data, sample_rate) or sound is None:
            return {self.name: None}
        
        try:
            max_formant = self.parameters.get("max_formant", 5500.0)
            
            # Extract formants
            formants = sound.to_formant_burg(max_formant=max_formant)
            
            # Get formant values
            f1_values = []
            f2_values = []
            f3_values = []
            
            for i in range(formants.get_number_of_frames()):
                f1 = formants.get_value_at_time(1, i * formants.get_time_step())
                f2 = formants.get_value_at_time(2, i * formants.get_time_step())
                f3 = formants.get_value_at_time(3, i * formants.get_time_step())
                
                if f1 > 0 and f2 > 0 and f3 > 0:
                    f1_values.append(f1)
                    f2_values.append(f2)
                    f3_values.append(f3)
            
            if len(f1_values) == 0:
                return {
                    self.name: None,
                    "f1_mean": 0.0,
                    "f2_mean": 0.0,
                    "f3_mean": 0.0
                }
            
            # Calculate means
            f1_mean = float(np.mean(f1_values))
            f2_mean = float(np.mean(f2_values))
            f3_mean = float(np.mean(f3_values))
            
            return {
                self.name: f1_mean if self.name == "f1_mean" else f2_mean if self.name == "f2_mean" else f3_mean,
                "f1_mean": f1_mean,
                "f2_mean": f2_mean,
                "f3_mean": f3_mean
            }
            
        except Exception as e:
            print(f"Formant analysis error: {e}")
            return {self.name: None}


class VoiceQualityMetric(BaseMetric):
    """Voice quality metrics (jitter, shimmer, HNR)."""
    
    def compute(self, audio_data: np.ndarray, sample_rate: int, 
                sound: Optional[parselmouth.Sound] = None, 
                results: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Compute voice quality metrics."""
        if not self.validate_input(audio_data, sample_rate) or sound is None:
            return {self.name: None}
        
        try:
            # Jitter analysis
            point_process = call(sound, "To PointProcess (periodic, cc)", 50, 500)
            jitter_local = call(point_process, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3)
            jitter_rap = call(point_process, "Get jitter (rap)", 0, 0, 0.0001, 0.02, 1.3)
            jitter_ppq5 = call(point_process, "Get jitter (ppq5)", 0, 0, 0.0001, 0.02, 1.3)
            
            # Shimmer analysis
            shimmer_local = call(point_process, "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
            shimmer_apq3 = call(point_process, "Get shimmer (apq3)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
            shimmer_apq5 = call(point_process, "Get shimmer (apq5)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
            
            # HNR analysis
            hnr = call(sound, "To Harmonicity (cc)", 0.01, 50, 0.1, 1.0)
            hnr_mean = call(hnr, "Get mean", 0, 0)
            
            return {
                self.name: jitter_local if self.name == "jitter_local" else shimmer_local if self.name == "shimmer_local" else hnr_mean,
                "jitter_local": float(jitter_local),
                "jitter_rap": float(jitter_rap),
                "jitter_ppq5": float(jitter_ppq5),
                "shimmer_local": float(shimmer_local),
                "shimmer_apq3": float(shimmer_apq3),
                "shimmer_apq5": float(shimmer_apq5),
                "hnr": float(hnr_mean)
            }
            
        except Exception as e:
            print(f"Voice quality analysis error: {e}")
            return {self.name: None}


class TimingMetric(BaseMetric):
    """Timing and rhythm analysis metrics."""
    
    def compute(self, audio_data: np.ndarray, sample_rate: int, 
                sound: Optional[parselmouth.Sound] = None, 
                results: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Compute timing-related metrics."""
        if not self.validate_input(audio_data, sample_rate):
            return {self.name: None}
        
        try:
            # Simple speaking rate estimation based on energy peaks
            # This is a simplified approach - more sophisticated methods could be added
            
            # Calculate energy
            frame_length = 1024
            hop_length = 512
            energy = librosa.feature.rms(y=audio_data, frame_length=frame_length, hop_length=hop_length)[0]
            
            # Find energy peaks (potential speech events)
            from scipy.signal import find_peaks
            peaks, _ = find_peaks(energy, height=np.mean(energy) * 0.5)
            
            # Estimate speaking rate (peaks per second)
            duration = len(audio_data) / sample_rate
            speaking_rate = len(peaks) / duration if duration > 0 else 0.0
            
            # Estimate pause ratio (time below threshold)
            threshold = np.mean(energy) * 0.3
            low_energy_frames = np.sum(energy < threshold)
            total_frames = len(energy)
            pause_ratio = low_energy_frames / total_frames if total_frames > 0 else 0.0
            
            return {
                self.name: speaking_rate if self.name == "speaking_rate" else pause_ratio,
                "speaking_rate": speaking_rate,
                "pause_ratio": pause_ratio
            }
            
        except Exception as e:
            print(f"Timing analysis error: {e}")
            return {self.name: None}


class ClassificationMetric(BaseMetric):
    """Voice classification metrics."""
    
    def compute(self, audio_data: np.ndarray, sample_rate: int, 
                sound: Optional[parselmouth.Sound] = None, 
                results: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Compute voice classification."""
        if not self.validate_input(audio_data, sample_rate) or results is None:
            return {self.name: None}
        
        try:
            if self.name == "voice_type":
                # Simple voice type classification based on F0
                mean_f0 = results.get("mean_f0", 0)
                f0_range = results.get("f0_range", 0)
                
                if mean_f0 < 150:
                    voice_type = "bass"
                elif mean_f0 < 200:
                    voice_type = "baritone"
                elif mean_f0 < 250:
                    voice_type = "tenor"
                elif mean_f0 < 300:
                    voice_type = "alto"
                elif mean_f0 < 400:
                    voice_type = "mezzo-soprano"
                else:
                    voice_type = "soprano"
                
                # Add stability assessment
                if f0_range < 50:
                    voice_type += " (stable)"
                elif f0_range > 150:
                    voice_type += " (variable)"
                
                return {self.name: voice_type}
            
            elif self.name == "overall_quality":
                # Overall quality score based on jitter, shimmer, and HNR
                jitter = results.get("jitter_local", 0)
                shimmer = results.get("shimmer_local", 0)
                hnr = results.get("hnr", 0)
                
                # Normalize and combine (simplified scoring)
                quality_score = 100.0
                quality_score -= min(jitter * 1000, 20)  # Penalize high jitter
                quality_score -= min(shimmer * 100, 20)  # Penalize high shimmer
                quality_score += min(hnr * 2, 20)  # Reward high HNR
                
                quality_score = max(0, min(100, quality_score))  # Clamp to 0-100
                
                return {self.name: quality_score}
            
            return {self.name: None}
            
        except Exception as e:
            print(f"Classification error: {e}")
            return {self.name: None}


# Metric factory
def create_metric(name: str, parameters: Dict[str, Any] = None) -> BaseMetric:
    """Create a metric instance based on name."""
    metric_classes = {
        "duration": BasicInfoMetric,
        "sample_rate": BasicInfoMetric,
        "rms_amplitude": BasicInfoMetric,
        "zero_crossing_rate": BasicInfoMetric,
        "mean_f0": PitchMetric,
        "f0_range": PitchMetric,
        "f0_std": PitchMetric,
        "voicing_ratio": PitchMetric,
        "mean_intensity": IntensityMetric,
        "intensity_range": IntensityMetric,
        "intensity_std": IntensityMetric,
        "spectral_centroid": SpectralMetric,
        "spectral_rolloff": SpectralMetric,
        "spectral_bandwidth": SpectralMetric,
        "mfccs": SpectralMetric,
        "f1_mean": FormantMetric,
        "f2_mean": FormantMetric,
        "f3_mean": FormantMetric,
        "jitter_local": VoiceQualityMetric,
        "shimmer_local": VoiceQualityMetric,
        "hnr": VoiceQualityMetric,
        "speaking_rate": TimingMetric,
        "pause_ratio": TimingMetric,
        "voice_type": ClassificationMetric,
        "overall_quality": ClassificationMetric
    }
    
    metric_class = metric_classes.get(name)
    if metric_class is None:
        raise ValueError(f"Unknown metric: {name}")
    
    return metric_class(name, parameters)
