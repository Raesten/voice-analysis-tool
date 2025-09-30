"""
Advanced Acoustic Analysis Engine for Voice Analysis Tool

This module provides comprehensive acoustic analysis capabilities for research use,
including VOIAS-2 features, formant analysis, and depression-specific markers.
"""

import numpy as np
import librosa
import librosa.display
from scipy import signal
from scipy.stats import skew, kurtosis
from typing import Dict, List, Optional, Any, Tuple
import warnings
warnings.filterwarnings('ignore')


class AdvancedAcousticAnalyzer:
    """Advanced acoustic analysis engine for research applications."""
    
    def __init__(self):
        """Initialize the advanced acoustic analyzer."""
        self.sample_rate = 44100
        self.frame_length = 2048
        self.hop_length = 512
        
    def analyze_voice_comprehensive(self, audio_data: np.ndarray, 
                                  sample_rate: int = 44100) -> Dict[str, Any]:
        """
        Perform comprehensive voice analysis including VOIAS-2 features.
        
        Args:
            audio_data: Audio signal as numpy array
            sample_rate: Sample rate of the audio
            
        Returns:
            Dict containing comprehensive analysis results
        """
        self.sample_rate = sample_rate
        
        # Basic analysis
        basic_results = self._analyze_basic_features(audio_data)
        
        # VOIAS-2 features
        voias2_results = self._analyze_voias2_features(audio_data)
        
        # Advanced formant analysis
        formant_results = self._analyze_formants_advanced(audio_data)
        
        # Spectral and cepstral features
        spectral_results = self._analyze_spectral_features(audio_data)
        
        # Depression-specific markers
        depression_markers = self._analyze_depression_markers(audio_data)
        
        # Combine all results
        comprehensive_results = {
            **basic_results,
            **voias2_results,
            **formant_results,
            **spectral_results,
            **depression_markers
        }
        
        return comprehensive_results
        
    def _analyze_basic_features(self, audio_data: np.ndarray) -> Dict[str, Any]:
        """Analyze basic acoustic features."""
        try:
            # Fundamental frequency
            f0, voiced_flag, voiced_probs = librosa.pyin(
                audio_data,
                fmin=librosa.note_to_hz('C2'),
                fmax=librosa.note_to_hz('C7'),
                sr=self.sample_rate,
                frame_length=self.frame_length,
                hop_length=self.hop_length
            )
            
            # Filter voiced frames
            valid_f0 = f0[voiced_flag]
            
            if len(valid_f0) == 0:
                return {
                    'mean_f0': 0,
                    'f0_std': 0,
                    'f0_range': 0,
                    'f0_semitones': 0,
                    'voicing_ratio': 0
                }
                
            # F0 statistics
            mean_f0 = np.mean(valid_f0)
            f0_std = np.std(valid_f0)
            f0_range = np.max(valid_f0) - np.min(valid_f0)
            f0_semitones = 12 * np.log2(np.max(valid_f0) / np.min(valid_f0)) if np.min(valid_f0) > 0 else 0
            voicing_ratio = np.sum(voiced_flag) / len(voiced_flag)
            
            # Intensity
            rms = librosa.feature.rms(y=audio_data, frame_length=self.frame_length, hop_length=self.hop_length)[0]
            mean_intensity = np.mean(librosa.amplitude_to_db(rms))
            intensity_std = np.std(librosa.amplitude_to_db(rms))
            
            return {
                'mean_f0': float(mean_f0),
                'f0_std': float(f0_std),
                'f0_range': float(f0_range),
                'f0_semitones': float(f0_semitones),
                'voicing_ratio': float(voicing_ratio),
                'mean_intensity': float(mean_intensity),
                'intensity_std': float(intensity_std)
            }
            
        except Exception as e:
            return {
                'mean_f0': 0,
                'f0_std': 0,
                'f0_range': 0,
                'f0_semitones': 0,
                'voicing_ratio': 0,
                'mean_intensity': 0,
                'intensity_std': 0,
                'basic_error': str(e)
            }
            
    def _analyze_voias2_features(self, audio_data: np.ndarray) -> Dict[str, Any]:
        """Analyze VOIAS-2 features including jitter, shimmer, and HNR."""
        try:
            # Extract pitch for jitter calculation
            f0, voiced_flag, _ = librosa.pyin(
                audio_data,
                fmin=librosa.note_to_hz('C2'),
                fmax=librosa.note_to_hz('C7'),
                sr=self.sample_rate,
                frame_length=self.frame_length,
                hop_length=self.hop_length
            )
            
            valid_f0 = f0[voiced_flag]
            
            if len(valid_f0) < 10:
                return {
                    'jitter_local': 0,
                    'jitter_rap': 0,
                    'jitter_ppq5': 0,
                    'shimmer_local': 0,
                    'shimmer_apq3': 0,
                    'shimmer_apq5': 0,
                    'hnr': 0,
                    'hnr_std': 0
                }
                
            # Calculate periods
            periods = 1.0 / valid_f0
            
            # Jitter measures
            jitter_local = self._calculate_jitter_local(periods)
            jitter_rap = self._calculate_jitter_rap(periods)
            jitter_ppq5 = self._calculate_jitter_ppq5(periods)
            
            # Shimmer measures
            shimmer_local = self._calculate_shimmer_local(audio_data, periods)
            shimmer_apq3 = self._calculate_shimmer_apq3(audio_data, periods)
            shimmer_apq5 = self._calculate_shimmer_apq5(audio_data, periods)
            
            # Harmonics-to-Noise Ratio
            hnr, hnr_std = self._calculate_hnr(audio_data)
            
            return {
                'jitter_local': float(jitter_local),
                'jitter_rap': float(jitter_rap),
                'jitter_ppq5': float(jitter_ppq5),
                'shimmer_local': float(shimmer_local),
                'shimmer_apq3': float(shimmer_apq3),
                'shimmer_apq5': float(shimmer_apq5),
                'hnr': float(hnr),
                'hnr_std': float(hnr_std)
            }
            
        except Exception as e:
            return {
                'jitter_local': 0,
                'jitter_rap': 0,
                'jitter_ppq5': 0,
                'shimmer_local': 0,
                'shimmer_apq3': 0,
                'shimmer_apq5': 0,
                'hnr': 0,
                'hnr_std': 0,
                'voias2_error': str(e)
            }
            
    def _calculate_jitter_local(self, periods: np.ndarray) -> float:
        """Calculate local jitter (period-to-period variation)."""
        if len(periods) < 2:
            return 0.0
            
        period_diffs = np.abs(np.diff(periods))
        return np.mean(period_diffs) / np.mean(periods)
        
    def _calculate_jitter_rap(self, periods: np.ndarray) -> float:
        """Calculate RAP jitter (relative average perturbation)."""
        if len(periods) < 3:
            return 0.0
            
        # RAP uses 3-point average
        period_avg = np.convolve(periods, np.ones(3)/3, mode='valid')
        period_diffs = np.abs(periods[1:-1] - period_avg)
        return np.mean(period_diffs) / np.mean(periods)
        
    def _calculate_jitter_ppq5(self, periods: np.ndarray) -> float:
        """Calculate PPQ5 jitter (5-point period perturbation quotient)."""
        if len(periods) < 5:
            return 0.0
            
        # PPQ5 uses 5-point average
        period_avg = np.convolve(periods, np.ones(5)/5, mode='valid')
        period_diffs = np.abs(periods[2:-2] - period_avg)
        return np.mean(period_diffs) / np.mean(periods)
        
    def _calculate_shimmer_local(self, audio_data: np.ndarray, periods: np.ndarray) -> float:
        """Calculate local shimmer (amplitude variation)."""
        if len(periods) < 2:
            return 0.0
            
        # Calculate amplitudes for each period
        amplitudes = []
        for i in range(len(periods) - 1):
            start_sample = int(i * self.hop_length)
            end_sample = int((i + 1) * self.hop_length)
            if end_sample < len(audio_data):
                period_audio = audio_data[start_sample:end_sample]
                amplitudes.append(np.sqrt(np.mean(period_audio**2)))
                
        if len(amplitudes) < 2:
            return 0.0
            
        amplitude_diffs = np.abs(np.diff(amplitudes))
        return np.mean(amplitude_diffs) / np.mean(amplitudes)
        
    def _calculate_shimmer_apq3(self, audio_data: np.ndarray, periods: np.ndarray) -> float:
        """Calculate APQ3 shimmer (3-point amplitude perturbation quotient)."""
        if len(periods) < 3:
            return 0.0
            
        # Calculate amplitudes
        amplitudes = []
        for i in range(len(periods) - 1):
            start_sample = int(i * self.hop_length)
            end_sample = int((i + 1) * self.hop_length)
            if end_sample < len(audio_data):
                period_audio = audio_data[start_sample:end_sample]
                amplitudes.append(np.sqrt(np.mean(period_audio**2)))
                
        if len(amplitudes) < 3:
            return 0.0
            
        # APQ3 uses 3-point average
        amp_avg = np.convolve(amplitudes, np.ones(3)/3, mode='valid')
        amp_diffs = np.abs(amplitudes[1:-1] - amp_avg)
        return np.mean(amp_diffs) / np.mean(amplitudes)
        
    def _calculate_shimmer_apq5(self, audio_data: np.ndarray, periods: np.ndarray) -> float:
        """Calculate APQ5 shimmer (5-point amplitude perturbation quotient)."""
        if len(periods) < 5:
            return 0.0
            
        # Calculate amplitudes
        amplitudes = []
        for i in range(len(periods) - 1):
            start_sample = int(i * self.hop_length)
            end_sample = int((i + 1) * self.hop_length)
            if end_sample < len(audio_data):
                period_audio = audio_data[start_sample:end_sample]
                amplitudes.append(np.sqrt(np.mean(period_audio**2)))
                
        if len(amplitudes) < 5:
            return 0.0
            
        # APQ5 uses 5-point average
        amp_avg = np.convolve(amplitudes, np.ones(5)/5, mode='valid')
        amp_diffs = np.abs(amplitudes[2:-2] - amp_avg)
        return np.mean(amp_diffs) / np.mean(amplitudes)
        
    def _calculate_hnr(self, audio_data: np.ndarray) -> Tuple[float, float]:
        """Calculate Harmonics-to-Noise Ratio."""
        try:
            # Use autocorrelation method for HNR
            autocorr = np.correlate(audio_data, audio_data, mode='full')
            autocorr = autocorr[autocorr.size // 2:]
            
            # Find peaks in autocorrelation
            peaks, _ = signal.find_peaks(autocorr, height=0.1 * np.max(autocorr))
            
            if len(peaks) < 2:
                return 0.0, 0.0
                
            # Calculate HNR as ratio of first peak to noise floor
            first_peak = autocorr[peaks[0]]
            noise_floor = np.mean(autocorr[peaks[1:]])
            
            if noise_floor > 0:
                hnr = 20 * np.log10(first_peak / noise_floor)
            else:
                hnr = 0.0
                
            # Calculate HNR standard deviation across frames
            frame_hnr = []
            frame_length = self.frame_length
            hop_length = self.hop_length
            
            for i in range(0, len(audio_data) - frame_length, hop_length):
                frame = audio_data[i:i + frame_length]
                frame_autocorr = np.correlate(frame, frame, mode='full')
                frame_autocorr = frame_autocorr[frame_autocorr.size // 2:]
                
                frame_peaks, _ = signal.find_peaks(frame_autocorr, height=0.1 * np.max(frame_autocorr))
                
                if len(frame_peaks) >= 2:
                    frame_first_peak = frame_autocorr[frame_peaks[0]]
                    frame_noise_floor = np.mean(frame_autocorr[frame_peaks[1:]])
                    
                    if frame_noise_floor > 0:
                        frame_hnr_val = 20 * np.log10(frame_first_peak / frame_noise_floor)
                        frame_hnr.append(frame_hnr_val)
                        
            hnr_std = np.std(frame_hnr) if frame_hnr else 0.0
            
            return hnr, hnr_std
            
        except Exception:
            return 0.0, 0.0
            
    def _analyze_formants_advanced(self, audio_data: np.ndarray) -> Dict[str, Any]:
        """Analyze advanced formant features including F1, F2, and bandwidths."""
        try:
            # Use librosa for formant analysis
            stft = librosa.stft(audio_data, n_fft=self.frame_length, hop_length=self.hop_length)
            magnitude = np.abs(stft)
            
            # Find formants using peak picking
            formant_frequencies = []
            formant_bandwidths = []
            
            for frame_idx in range(magnitude.shape[1]):
                frame_spectrum = magnitude[:, frame_idx]
                freqs = librosa.fft_frequencies(sr=self.sample_rate, n_fft=self.frame_length)
                
                # Find peaks in spectrum
                peaks, properties = signal.find_peaks(
                    frame_spectrum, 
                    height=0.1 * np.max(frame_spectrum),
                    distance=50  # Minimum distance between peaks
                )
                
                if len(peaks) >= 2:
                    # Get top 4 peaks (F1, F2, F3, F4)
                    peak_heights = frame_spectrum[peaks]
                    top_peaks = peaks[np.argsort(peak_heights)[-4:]]
                    top_peaks = np.sort(top_peaks)
                    
                    frame_formants = freqs[top_peaks]
                    formant_frequencies.append(frame_formants)
                    
                    # Calculate bandwidths (simplified)
                    frame_bandwidths = []
                    for peak in top_peaks:
                        # Find -3dB points around peak
                        peak_height = frame_spectrum[peak]
                        threshold = peak_height / np.sqrt(2)
                        
                        # Find left and right boundaries
                        left_idx = peak
                        right_idx = peak
                        
                        while left_idx > 0 and frame_spectrum[left_idx] > threshold:
                            left_idx -= 1
                            
                        while right_idx < len(frame_spectrum) - 1 and frame_spectrum[right_idx] > threshold:
                            right_idx += 1
                            
                        bandwidth = freqs[right_idx] - freqs[left_idx]
                        frame_bandwidths.append(bandwidth)
                        
                    formant_bandwidths.append(frame_bandwidths)
                    
            if not formant_frequencies:
                return {
                    'f1_mean': 0,
                    'f1_std': 0,
                    'f2_mean': 0,
                    'f2_std': 0,
                    'f3_mean': 0,
                    'f3_std': 0,
                    'f4_mean': 0,
                    'f4_std': 0,
                    'f1_bandwidth_mean': 0,
                    'f2_bandwidth_mean': 0,
                    'f3_bandwidth_mean': 0,
                    'f4_bandwidth_mean': 0
                }
                
            # Calculate statistics for each formant
            formant_frequencies = np.array(formant_frequencies)
            formant_bandwidths = np.array(formant_bandwidths)
            
            results = {}
            
            # F1-F4 means and standard deviations
            for i, formant_name in enumerate(['f1', 'f2', 'f3', 'f4']):
                if i < formant_frequencies.shape[1]:
                    results[f'{formant_name}_mean'] = float(np.mean(formant_frequencies[:, i]))
                    results[f'{formant_name}_std'] = float(np.std(formant_frequencies[:, i]))
                else:
                    results[f'{formant_name}_mean'] = 0.0
                    results[f'{formant_name}_std'] = 0.0
                    
            # Formant bandwidths
            for i, formant_name in enumerate(['f1', 'f2', 'f3', 'f4']):
                if i < formant_bandwidths.shape[1]:
                    results[f'{formant_name}_bandwidth_mean'] = float(np.mean(formant_bandwidths[:, i]))
                else:
                    results[f'{formant_name}_bandwidth_mean'] = 0.0
                    
            return results
            
        except Exception as e:
            return {
                'f1_mean': 0,
                'f1_std': 0,
                'f2_mean': 0,
                'f2_std': 0,
                'f3_mean': 0,
                'f3_std': 0,
                'f4_mean': 0,
                'f4_std': 0,
                'f1_bandwidth_mean': 0,
                'f2_bandwidth_mean': 0,
                'f3_bandwidth_mean': 0,
                'f4_bandwidth_mean': 0,
                'formant_error': str(e)
            }
            
    def _analyze_spectral_features(self, audio_data: np.ndarray) -> Dict[str, Any]:
        """Analyze spectral and cepstral features."""
        try:
            # Spectral centroid
            spectral_centroid = librosa.feature.spectral_centroid(y=audio_data, sr=self.sample_rate)[0]
            
            # Spectral rolloff
            spectral_rolloff = librosa.feature.spectral_rolloff(y=audio_data, sr=self.sample_rate)[0]
            
            # Spectral bandwidth
            spectral_bandwidth = librosa.feature.spectral_bandwidth(y=audio_data, sr=self.sample_rate)[0]
            
            # Spectral slope
            spectral_slope = self._calculate_spectral_slope(audio_data)
            
            # Cepstral Peak Prominence (CPP)
            cpp = self._calculate_cpp(audio_data)
            
            # MFCCs
            mfccs = librosa.feature.mfcc(y=audio_data, sr=self.sample_rate, n_mfcc=13)
            
            # Spectral contrast
            spectral_contrast = librosa.feature.spectral_contrast(y=audio_data, sr=self.sample_rate)
            
            return {
                'spectral_centroid_mean': float(np.mean(spectral_centroid)),
                'spectral_centroid_std': float(np.std(spectral_centroid)),
                'spectral_rolloff_mean': float(np.mean(spectral_rolloff)),
                'spectral_rolloff_std': float(np.std(spectral_rolloff)),
                'spectral_bandwidth_mean': float(np.mean(spectral_bandwidth)),
                'spectral_bandwidth_std': float(np.std(spectral_bandwidth)),
                'spectral_slope': float(spectral_slope),
                'cpp': float(cpp),
                'mfcc1_mean': float(np.mean(mfccs[0])),
                'mfcc1_std': float(np.std(mfccs[0])),
                'mfcc2_mean': float(np.mean(mfccs[1])),
                'mfcc2_std': float(np.std(mfccs[1])),
                'spectral_contrast_mean': float(np.mean(spectral_contrast)),
                'spectral_contrast_std': float(np.std(spectral_contrast))
            }
            
        except Exception as e:
            return {
                'spectral_centroid_mean': 0,
                'spectral_centroid_std': 0,
                'spectral_rolloff_mean': 0,
                'spectral_rolloff_std': 0,
                'spectral_bandwidth_mean': 0,
                'spectral_bandwidth_std': 0,
                'spectral_slope': 0,
                'cpp': 0,
                'mfcc1_mean': 0,
                'mfcc1_std': 0,
                'mfcc2_mean': 0,
                'mfcc2_std': 0,
                'spectral_contrast_mean': 0,
                'spectral_contrast_std': 0,
                'spectral_error': str(e)
            }
            
    def _calculate_spectral_slope(self, audio_data: np.ndarray) -> float:
        """Calculate spectral slope (linear regression of log magnitude spectrum)."""
        try:
            # Compute power spectrum
            freqs = np.fft.fftfreq(len(audio_data), 1/self.sample_rate)
            fft = np.fft.fft(audio_data)
            power_spectrum = np.abs(fft)**2
            
            # Take only positive frequencies
            positive_freqs = freqs[:len(freqs)//2]
            positive_power = power_spectrum[:len(power_spectrum)//2]
            
            # Convert to log scale
            log_freqs = np.log10(positive_freqs[1:])  # Skip DC component
            log_power = np.log10(positive_power[1:])
            
            # Linear regression
            if len(log_freqs) > 1:
                slope, _ = np.polyfit(log_freqs, log_power, 1)
                return float(slope)
            else:
                return 0.0
                
        except Exception:
            return 0.0
            
    def _calculate_cpp(self, audio_data: np.ndarray) -> float:
        """Calculate Cepstral Peak Prominence."""
        try:
            # Compute cepstrum
            fft = np.fft.fft(audio_data)
            log_spectrum = np.log(np.abs(fft) + 1e-10)
            cepstrum = np.fft.ifft(log_spectrum).real
            
            # Find peak in cepstrum (excluding DC component)
            cepstrum_positive = cepstrum[1:len(cepstrum)//2]
            
            if len(cepstrum_positive) > 0:
                peak_idx = np.argmax(cepstrum_positive)
                peak_value = cepstrum_positive[peak_idx]
                
                # Calculate prominence as peak minus mean
                mean_value = np.mean(cepstrum_positive)
                prominence = peak_value - mean_value
                
                return float(prominence)
            else:
                return 0.0
                
        except Exception:
            return 0.0
            
    def _analyze_depression_markers(self, audio_data: np.ndarray) -> Dict[str, Any]:
        """Analyze depression-specific voice markers."""
        try:
            # Get basic features first
            basic_results = self._analyze_basic_features(audio_data)
            voias2_results = self._analyze_voias2_features(audio_data)
            
            # Depression markers based on research
            mean_f0 = basic_results.get('mean_f0', 0)
            f0_std = basic_results.get('f0_std', 0)
            jitter_local = voias2_results.get('jitter_local', 0)
            shimmer_local = voias2_results.get('shimmer_local', 0)
            hnr = voias2_results.get('hnr', 0)
            
            # Calculate depression risk indicators
            depression_risk = 0.0
            
            # Lower F0 is associated with depression
            if mean_f0 > 0:
                f0_depression_score = max(0, (200 - mean_f0) / 200)  # Normalize to 0-1
                depression_risk += f0_depression_score * 0.3
                
            # Higher jitter is associated with depression
            if jitter_local > 0:
                jitter_depression_score = min(1.0, jitter_local / 0.01)  # Normalize to 0-1
                depression_risk += jitter_depression_score * 0.25
                
            # Higher shimmer is associated with depression
            if shimmer_local > 0:
                shimmer_depression_score = min(1.0, shimmer_local / 0.1)  # Normalize to 0-1
                depression_risk += shimmer_depression_score * 0.25
                
            # Lower HNR is associated with depression
            if hnr > 0:
                hnr_depression_score = max(0, (20 - hnr) / 20)  # Normalize to 0-1
                depression_risk += hnr_depression_score * 0.2
                
            # Voice stability (lower is better for depression detection)
            voice_stability = 1.0 - min(1.0, (jitter_local + shimmer_local) / 2.0)
            
            # Vocal energy (lower is associated with depression)
            mean_intensity = basic_results.get('mean_intensity', 0)
            energy_score = max(0, (60 - mean_intensity) / 60) if mean_intensity > 0 else 0
            
            return {
                'depression_risk_score': float(depression_risk),
                'voice_stability': float(voice_stability),
                'energy_score': float(energy_score),
                'f0_depression_indicator': float(f0_depression_score) if mean_f0 > 0 else 0,
                'jitter_depression_indicator': float(jitter_depression_score) if jitter_local > 0 else 0,
                'shimmer_depression_indicator': float(shimmer_depression_score) if shimmer_local > 0 else 0,
                'hnr_depression_indicator': float(hnr_depression_score) if hnr > 0 else 0
            }
            
        except Exception as e:
            return {
                'depression_risk_score': 0,
                'voice_stability': 0,
                'energy_score': 0,
                'f0_depression_indicator': 0,
                'jitter_depression_indicator': 0,
                'shimmer_depression_indicator': 0,
                'hnr_depression_indicator': 0,
                'depression_error': str(e)
            }


def analyze_voice_advanced(audio_data: np.ndarray, sample_rate: int = 44100) -> Dict[str, Any]:
    """
    Convenience function for advanced voice analysis.
    
    Args:
        audio_data: Audio signal as numpy array
        sample_rate: Sample rate of the audio
        
    Returns:
        Dict containing comprehensive analysis results
    """
    analyzer = AdvancedAcousticAnalyzer()
    return analyzer.analyze_voice_comprehensive(audio_data, sample_rate)
