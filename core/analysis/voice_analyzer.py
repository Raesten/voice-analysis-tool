"""
Voice Analysis Module

This module provides comprehensive voice analysis using Praat (via parselmouth)
and librosa for acoustic feature extraction.
"""

import numpy as np
import librosa
import parselmouth
from parselmouth.praat import call
import scipy.stats as stats
from typing import Dict, List, Optional, Tuple
import warnings

# Suppress warnings for cleaner output
warnings.filterwarnings('ignore')


class VoiceAnalyzer:
    """Comprehensive voice analyzer using Praat and librosa."""
    
    def __init__(self, sample_rate=44100):
        """
        Initialize the voice analyzer.
        
        Args:
            sample_rate (int): Sample rate for audio processing
        """
        self.sample_rate = sample_rate
        
    def analyze_audio(self, audio_data: np.ndarray) -> Dict:
        """
        Perform comprehensive voice analysis on audio data.
        
        Args:
            audio_data (np.ndarray): Audio data as numpy array
            
        Returns:
            Dict: Dictionary containing all analysis results
        """
        if audio_data is None or len(audio_data) == 0:
            raise ValueError("No audio data provided for analysis")
            
        results = {}
        
        try:
            # Convert to Praat Sound object
            sound = parselmouth.Sound(audio_data, self.sample_rate)
            
            # Basic audio properties
            results['basic_info'] = self._get_basic_info(audio_data, sound)
            
            # Fundamental frequency analysis
            results['pitch'] = self._analyze_pitch(sound)
            
            # Formant analysis
            results['formants'] = self._analyze_formants(sound)
            
            # Intensity analysis
            results['intensity'] = self._analyze_intensity(sound)
            
            # Jitter and shimmer analysis
            results['voice_quality'] = self._analyze_voice_quality(sound)
            
            # Spectral analysis using librosa
            results['spectral'] = self._analyze_spectral_features(audio_data)
            
            # Rhythm and timing analysis
            results['rhythm'] = self._analyze_rhythm(audio_data)
            
            # Voice classification
            results['classification'] = self._classify_voice(results)
            
        except Exception as e:
            print(f"Analysis error: {e}")
            results['error'] = str(e)
            
        return results
        
    def _get_basic_info(self, audio_data: np.ndarray, sound: parselmouth.Sound) -> Dict:
        """Get basic audio information."""
        duration = len(audio_data) / self.sample_rate
        
        return {
            'duration': duration,
            'sample_rate': self.sample_rate,
            'samples': len(audio_data),
            'amplitude_range': [float(np.min(audio_data)), float(np.max(audio_data))],
            'rms_amplitude': float(np.sqrt(np.mean(audio_data**2))),
            'zero_crossing_rate': float(np.mean(librosa.feature.zero_crossing_rate(audio_data)))
        }
        
    def _analyze_pitch(self, sound: parselmouth.Sound) -> Dict:
        """Analyze fundamental frequency (pitch) using Praat."""
        try:
            # Extract pitch using Praat
            pitch = sound.to_pitch()
            
            # Get pitch values
            pitch_values = pitch.selected_array['frequency']
            pitch_values = pitch_values[pitch_values > 0]  # Remove unvoiced frames
            
            if len(pitch_values) == 0:
                return {'error': 'No voiced frames found'}
                
            # Calculate pitch statistics
            pitch_stats = {
                'mean_f0': float(np.mean(pitch_values)),
                'median_f0': float(np.median(pitch_values)),
                'std_f0': float(np.std(pitch_values)),
                'min_f0': float(np.min(pitch_values)),
                'max_f0': float(np.max(pitch_values)),
                'f0_range': float(np.max(pitch_values) - np.min(pitch_values)),
                'voiced_frames': len(pitch_values),
                'total_frames': len(pitch.selected_array['frequency']),
                'voicing_ratio': len(pitch_values) / len(pitch.selected_array['frequency'])
            }
            
            # Calculate semitone statistics
            if pitch_stats['mean_f0'] > 0:
                pitch_stats['f0_semitones'] = 12 * np.log2(pitch_values / pitch_stats['mean_f0'])
                pitch_stats['f0_std_semitones'] = float(np.std(pitch_stats['f0_semitones']))
            
            return pitch_stats
            
        except Exception as e:
            return {'error': f'Pitch analysis failed: {str(e)}'}
            
    def _analyze_formants(self, sound: parselmouth.Sound) -> Dict:
        """Analyze formant frequencies using Praat."""
        try:
            # Extract formants
            formant = sound.to_formant_burg()
            
            # Get formant frequencies
            formant_data = {}
            for i in range(1, 6):  # F1 to F5
                try:
                    formant_values = formant.get_value_at_time(i, 0.5, 'HERTZ')
                    if formant_values > 0:
                        formant_data[f'F{i}'] = float(formant_values)
                except:
                    continue
                    
            # Calculate formant ratios
            if 'F1' in formant_data and 'F2' in formant_data:
                formant_data['F2_F1_ratio'] = formant_data['F2'] / formant_data['F1']
            if 'F3' in formant_data and 'F2' in formant_data:
                formant_data['F3_F2_ratio'] = formant_data['F3'] / formant_data['F2']
                
            return formant_data
            
        except Exception as e:
            return {'error': f'Formant analysis failed: {str(e)}'}
            
    def _analyze_intensity(self, sound: parselmouth.Sound) -> Dict:
        """Analyze intensity (loudness) using Praat."""
        try:
            # Extract intensity
            intensity = sound.to_intensity()
            
            # Get intensity values
            intensity_values = intensity.values.T[0]
            intensity_values = intensity_values[intensity_values > 0]  # Remove silence
            
            if len(intensity_values) == 0:
                return {'error': 'No intensity data found'}
                
            # Calculate intensity statistics
            intensity_stats = {
                'mean_intensity': float(np.mean(intensity_values)),
                'median_intensity': float(np.median(intensity_values)),
                'std_intensity': float(np.std(intensity_values)),
                'min_intensity': float(np.min(intensity_values)),
                'max_intensity': float(np.max(intensity_values)),
                'intensity_range': float(np.max(intensity_values) - np.min(intensity_values))
            }
            
            return intensity_stats
            
        except Exception as e:
            return {'error': f'Intensity analysis failed: {str(e)}'}
            
    def _analyze_voice_quality(self, sound: parselmouth.Sound) -> Dict:
        """Analyze voice quality measures (jitter, shimmer) using Praat."""
        try:
            # Extract pitch for jitter calculation
            pitch = sound.to_pitch()
            pitch_values = pitch.selected_array['frequency']
            pitch_values = pitch_values[pitch_values > 0]
            
            if len(pitch_values) < 10:
                return {'error': 'Insufficient voiced frames for voice quality analysis'}
                
            # Calculate jitter (pitch period variability)
            jitter_values = np.diff(pitch_values)
            jitter_values = jitter_values[jitter_values != 0]
            
            if len(jitter_values) > 0:
                jitter = np.mean(np.abs(jitter_values)) / np.mean(pitch_values)
            else:
                jitter = 0
                
            # For shimmer, we need to extract amplitude envelope
            # This is a simplified version - full shimmer analysis would require
            # more complex Praat scripting
            intensity = sound.to_intensity()
            intensity_values = intensity.values.T[0]
            intensity_values = intensity_values[intensity_values > 0]
            
            if len(intensity_values) > 1:
                intensity_diff = np.diff(intensity_values)
                shimmer = np.mean(np.abs(intensity_diff)) / np.mean(intensity_values)
            else:
                shimmer = 0
                
            return {
                'jitter': float(jitter),
                'shimmer': float(shimmer),
                'voice_quality_score': self._calculate_voice_quality_score(jitter, shimmer)
            }
            
        except Exception as e:
            return {'error': f'Voice quality analysis failed: {str(e)}'}
            
    def _analyze_spectral_features(self, audio_data: np.ndarray) -> Dict:
        """Analyze spectral features using librosa."""
        try:
            # Extract spectral features
            spectral_centroids = librosa.feature.spectral_centroid(y=audio_data, sr=self.sample_rate)[0]
            spectral_rolloff = librosa.feature.spectral_rolloff(y=audio_data, sr=self.sample_rate)[0]
            mfccs = librosa.feature.mfcc(y=audio_data, sr=self.sample_rate, n_mfcc=13)
            
            # Calculate statistics
            spectral_stats = {
                'spectral_centroid_mean': float(np.mean(spectral_centroids)),
                'spectral_centroid_std': float(np.std(spectral_centroids)),
                'spectral_rolloff_mean': float(np.mean(spectral_rolloff)),
                'spectral_rolloff_std': float(np.std(spectral_rolloff)),
                'mfcc_means': [float(np.mean(mfccs[i])) for i in range(13)],
                'mfcc_stds': [float(np.std(mfccs[i])) for i in range(13)]
            }
            
            return spectral_stats
            
        except Exception as e:
            return {'error': f'Spectral analysis failed: {str(e)}'}
            
    def _analyze_rhythm(self, audio_data: np.ndarray) -> Dict:
        """Analyze rhythm and timing features."""
        try:
            # Extract onset times
            onset_frames = librosa.onset.onset_detect(y=audio_data, sr=self.sample_rate)
            onset_times = librosa.frames_to_time(onset_frames, sr=self.sample_rate)
            
            if len(onset_times) < 2:
                return {'error': 'Insufficient onsets for rhythm analysis'}
                
            # Calculate inter-onset intervals
            iois = np.diff(onset_times)
            
            # Calculate rhythm statistics
            rhythm_stats = {
                'onset_count': len(onset_times),
                'mean_ioi': float(np.mean(iois)),
                'std_ioi': float(np.std(iois)),
                'ioi_cv': float(np.std(iois) / np.mean(iois)) if np.mean(iois) > 0 else 0,
                'tempo_estimate': float(60.0 / np.mean(iois)) if np.mean(iois) > 0 else 0
            }
            
            return rhythm_stats
            
        except Exception as e:
            return {'error': f'Rhythm analysis failed: {str(e)}'}
            
    def _classify_voice(self, analysis_results: Dict) -> Dict:
        """Classify voice characteristics based on analysis results."""
        classification = {}
        
        try:
            # Pitch classification
            if 'pitch' in analysis_results and 'mean_f0' in analysis_results['pitch']:
                mean_f0 = analysis_results['pitch']['mean_f0']
                if mean_f0 < 165:
                    classification['pitch_category'] = 'Low'
                elif mean_f0 < 200:
                    classification['pitch_category'] = 'Medium'
                else:
                    classification['pitch_category'] = 'High'
                    
            # Voice quality classification
            if 'voice_quality' in analysis_results:
                vq = analysis_results['voice_quality']
                if 'voice_quality_score' in vq:
                    score = vq['voice_quality_score']
                    if score > 0.8:
                        classification['quality'] = 'Excellent'
                    elif score > 0.6:
                        classification['quality'] = 'Good'
                    elif score > 0.4:
                        classification['quality'] = 'Fair'
                    else:
                        classification['quality'] = 'Poor'
                        
            # Overall voice type
            if 'pitch' in analysis_results and 'formants' in analysis_results:
                pitch = analysis_results['pitch']
                formants = analysis_results['formants']
                
                if 'mean_f0' in pitch and 'F1' in formants and 'F2' in formants:
                    f0 = pitch['mean_f0']
                    f1 = formants['F1']
                    f2 = formants['F2']
                    
                    # Simple voice type classification based on F1-F2 space
                    if f1 < 500 and f2 > 1500:
                        classification['voice_type'] = 'Front vowel characteristics'
                    elif f1 > 500 and f2 < 1500:
                        classification['voice_type'] = 'Back vowel characteristics'
                    else:
                        classification['voice_type'] = 'Central vowel characteristics'
                        
        except Exception as e:
            classification['error'] = f'Classification failed: {str(e)}'
            
        return classification
        
    def _calculate_voice_quality_score(self, jitter: float, shimmer: float) -> float:
        """Calculate overall voice quality score."""
        # Normalize jitter and shimmer to 0-1 scale
        jitter_score = max(0, 1 - jitter * 100)  # Jitter typically in range 0-0.01
        shimmer_score = max(0, 1 - shimmer * 100)  # Shimmer typically in range 0-0.01
        
        # Combine scores
        quality_score = (jitter_score + shimmer_score) / 2
        return min(1.0, max(0.0, quality_score))
        
    def compare_recordings(self, recording1: Dict, recording2: Dict) -> Dict:
        """Compare two recordings and return differences."""
        comparison = {}
        
        try:
            # Compare basic features
            for feature in ['pitch', 'intensity', 'formants']:
                if feature in recording1 and feature in recording2:
                    comparison[feature] = self._compare_feature_sets(
                        recording1[feature], recording2[feature]
                    )
                    
        except Exception as e:
            comparison['error'] = f'Comparison failed: {str(e)}'
            
        return comparison
        
    def _compare_feature_sets(self, features1: Dict, features2: Dict) -> Dict:
        """Compare two feature sets and return differences."""
        comparison = {}
        
        for key in features1:
            if key in features2 and isinstance(features1[key], (int, float)):
                diff = features2[key] - features1[key]
                percent_change = (diff / features1[key]) * 100 if features1[key] != 0 else 0
                
                comparison[key] = {
                    'value1': features1[key],
                    'value2': features2[key],
                    'difference': diff,
                    'percent_change': percent_change
                }
                
        return comparison
