"""
Clinical Visualization Module

This module provides enhanced visualizations optimized for clinical settings,
focusing on clarity, interpretability, and interdisciplinary communication.
Based on research showing that visualizing voice data makes effects comprehensible
to non-specialists.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox
from PyQt5.QtCore import Qt
import librosa
from typing import Dict, List, Optional, Tuple, Any
import os


class ClinicalVisualizationWidget(QWidget):
    """Widget for clinical-focused voice visualizations."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.audio_data = None
        self.sample_rate = 44100
        
    def init_ui(self):
        """Initialize the UI."""
        layout = QVBoxLayout(self)
        
        # Visualization type selector
        controls_layout = QHBoxLayout()
        controls_layout.addWidget(QLabel("Visualization Type:"))
        
        self.viz_type_combo = QComboBox()
        self.viz_type_combo.addItems([
            "Clinical Overview",
            "Pitch Stability Analysis", 
            "Vocal Energy Profile",
            "Formant Analysis",
            "Progress Comparison"
        ])
        self.viz_type_combo.currentTextChanged.connect(self.update_visualization)
        controls_layout.addWidget(self.viz_type_combo)
        controls_layout.addStretch()
        
        layout.addLayout(controls_layout)
        
        # Create matplotlib figure
        self.figure = Figure(figsize=(12, 8), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)
        
        # Initial empty plot
        self.show_welcome_message()
        
    def update_audio_data(self, audio_data: np.ndarray, sample_rate: int = 44100):
        """Update the audio data for visualization."""
        self.audio_data = audio_data
        self.sample_rate = sample_rate
        self.update_visualization()
        
    def update_visualization(self):
        """Update the visualization based on current selection."""
        viz_type = self.viz_type_combo.currentText()
        
        if self.audio_data is None:
            self.show_welcome_message()
            return
            
        # Clear previous plots
        self.figure.clear()
        
        if viz_type == "Clinical Overview":
            self.create_clinical_overview()
        elif viz_type == "Pitch Stability Analysis":
            self.create_pitch_stability_analysis()
        elif viz_type == "Vocal Energy Profile":
            self.create_vocal_energy_profile()
        elif viz_type == "Formant Analysis":
            self.create_formant_analysis()
        elif viz_type == "Progress Comparison":
            self.create_progress_comparison()
            
        self.canvas.draw()
        
    def show_welcome_message(self):
        """Show welcome message when no data is available."""
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.text(0.5, 0.5, "Clinical Voice Analysis Visualization\n\nSelect an exercise and record audio to begin analysis", 
                ha='center', va='center', fontsize=16, 
                bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.7))
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
    def create_clinical_overview(self):
        """Create a comprehensive clinical overview visualization."""
        # Create 2x2 subplot layout
        gs = self.figure.add_gridspec(2, 2, hspace=0.3, wspace=0.3)
        
        # 1. Waveform with pitch overlay
        ax1 = self.figure.add_subplot(gs[0, 0])
        self._plot_waveform_with_pitch(ax1)
        
        # 2. Spectrogram
        ax2 = self.figure.add_subplot(gs[0, 1])
        self._plot_clinical_spectrogram(ax2)
        
        # 3. Pitch stability metrics
        ax3 = self.figure.add_subplot(gs[1, 0])
        self._plot_pitch_stability_metrics(ax3)
        
        # 4. Clinical summary
        ax4 = self.figure.add_subplot(gs[1, 1])
        self._plot_clinical_summary(ax4)
        
    def create_pitch_stability_analysis(self):
        """Create detailed pitch stability analysis."""
        # Create 2x1 subplot layout
        gs = self.figure.add_gridspec(2, 1, hspace=0.3)
        
        # 1. Pitch contour with stability indicators
        ax1 = self.figure.add_subplot(gs[0])
        self._plot_pitch_contour_with_stability(ax1)
        
        # 2. Jitter and shimmer analysis
        ax2 = self.figure.add_subplot(gs[1])
        self._plot_jitter_shimmer_analysis(ax2)
        
    def create_vocal_energy_profile(self):
        """Create vocal energy profile visualization."""
        # Create 2x1 subplot layout
        gs = self.figure.add_gridspec(2, 1, hspace=0.3)
        
        # 1. Intensity contour
        ax1 = self.figure.add_subplot(gs[0])
        self._plot_intensity_contour(ax1)
        
        # 2. Energy distribution
        ax2 = self.figure.add_subplot(gs[1])
        self._plot_energy_distribution(ax2)
        
    def create_formant_analysis(self):
        """Create formant analysis visualization."""
        # Create 2x1 subplot layout
        gs = self.figure.add_gridspec(2, 1, hspace=0.3)
        
        # 1. Formant tracks
        ax1 = self.figure.add_subplot(gs[0])
        self._plot_formant_tracks(ax1)
        
        # 2. Formant space
        ax2 = self.figure.add_subplot(gs[1])
        self._plot_formant_space(ax2)
        
    def create_progress_comparison(self):
        """Create progress comparison visualization."""
        # This would typically compare multiple sessions
        # For now, show a placeholder
        ax = self.figure.add_subplot(111)
        ax.text(0.5, 0.5, "Progress Comparison\n\nMultiple session data required\nfor comparison visualization", 
                ha='center', va='center', fontsize=14,
                bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgreen", alpha=0.7))
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
    def _plot_waveform_with_pitch(self, ax):
        """Plot waveform with pitch contour overlay."""
        if self.audio_data is None:
            return
            
        # Create time axis
        duration = len(self.audio_data) / self.sample_rate
        time_axis = np.linspace(0, duration, len(self.audio_data))
        
        # Plot waveform
        ax.plot(time_axis, self.audio_data, 'b-', alpha=0.7, linewidth=0.5, label='Waveform')
        
        # Extract and plot pitch
        try:
            f0, voiced_flag, voiced_probs = librosa.pyin(self.audio_data, 
                                                       fmin=librosa.note_to_hz('C2'), 
                                                       fmax=librosa.note_to_hz('C7'))
            
            # Create time axis for pitch
            pitch_times = librosa.frames_to_time(np.arange(len(f0)), sr=self.sample_rate)
            
            # Plot pitch contour
            valid_pitch = f0[voiced_flag]
            valid_times = pitch_times[voiced_flag]
            
            if len(valid_pitch) > 0:
                ax2 = ax.twinx()
                ax2.plot(valid_times, valid_pitch, 'r-', linewidth=2, label='Pitch (Hz)')
                ax2.set_ylabel('Pitch (Hz)', color='r')
                ax2.tick_params(axis='y', labelcolor='r')
                
        except Exception as e:
            print(f"Error extracting pitch: {e}")
        
        ax.set_xlabel('Time (s)')
        ax.set_ylabel('Amplitude')
        ax.set_title('Waveform with Pitch Contour')
        ax.grid(True, alpha=0.3)
        ax.legend(loc='upper right')
        
    def _plot_clinical_spectrogram(self, ax):
        """Plot spectrogram optimized for clinical interpretation."""
        if self.audio_data is None:
            return
            
        try:
            # Compute spectrogram
            stft = librosa.stft(self.audio_data)
            magnitude = np.abs(stft)
            log_magnitude = librosa.amplitude_to_db(magnitude)
            
            # Create time and frequency axes
            times = librosa.frames_to_time(np.arange(log_magnitude.shape[1]), sr=self.sample_rate)
            freqs = librosa.fft_frequencies(sr=self.sample_rate)
            
            # Plot spectrogram with clinical color scheme
            im = ax.pcolormesh(times, freqs, log_magnitude, shading='gouraud', cmap='viridis')
            
            # Add formant lines
            self._add_formant_lines(ax, times, freqs)
            
            ax.set_xlabel('Time (s)')
            ax.set_ylabel('Frequency (Hz)')
            ax.set_title('Clinical Spectrogram')
            ax.set_ylim(0, 4000)  # Focus on speech range
            
            # Add colorbar
            self.figure.colorbar(im, ax=ax, label='dB')
            
        except Exception as e:
            print(f"Error creating spectrogram: {e}")
            
    def _add_formant_lines(self, ax, times, freqs):
        """Add formant reference lines to spectrogram."""
        # Typical formant ranges for vowels
        formant_ranges = {
            'F1': (200, 1000),
            'F2': (800, 3000),
            'F3': (2000, 4000)
        }
        
        for formant, (f_min, f_max) in formant_ranges.items():
            ax.axhspan(f_min, f_max, alpha=0.1, color='red', label=f'{formant} Range')
            
    def _plot_pitch_stability_metrics(self, ax):
        """Plot pitch stability metrics in a clinical format."""
        if self.audio_data is None:
            return
            
        try:
            # Extract pitch
            f0, voiced_flag, voiced_probs = librosa.pyin(self.audio_data, 
                                                       fmin=librosa.note_to_hz('C2'), 
                                                       fmax=librosa.note_to_hz('C7'))
            
            valid_pitch = f0[voiced_flag]
            
            if len(valid_pitch) < 10:
                ax.text(0.5, 0.5, 'Insufficient pitch data\nfor stability analysis', 
                       ha='center', va='center', transform=ax.transAxes)
                return
                
            # Calculate stability metrics
            pitch_std = np.std(valid_pitch)
            pitch_cv = pitch_std / np.mean(valid_pitch)  # Coefficient of variation
            
            # Create stability visualization
            metrics = ['Pitch Stability', 'Variation Level', 'Consistency']
            values = [1.0 - min(1.0, pitch_cv), pitch_cv, 1.0 - min(1.0, pitch_std/50)]
            
            bars = ax.bar(metrics, values, color=['green', 'orange', 'blue'])
            
            # Add value labels
            for bar, value in zip(bars, values):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.02,
                       f'{value:.2f}', ha='center', va='bottom')
            
            ax.set_ylabel('Score (0-1)')
            ax.set_title('Pitch Stability Metrics')
            ax.set_ylim(0, 1.1)
            ax.grid(True, alpha=0.3)
            
        except Exception as e:
            print(f"Error calculating pitch stability: {e}")
            
    def _plot_clinical_summary(self, ax):
        """Plot clinical summary with key metrics."""
        if self.audio_data is None:
            return
            
        # Calculate key clinical metrics
        metrics = self._calculate_clinical_metrics()
        
        # Create summary text
        summary_text = f"""
        <b>Clinical Summary</b><br/><br/>
        <b>Voice Quality:</b> {metrics.get('quality', 'N/A')}<br/>
        <b>Pitch Range:</b> {metrics.get('pitch_range', 'N/A')}<br/>
        <b>Vocal Energy:</b> {metrics.get('energy', 'N/A')}<br/>
        <b>Stability:</b> {metrics.get('stability', 'N/A')}<br/><br/>
        <b>Recommendations:</b><br/>
        {metrics.get('recommendations', 'Continue current therapy')}
        """
        
        ax.text(0.05, 0.95, summary_text, transform=ax.transAxes, 
               fontsize=10, verticalalignment='top',
               bbox=dict(boxstyle="round,pad=0.5", facecolor="lightblue", alpha=0.8))
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
    def _calculate_clinical_metrics(self) -> Dict[str, str]:
        """Calculate clinical metrics for summary."""
        metrics = {}
        
        try:
            # Extract basic audio features
            f0, voiced_flag, voiced_probs = librosa.pyin(self.audio_data, 
                                                       fmin=librosa.note_to_hz('C2'), 
                                                       fmax=librosa.note_to_hz('C7'))
            
            valid_pitch = f0[voiced_flag]
            
            if len(valid_pitch) > 0:
                # Pitch range
                pitch_range = np.max(valid_pitch) - np.min(valid_pitch)
                if pitch_range > 200:
                    metrics['pitch_range'] = 'Good range'
                elif pitch_range > 100:
                    metrics['pitch_range'] = 'Moderate range'
                else:
                    metrics['pitch_range'] = 'Limited range'
                
                # Stability
                pitch_cv = np.std(valid_pitch) / np.mean(valid_pitch)
                if pitch_cv < 0.1:
                    metrics['stability'] = 'Very stable'
                elif pitch_cv < 0.2:
                    metrics['stability'] = 'Stable'
                else:
                    metrics['stability'] = 'Variable'
            
            # Vocal energy
            rms_energy = np.sqrt(np.mean(self.audio_data**2))
            if rms_energy > 0.1:
                metrics['energy'] = 'Strong'
            elif rms_energy > 0.05:
                metrics['energy'] = 'Moderate'
            else:
                metrics['energy'] = 'Soft'
            
            # Overall quality
            if len(valid_pitch) > 0 and pitch_cv < 0.15 and rms_energy > 0.05:
                metrics['quality'] = 'Good'
            elif len(valid_pitch) > 0 and pitch_cv < 0.25:
                metrics['quality'] = 'Fair'
            else:
                metrics['quality'] = 'Needs improvement'
                
            # Recommendations
            recommendations = []
            if metrics.get('pitch_range') == 'Limited range':
                recommendations.append('Pitch range exercises')
            if metrics.get('stability') == 'Variable':
                recommendations.append('Pitch stability training')
            if metrics.get('energy') == 'Soft':
                recommendations.append('Vocal projection exercises')
                
            metrics['recommendations'] = '<br/>'.join(recommendations) if recommendations else 'Continue current therapy'
            
        except Exception as e:
            print(f"Error calculating clinical metrics: {e}")
            metrics = {
                'quality': 'Unable to assess',
                'pitch_range': 'Unable to assess',
                'energy': 'Unable to assess',
                'stability': 'Unable to assess',
                'recommendations': 'Technical analysis required'
            }
            
        return metrics
        
    def _plot_pitch_contour_with_stability(self, ax):
        """Plot pitch contour with stability indicators."""
        if self.audio_data is None:
            return
            
        try:
            # Extract pitch
            f0, voiced_flag, voiced_probs = librosa.pyin(self.audio_data, 
                                                       fmin=librosa.note_to_hz('C2'), 
                                                       fmax=librosa.note_to_hz('C7'))
            
            pitch_times = librosa.frames_to_time(np.arange(len(f0)), sr=self.sample_rate)
            valid_pitch = f0[voiced_flag]
            valid_times = pitch_times[voiced_flag]
            
            if len(valid_pitch) < 10:
                ax.text(0.5, 0.5, 'Insufficient pitch data', 
                       ha='center', va='center', transform=ax.transAxes)
                return
                
            # Plot pitch contour
            ax.plot(valid_times, valid_pitch, 'b-', linewidth=2, label='Pitch Contour')
            
            # Add stability bands
            mean_pitch = np.mean(valid_pitch)
            std_pitch = np.std(valid_pitch)
            
            ax.axhspan(mean_pitch - std_pitch, mean_pitch + std_pitch, 
                      alpha=0.2, color='green', label='Stable Range')
            ax.axhline(mean_pitch, color='red', linestyle='--', alpha=0.7, label='Mean Pitch')
            
            ax.set_xlabel('Time (s)')
            ax.set_ylabel('Pitch (Hz)')
            ax.set_title('Pitch Stability Analysis')
            ax.grid(True, alpha=0.3)
            ax.legend()
            
        except Exception as e:
            print(f"Error plotting pitch contour: {e}")
            
    def _plot_jitter_shimmer_analysis(self, ax):
        """Plot jitter and shimmer analysis."""
        if self.audio_data is None:
            return
            
        # This is a simplified version - in practice, you'd use more sophisticated algorithms
        try:
            # Calculate basic jitter and shimmer
            f0, voiced_flag, voiced_probs = librosa.pyin(self.audio_data, 
                                                       fmin=librosa.note_to_hz('C2'), 
                                                       fmax=librosa.note_to_hz('C7'))
            
            valid_pitch = f0[voiced_flag]
            
            if len(valid_pitch) < 10:
                ax.text(0.5, 0.5, 'Insufficient data for jitter/shimmer analysis', 
                       ha='center', va='center', transform=ax.transAxes)
                return
                
            # Calculate period-to-period variations (simplified)
            periods = 1.0 / valid_pitch
            period_diffs = np.abs(np.diff(periods))
            jitter = np.mean(period_diffs) / np.mean(periods)
            
            # Calculate amplitude variations (simplified)
            frame_length = int(0.025 * self.sample_rate)  # 25ms frames
            amplitudes = []
            for i in range(0, len(self.audio_data) - frame_length, frame_length):
                frame = self.audio_data[i:i + frame_length]
                amplitudes.append(np.sqrt(np.mean(frame**2)))
            
            if len(amplitudes) > 1:
                amp_diffs = np.abs(np.diff(amplitudes))
                shimmer = np.mean(amp_diffs) / np.mean(amplitudes)
            else:
                shimmer = 0
                
            # Create visualization
            metrics = ['Jitter', 'Shimmer']
            values = [jitter, shimmer]
            colors = ['red' if v > 0.05 else 'green' for v in values]
            
            bars = ax.bar(metrics, values, color=colors, alpha=0.7)
            
            # Add threshold lines
            ax.axhline(0.05, color='red', linestyle='--', alpha=0.5, label='Clinical Threshold')
            
            # Add value labels
            for bar, value in zip(bars, values):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.001,
                       f'{value:.3f}', ha='center', va='bottom')
            
            ax.set_ylabel('Value')
            ax.set_title('Voice Quality Metrics (Jitter & Shimmer)')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
        except Exception as e:
            print(f"Error calculating jitter/shimmer: {e}")
            
    def _plot_intensity_contour(self, ax):
        """Plot intensity contour over time."""
        if self.audio_data is None:
            return
            
        try:
            # Calculate RMS energy over time
            frame_length = int(0.025 * self.sample_rate)  # 25ms frames
            hop_length = frame_length // 2
            
            times = []
            intensities = []
            
            for i in range(0, len(self.audio_data) - frame_length, hop_length):
                frame = self.audio_data[i:i + frame_length]
                rms = np.sqrt(np.mean(frame**2))
                times.append(i / self.sample_rate)
                intensities.append(20 * np.log10(rms + 1e-10))  # Convert to dB
                
            ax.plot(times, intensities, 'b-', linewidth=2, label='Intensity')
            
            # Add mean intensity line
            mean_intensity = np.mean(intensities)
            ax.axhline(mean_intensity, color='red', linestyle='--', alpha=0.7, label='Mean Intensity')
            
            ax.set_xlabel('Time (s)')
            ax.set_ylabel('Intensity (dB)')
            ax.set_title('Vocal Energy Profile')
            ax.grid(True, alpha=0.3)
            ax.legend()
            
        except Exception as e:
            print(f"Error plotting intensity contour: {e}")
            
    def _plot_energy_distribution(self, ax):
        """Plot energy distribution histogram."""
        if self.audio_data is None:
            return
            
        try:
            # Calculate RMS energy over time
            frame_length = int(0.025 * self.sample_rate)  # 25ms frames
            hop_length = frame_length // 2
            
            intensities = []
            for i in range(0, len(self.audio_data) - frame_length, hop_length):
                frame = self.audio_data[i:i + frame_length]
                rms = np.sqrt(np.mean(frame**2))
                intensities.append(20 * np.log10(rms + 1e-10))  # Convert to dB
                
            # Create histogram
            ax.hist(intensities, bins=30, alpha=0.7, color='blue', edgecolor='black')
            
            # Add statistics
            mean_intensity = np.mean(intensities)
            std_intensity = np.std(intensities)
            
            ax.axvline(mean_intensity, color='red', linestyle='--', linewidth=2, label=f'Mean: {mean_intensity:.1f} dB')
            ax.axvline(mean_intensity + std_intensity, color='orange', linestyle=':', alpha=0.7, label=f'+1σ: {mean_intensity + std_intensity:.1f} dB')
            ax.axvline(mean_intensity - std_intensity, color='orange', linestyle=':', alpha=0.7, label=f'-1σ: {mean_intensity - std_intensity:.1f} dB')
            
            ax.set_xlabel('Intensity (dB)')
            ax.set_ylabel('Frequency')
            ax.set_title('Energy Distribution')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
        except Exception as e:
            print(f"Error plotting energy distribution: {e}")
            
    def _plot_formant_tracks(self, ax):
        """Plot formant tracks over time."""
        if self.audio_data is None:
            return
            
        try:
            # This is a simplified formant tracking - in practice, you'd use more sophisticated methods
            # For now, we'll create a placeholder visualization
            
            ax.text(0.5, 0.5, 'Formant Tracking\n\nAdvanced formant analysis\nrequires specialized algorithms', 
                   ha='center', va='center', transform=ax.transAxes,
                   bbox=dict(boxstyle="round,pad=0.3", facecolor="lightyellow", alpha=0.8))
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            ax.axis('off')
            
        except Exception as e:
            print(f"Error plotting formant tracks: {e}")
            
    def _plot_formant_space(self, ax):
        """Plot formant space visualization."""
        if self.audio_data is None:
            return
            
        try:
            # This is a simplified formant space - in practice, you'd extract actual formants
            # For now, we'll create a placeholder visualization
            
            ax.text(0.5, 0.5, 'Formant Space\n\nF1 vs F2 plot\nwould show vowel space', 
                   ha='center', va='center', transform=ax.transAxes,
                   bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgreen", alpha=0.8))
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            ax.axis('off')
            
        except Exception as e:
            print(f"Error plotting formant space: {e}")
