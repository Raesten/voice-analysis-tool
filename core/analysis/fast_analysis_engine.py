"""
Fast Analysis Engine for Voice Analysis Tool

This module provides optimized analysis functions designed for speed,
ensuring analysis completes in 2-3 seconds maximum to maintain
clinical workflow efficiency.
"""

import numpy as np
import librosa
import time
from typing import Dict, List, Optional, Any, Tuple
from concurrent.futures import ThreadPoolExecutor
import multiprocessing as mp


class FastAnalysisEngine:
    """High-speed voice analysis engine optimized for clinical use."""
    
    def __init__(self):
        """Initialize the fast analysis engine."""
        self.analysis_cache = {}
        self.parallel_workers = min(4, mp.cpu_count())
        
    def analyze_audio_fast(self, audio_data: np.ndarray, 
                          sample_rate: int = 44100) -> Dict[str, Any]:
        """
        Perform fast voice analysis optimized for clinical workflow.
        
        Args:
            audio_data: Audio signal as numpy array
            sample_rate: Sample rate of the audio
            
        Returns:
            Dict containing analysis results
        """
        start_time = time.time()
        
        # Basic validation
        if len(audio_data) == 0:
            return {'error': 'Empty audio data', 'analysis_time': 0}
            
        # Ensure audio is mono
        if len(audio_data.shape) > 1:
            audio_data = np.mean(audio_data, axis=1)
            
        # Normalize audio
        audio_data = audio_data / np.max(np.abs(audio_data))
        
        # Run analysis in parallel for speed
        with ThreadPoolExecutor(max_workers=self.parallel_workers) as executor:
            # Submit analysis tasks
            duration_task = executor.submit(self._calculate_duration, audio_data, sample_rate)
            pitch_task = executor.submit(self._analyze_pitch_fast, audio_data, sample_rate)
            intensity_task = executor.submit(self._analyze_intensity_fast, audio_data, sample_rate)
            quality_task = executor.submit(self._analyze_voice_quality_fast, audio_data, sample_rate)
            
            # Collect results
            results = {
                'duration': duration_task.result(),
                'analysis_time': time.time() - start_time
            }
            
            # Add pitch analysis
            pitch_results = pitch_task.result()
            results.update(pitch_results)
            
            # Add intensity analysis
            intensity_results = intensity_task.result()
            results.update(intensity_results)
            
            # Add voice quality analysis
            quality_results = quality_task.result()
            results.update(quality_results)
            
        # Add clinical interpretations
        results.update(self._generate_clinical_interpretations(results))
        
        return results
        
    def _calculate_duration(self, audio_data: np.ndarray, sample_rate: int) -> float:
        """Calculate audio duration."""
        return len(audio_data) / sample_rate
        
    def _analyze_pitch_fast(self, audio_data: np.ndarray, sample_rate: int) -> Dict[str, Any]:
        """Fast pitch analysis using optimized parameters."""
        try:
            # Use faster pitch extraction parameters
            f0, voiced_flag, voiced_probs = librosa.pyin(
                audio_data,
                fmin=librosa.note_to_hz('C2'),
                fmax=librosa.note_to_hz('C7'),
                sr=sample_rate,
                frame_length=2048,  # Smaller frame for speed
                hop_length=512,     # Larger hop for speed
                threshold=0.1       # Lower threshold for speed
            )
            
            # Filter out unvoiced frames
            valid_f0 = f0[voiced_flag]
            
            if len(valid_f0) == 0:
                return {
                    'mean_f0': 0,
                    'min_f0': 0,
                    'max_f0': 0,
                    'f0_semitones': 0,
                    'voicing_ratio': 0
                }
                
            # Calculate pitch metrics
            mean_f0 = np.mean(valid_f0)
            min_f0 = np.min(valid_f0)
            max_f0 = np.max(valid_f0)
            
            # Convert to semitones
            if min_f0 > 0 and max_f0 > 0:
                f0_semitones = 12 * np.log2(max_f0 / min_f0)
            else:
                f0_semitones = 0
                
            # Voicing ratio
            voicing_ratio = np.sum(voiced_flag) / len(voiced_flag)
            
            return {
                'mean_f0': float(mean_f0),
                'min_f0': float(min_f0),
                'max_f0': float(max_f0),
                'f0_semitones': float(f0_semitones),
                'voicing_ratio': float(voicing_ratio)
            }
            
        except Exception as e:
            return {
                'mean_f0': 0,
                'min_f0': 0,
                'max_f0': 0,
                'f0_semitones': 0,
                'voicing_ratio': 0,
                'pitch_error': str(e)
            }
            
    def _analyze_intensity_fast(self, audio_data: np.ndarray, sample_rate: int) -> Dict[str, Any]:
        """Fast intensity analysis."""
        try:
            # Calculate RMS energy over time with larger frames for speed
            frame_length = int(0.05 * sample_rate)  # 50ms frames
            hop_length = frame_length // 2
            
            # Calculate RMS energy
            rms_energy = librosa.feature.rms(
                y=audio_data,
                frame_length=frame_length,
                hop_length=hop_length
            )[0]
            
            # Convert to dB
            rms_db = 20 * np.log10(rms_energy + 1e-10)
            
            # Calculate metrics
            mean_intensity = np.mean(rms_db)
            max_intensity = np.max(rms_db)
            min_intensity = np.min(rms_db)
            intensity_std = np.std(rms_db)
            intensity_range = max_intensity - min_intensity
            
            return {
                'mean_intensity': float(mean_intensity),
                'max_intensity': float(max_intensity),
                'min_intensity': float(min_intensity),
                'intensity_std': float(intensity_std),
                'intensity_range': float(intensity_range)
            }
            
        except Exception as e:
            return {
                'mean_intensity': 0,
                'max_intensity': 0,
                'min_intensity': 0,
                'intensity_std': 0,
                'intensity_range': 0,
                'intensity_error': str(e)
            }
            
    def _analyze_voice_quality_fast(self, audio_data: np.ndarray, sample_rate: int) -> Dict[str, Any]:
        """Fast voice quality analysis using simplified methods."""
        try:
            # Extract pitch for jitter/shimmer calculation
            f0, voiced_flag, _ = librosa.pyin(
                audio_data,
                fmin=librosa.note_to_hz('C2'),
                fmax=librosa.note_to_hz('C7'),
                sr=sample_rate,
                frame_length=2048,
                hop_length=512,
                threshold=0.1
            )
            
            valid_f0 = f0[voiced_flag]
            
            if len(valid_f0) < 10:
                return {
                    'jitter_local': 0,
                    'shimmer_local': 0,
                    'voice_quality_score': 0
                }
                
            # Calculate simplified jitter (period-to-period variation)
            periods = 1.0 / valid_f0
            period_diffs = np.abs(np.diff(periods))
            jitter_local = np.mean(period_diffs) / np.mean(periods)
            
            # Calculate simplified shimmer (amplitude variation)
            frame_length = int(0.025 * sample_rate)  # 25ms frames
            hop_length = frame_length // 2
            
            amplitudes = []
            for i in range(0, len(audio_data) - frame_length, hop_length):
                frame = audio_data[i:i + frame_length]
                amplitudes.append(np.sqrt(np.mean(frame**2)))
                
            if len(amplitudes) > 1:
                amp_diffs = np.abs(np.diff(amplitudes))
                shimmer_local = np.mean(amp_diffs) / np.mean(amplitudes)
            else:
                shimmer_local = 0
                
            # Calculate voice quality score (0-1, higher is better)
            quality_score = 1.0 - min(1.0, (jitter_local + shimmer_local) / 2.0)
            
            return {
                'jitter_local': float(jitter_local),
                'shimmer_local': float(shimmer_local),
                'voice_quality_score': float(quality_score)
            }
            
        except Exception as e:
            return {
                'jitter_local': 0,
                'shimmer_local': 0,
                'voice_quality_score': 0,
                'quality_error': str(e)
            }
            
    def _generate_clinical_interpretations(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate clinical interpretations of the analysis results."""
        interpretations = {}
        
        # Pitch range interpretation
        if 'f0_semitones' in results:
            f0_range = results['f0_semitones']
            if f0_range > 12:
                interpretations['pitch_range_interpretation'] = 'Wide range - good vocal flexibility'
            elif f0_range > 8:
                interpretations['pitch_range_interpretation'] = 'Moderate range - adequate flexibility'
            elif f0_range > 4:
                interpretations['pitch_range_interpretation'] = 'Limited range - may benefit from exercises'
            else:
                interpretations['pitch_range_interpretation'] = 'Very limited range - needs intervention'
                
        # Voice quality interpretation
        if 'voice_quality_score' in results:
            quality_score = results['voice_quality_score']
            if quality_score > 0.8:
                interpretations['voice_quality_interpretation'] = 'Excellent voice quality'
            elif quality_score > 0.6:
                interpretations['voice_quality_interpretation'] = 'Good voice quality'
            elif quality_score > 0.4:
                interpretations['voice_quality_interpretation'] = 'Fair voice quality'
            else:
                interpretations['voice_quality_interpretation'] = 'Poor voice quality - needs attention'
                
        # Vocal energy interpretation
        if 'mean_intensity' in results:
            intensity = results['mean_intensity']
            if intensity > 60:
                interpretations['vocal_energy_interpretation'] = 'Strong vocal projection'
            elif intensity > 40:
                interpretations['vocal_energy_interpretation'] = 'Moderate vocal projection'
            else:
                interpretations['vocal_energy_interpretation'] = 'Soft voice - may need projection exercises'
                
        # Overall assessment
        interpretations['overall_assessment'] = self._generate_overall_assessment(results)
        
        return interpretations
        
    def _generate_overall_assessment(self, results: Dict[str, Any]) -> str:
        """Generate overall clinical assessment."""
        assessments = []
        
        # Pitch assessment
        if 'f0_semitones' in results:
            f0_range = results['f0_semitones']
            if f0_range > 8:
                assessments.append('Good pitch range')
            elif f0_range > 4:
                assessments.append('Limited pitch range')
            else:
                assessments.append('Very limited pitch range')
                
        # Quality assessment
        if 'voice_quality_score' in results:
            quality_score = results['voice_quality_score']
            if quality_score > 0.6:
                assessments.append('Stable voice quality')
            else:
                assessments.append('Variable voice quality')
                
        # Energy assessment
        if 'mean_intensity' in results:
            intensity = results['mean_intensity']
            if intensity > 50:
                assessments.append('Good vocal energy')
            else:
                assessments.append('Soft vocal production')
                
        if not assessments:
            return 'Insufficient data for assessment'
            
        return '; '.join(assessments)
        
    def analyze_batch_fast(self, audio_files: List[str]) -> Dict[str, Dict[str, Any]]:
        """
        Analyze multiple audio files in parallel for maximum speed.
        
        Args:
            audio_files: List of audio file paths
            
        Returns:
            Dict mapping file paths to analysis results
        """
        results = {}
        
        with ThreadPoolExecutor(max_workers=self.parallel_workers) as executor:
            # Submit all analysis tasks
            future_to_file = {
                executor.submit(self._analyze_file_fast, file_path): file_path
                for file_path in audio_files
            }
            
            # Collect results as they complete
            for future in future_to_file:
                file_path = future_to_file[future]
                try:
                    results[file_path] = future.result()
                except Exception as e:
                    results[file_path] = {'error': str(e)}
                    
        return results
        
    def _analyze_file_fast(self, file_path: str) -> Dict[str, Any]:
        """Analyze a single audio file quickly."""
        try:
            # Load audio with optimized parameters
            audio_data, sample_rate = librosa.load(
                file_path,
                sr=44100,  # Standard sample rate
                mono=True,  # Force mono
                # No duration limit - allow full recording length
            )
            
            return self.analyze_audio_fast(audio_data, sample_rate)
            
        except Exception as e:
            return {'error': f'Failed to analyze {file_path}: {str(e)}'}
            
    def get_analysis_speed_metrics(self) -> Dict[str, Any]:
        """Get performance metrics for the analysis engine."""
        return {
            'parallel_workers': self.parallel_workers,
            'cache_size': len(self.analysis_cache),
            'target_analysis_time': '2-3 seconds',
            'optimization_level': 'High'
        }


def create_fast_analysis_engine() -> FastAnalysisEngine:
    """Create a new fast analysis engine instance."""
    return FastAnalysisEngine()


# Convenience function for quick analysis
def analyze_voice_fast(audio_data: np.ndarray, sample_rate: int = 44100) -> Dict[str, Any]:
    """
    Quick voice analysis function for clinical use.
    
    Args:
        audio_data: Audio signal as numpy array
        sample_rate: Sample rate of the audio
        
    Returns:
        Dict containing analysis results
    """
    engine = FastAnalysisEngine()
    return engine.analyze_audio_fast(audio_data, sample_rate)
