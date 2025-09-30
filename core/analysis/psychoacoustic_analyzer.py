"""
Psychoacoustic Analysis Module

This module provides comprehensive vocal parameter analysis based on Storm's VOIAS
(Voice Analysis for Interdisciplinary Assessment System) methodology.
"""

import os
import numpy as np
import librosa
import parselmouth
from parselmouth.praat import call
import scipy.stats as stats
from typing import Dict, Optional, Tuple
import warnings

# Suppress warnings for cleaner output
warnings.filterwarnings('ignore')


class PsychoacousticAnalyzer:
    """Comprehensive psychoacoustic analyzer for vocal parameters."""
    
    def __init__(self, sample_rate=44100):
        """
        Initialize the psychoacoustic analyzer.
        
        Args:
            sample_rate (int): Sample rate for audio processing
        """
        self.sample_rate = sample_rate
        
        # Praat analysis parameters
        self.pitch_floor = 50.0  # Hz - low enough for male voices
        self.pitch_ceiling = 500.0  # Hz - high enough for female voices
        self.silence_threshold = 0.03  # Relative amplitude threshold for silence
        self.voicing_threshold = 0.45  # Voicing threshold for Praat
        
    def analyze_audio(self, file_path: str) -> Dict:
        """
        Perform comprehensive psychoacoustic analysis on an audio file.
        
        Args:
            file_path (str): Path to the audio file to analyze
            
        Returns:
            Dict: Dictionary containing all analysis results
        """
        if not os.path.exists(file_path):
            return {'error': f'File not found: {file_path}'}
            
        try:
            # Load audio with librosa for general analysis
            audio_data, sr = librosa.load(file_path, sr=self.sample_rate)
            
            # Create Praat Sound object for detailed analysis
            sound = parselmouth.Sound(file_path)
            
            # Initialize results dictionary
            results = {
                'file_path': file_path,
                'duration': len(audio_data) / sr,
                'sample_rate': sr
            }
            
            # 1. Fundamental Frequency (F0) Analysis
            f0_results = self._analyze_fundamental_frequency(sound)
            results.update(f0_results)
            
            # 2. Intensity Analysis
            intensity_results = self._analyze_intensity(sound)
            results.update(intensity_results)
            
            # 3. Spectral Analysis
            spectral_results = self._analyze_spectral_features(audio_data, sr)
            results.update(spectral_results)
            
            # 4. Formant Analysis
            formant_results = self._analyze_formants(sound)
            results.update(formant_results)
            
            # 5. Voice Quality Analysis (Jitter/Shimmer)
            quality_results = self._analyze_voice_quality(sound)
            results.update(quality_results)
            
            # 6. Timing and Rhythm Analysis
            timing_results = self._analyze_timing(audio_data, sr)
            results.update(timing_results)
            
            # 7. Overall Voice Classification
            classification = self._classify_voice(results)
            results['classification'] = classification
            
            return results
            
        except Exception as e:
            return {'error': f'Analysis failed: {str(e)}'}
            
    def _analyze_fundamental_frequency(self, sound: parselmouth.Sound) -> Dict:
        """Analyze fundamental frequency (pitch) using Praat."""
        try:
            # Extract pitch using Praat's autocorrelation method
            pitch = sound.to_pitch(
                time_step=0.01,
                pitch_floor=self.pitch_floor,
                pitch_ceiling=self.pitch_ceiling,
                silence_threshold=self.silence_threshold,
                voicing_threshold=self.voicing_threshold
            )
            
            # Get pitch values
            pitch_values = pitch.selected_array['frequency']
            pitch_values = pitch_values[pitch_values > 0]  # Remove unvoiced frames
            
            if len(pitch_values) == 0:
                return {
                    'mean_f0': 0.0,
                    'min_f0': 0.0,
                    'max_f0': 0.0,
                    'f0_range': 0.0,
                    'f0_std': 0.0,
                    'voicing_ratio': 0.0,
                    'f0_semitones': 0.0
                }
            
            # Calculate F0 statistics
            mean_f0 = np.mean(pitch_values)
            min_f0 = np.min(pitch_values)
            max_f0 = np.max(pitch_values)
            f0_range = max_f0 - min_f0
            f0_std = np.std(pitch_values)
            
            # Calculate voicing ratio
            total_frames = len(pitch.selected_array['frequency'])
            voiced_frames = len(pitch_values)
            voicing_ratio = voiced_frames / total_frames if total_frames > 0 else 0
            
            # Calculate F0 range in semitones
            f0_semitones = 12 * np.log2(max_f0 / min_f0) if min_f0 > 0 else 0
            
            return {
                'mean_f0': float(mean_f0),
                'min_f0': float(min_f0),
                'max_f0': float(max_f0),
                'f0_range': float(f0_range),
                'f0_std': float(f0_std),
                'voicing_ratio': float(voicing_ratio),
                'f0_semitones': float(f0_semitones)
            }
            
        except Exception as e:
            return {'f0_error': str(e)}
            
    def _analyze_intensity(self, sound: parselmouth.Sound) -> Dict:
        """Analyze intensity (loudness) using Praat."""
        try:
            # Extract intensity
            intensity = sound.to_intensity(
                minimum_pitch=self.pitch_floor,
                time_step=0.01
            )
            
            # Get intensity values
            intensity_values = intensity.values.T[0]
            intensity_values = intensity_values[intensity_values > 0]  # Remove silence
            
            if len(intensity_values) == 0:
                return {
                    'mean_intensity': 0.0,
                    'max_intensity': 0.0,
                    'intensity_range': 0.0,
                    'intensity_std': 0.0
                }
            
            # Calculate intensity statistics
            mean_intensity = np.mean(intensity_values)
            max_intensity = np.max(intensity_values)
            intensity_range = max_intensity - np.min(intensity_values)
            intensity_std = np.std(intensity_values)
            
            return {
                'mean_intensity': float(mean_intensity),
                'max_intensity': float(max_intensity),
                'intensity_range': float(intensity_range),
                'intensity_std': float(intensity_std)
            }
            
        except Exception as e:
            return {'intensity_error': str(e)}
            
    def _analyze_spectral_features(self, audio_data: np.ndarray, sr: int) -> Dict:
        """Analyze spectral features using librosa."""
        try:
            # Spectral centroid (brightness)
            spectral_centroids = librosa.feature.spectral_centroid(y=audio_data, sr=sr)[0]
            mean_spectral_centroid = np.mean(spectral_centroids)
            
            # Spectral rolloff
            spectral_rolloff = librosa.feature.spectral_rolloff(y=audio_data, sr=sr)[0]
            mean_spectral_rolloff = np.mean(spectral_rolloff)
            
            # Spectral bandwidth
            spectral_bandwidth = librosa.feature.spectral_bandwidth(y=audio_data, sr=sr)[0]
            mean_spectral_bandwidth = np.mean(spectral_bandwidth)
            
            # Zero crossing rate
            zcr = librosa.feature.zero_crossing_rate(audio_data)[0]
            mean_zcr = np.mean(zcr)
            
            # MFCC features
            mfccs = librosa.feature.mfcc(y=audio_data, sr=sr, n_mfcc=13)
            mfcc_means = [np.mean(mfccs[i]) for i in range(13)]
            
            return {
                'spectral_centroid': float(mean_spectral_centroid),
                'spectral_rolloff': float(mean_spectral_rolloff),
                'spectral_bandwidth': float(mean_spectral_bandwidth),
                'zero_crossing_rate': float(mean_zcr),
                'mfcc_means': [float(x) for x in mfcc_means]
            }
            
        except Exception as e:
            return {'spectral_error': str(e)}
            
    def _analyze_formants(self, sound: parselmouth.Sound) -> Dict:
        """Analyze formant frequencies using Praat."""
        try:
            # Extract formants using Burg's method
            formant = sound.to_formant_burg(
                time_step=0.01,
                max_formant=5500,
                number_of_formants=5
            )
            
            # Get formant frequencies at the middle of the sound
            mid_time = sound.duration / 2
            
            formants = {}
            for i in range(1, 6):  # F1 to F5
                try:
                    f_value = formant.get_value_at_time(i, mid_time, 'HERTZ')
                    if f_value > 0:
                        formants[f'F{i}'] = float(f_value)
                except:
                    continue
            
            # Calculate formant ratios
            if 'F1' in formants and 'F2' in formants:
                formants['F2_F1_ratio'] = formants['F2'] / formants['F1']
            if 'F3' in formants and 'F2' in formants:
                formants['F3_F2_ratio'] = formants['F3'] / formants['F2']
                
            return formants
            
        except Exception as e:
            return {'formant_error': str(e)}
            
    def _analyze_voice_quality(self, sound: parselmouth.Sound) -> Dict:
        """Analyze voice quality measures (jitter, shimmer) using Praat."""
        try:
            # Extract pitch for voice quality analysis
            pitch = sound.to_pitch(
                time_step=0.01,
                pitch_floor=self.pitch_floor,
                pitch_ceiling=self.pitch_ceiling
            )
            
            # Get voiced parts
            pitch_values = pitch.selected_array['frequency']
            voiced_frames = pitch_values > 0
            
            if np.sum(voiced_frames) < 10:  # Need sufficient voiced frames
                return {
                    'jitter_local': 0.0,
                    'jitter_rap': 0.0,
                    'jitter_ppq5': 0.0,
                    'shimmer_local': 0.0,
                    'shimmer_apq3': 0.0,
                    'shimmer_apq5': 0.0,
                    'shimmer_apq11': 0.0
                }
            
            # Calculate jitter (frequency variation)
            jitter_local = call(pitch, "Get jitter (local)", 0, 0, 0.0001, 0.02, 1.3)
            jitter_rap = call(pitch, "Get jitter (rap)", 0, 0, 0.0001, 0.02, 1.3)
            jitter_ppq5 = call(pitch, "Get jitter (ppq5)", 0, 0, 0.0001, 0.02, 1.3)
            
            # Calculate shimmer (amplitude variation)
            shimmer_local = call(sound, "Get shimmer (local)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
            shimmer_apq3 = call(sound, "Get shimmer (apq3)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
            shimmer_apq5 = call(sound, "Get shimmer (apq5)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
            shimmer_apq11 = call(sound, "Get shimmer (apq11)", 0, 0, 0.0001, 0.02, 1.3, 1.6)
            
            return {
                'jitter_local': float(jitter_local),
                'jitter_rap': float(jitter_rap),
                'jitter_ppq5': float(jitter_ppq5),
                'shimmer_local': float(shimmer_local),
                'shimmer_apq3': float(shimmer_apq3),
                'shimmer_apq5': float(shimmer_apq5),
                'shimmer_apq11': float(shimmer_apq11)
            }
            
        except Exception as e:
            return {'quality_error': str(e)}
            
    def _analyze_timing(self, audio_data: np.ndarray, sr: int) -> Dict:
        """Analyze timing and rhythm features."""
        try:
            # Calculate duration
            duration = len(audio_data) / sr
            
            # Voice activity detection (simple threshold-based)
            frame_length = 1024
            hop_length = 512
            
            # Calculate RMS energy for each frame
            rms = librosa.feature.rms(y=audio_data, frame_length=frame_length, hop_length=hop_length)[0]
            
            # Simple voice activity detection
            silence_threshold = np.percentile(rms, 20)  # Bottom 20% as silence
            voice_activity = rms > silence_threshold
            
            # Calculate voice/silence ratios
            total_frames = len(voice_activity)
            voiced_frames = np.sum(voice_activity)
            voice_ratio = voiced_frames / total_frames if total_frames > 0 else 0
            
            # Calculate continuous voice segments
            voice_segments = []
            current_segment = 0
            
            for is_voice in voice_activity:
                if is_voice:
                    current_segment += 1
                else:
                    if current_segment > 0:
                        voice_segments.append(current_segment)
                        current_segment = 0
            
            # Add final segment if it ends with voice
            if current_segment > 0:
                voice_segments.append(current_segment)
            
            # Calculate segment statistics
            if voice_segments:
                mean_segment_length = np.mean(voice_segments) * hop_length / sr
                max_segment_length = np.max(voice_segments) * hop_length / sr
                segment_count = len(voice_segments)
            else:
                mean_segment_length = 0.0
                max_segment_length = 0.0
                segment_count = 0
            
            return {
                'duration': float(duration),
                'voice_ratio': float(voice_ratio),
                'mean_segment_length': float(mean_segment_length),
                'max_segment_length': float(max_segment_length),
                'segment_count': int(segment_count)
            }
            
        except Exception as e:
            return {'timing_error': str(e)}
            
    def _classify_voice(self, results: Dict) -> Dict:
        """Classify voice characteristics based on analysis results."""
        classification = {}
        
        try:
            # Pitch classification
            if 'mean_f0' in results and results['mean_f0'] > 0:
                mean_f0 = results['mean_f0']
                if mean_f0 < 165:
                    classification['pitch_category'] = 'Low'
                elif mean_f0 < 200:
                    classification['pitch_category'] = 'Medium'
                else:
                    classification['pitch_category'] = 'High'
            
            # Voice quality classification
            if 'jitter_local' in results and 'shimmer_local' in results:
                jitter = results['jitter_local']
                shimmer = results['shimmer_local']
                
                # Simple quality score (lower is better)
                quality_score = 1.0 - min(1.0, (jitter * 100 + shimmer * 100) / 2)
                
                if quality_score > 0.8:
                    classification['quality'] = 'Excellent'
                elif quality_score > 0.6:
                    classification['quality'] = 'Good'
                elif quality_score > 0.4:
                    classification['quality'] = 'Fair'
                else:
                    classification['quality'] = 'Poor'
                    
                classification['quality_score'] = quality_score
            
            # Spectral brightness classification
            if 'spectral_centroid' in results:
                centroid = results['spectral_centroid']
                if centroid > 2000:
                    classification['brightness'] = 'Bright'
                elif centroid > 1500:
                    classification['brightness'] = 'Medium'
                else:
                    classification['brightness'] = 'Dark'
            
            # Overall voice type
            if 'mean_f0' in results and 'F1' in results and 'F2' in results:
                f0 = results['mean_f0']
                f1 = results['F1']
                f2 = results['F2']
                
                # Simple voice type classification
                if f1 < 500 and f2 > 1500:
                    classification['voice_type'] = 'Front vowel characteristics'
                elif f1 > 500 and f2 < 1500:
                    classification['voice_type'] = 'Back vowel characteristics'
                else:
                    classification['voice_type'] = 'Central vowel characteristics'
                    
        except Exception as e:
            classification['error'] = str(e)
            
        return classification


def analyze_audio(file_path: str) -> Dict:
    """
    Simple function to analyze audio file and return vocal parameters.
    
    Args:
        file_path (str): Path to the audio file to analyze
        
    Returns:
        Dict: Dictionary containing analysis results
    """
    analyzer = PsychoacousticAnalyzer()
    return analyzer.analyze_audio(file_path)
