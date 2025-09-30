"""
Chart plotting utilities for voice analysis visualization.

Provides functions for creating waveform and pitch contour plots
that work both onscreen and offscreen, with support for dark mode.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from typing import Optional, Tuple, Union
import matplotlib
matplotlib.use('Qt5Agg')  # Force Qt5 backend


def plot_waveform_pitch(canvas: FigureCanvas, 
                       y: np.ndarray, 
                       sr: int, 
                       times: Optional[np.ndarray] = None, 
                       f0: Optional[np.ndarray] = None) -> None:
    """
    Plot waveform and pitch contour on a matplotlib canvas.
    
    Args:
        canvas (FigureCanvas): Matplotlib canvas to plot on
        y (np.ndarray): Audio waveform data
        sr (int): Sample rate
        times (np.ndarray, optional): Time axis for pitch data. If None, generated from y.
        f0 (np.ndarray, optional): Pitch contour data. If None, only waveform is plotted.
    
    Returns:
        None: Modifies the canvas in place
    """
    # Get the figure from canvas
    fig = canvas.figure
    fig.clear()
    
    # Generate time axis for waveform if not provided
    if times is None:
        times = np.linspace(0, len(y) / sr, len(y))
    
    # Create subplots
    ax1 = fig.add_subplot(211)  # Waveform
    ax2 = fig.add_subplot(212)  # Pitch contour
    
    # Plot waveform
    ax1.plot(times, y, 'b-', linewidth=0.5, alpha=0.7, label='Waveform')
    ax1.set_title('Waveform', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Amplitude')
    ax1.grid(True, alpha=0.3)
    ax1.set_ylim(-1, 1)
    
    # Add zero line
    ax1.axhline(y=0, color='k', linestyle='-', alpha=0.3, linewidth=0.5)
    
    # Plot pitch contour if provided
    if f0 is not None and len(f0) > 0:
        # Filter out invalid pitch values (typically 0 or NaN)
        valid_mask = (f0 > 0) & ~np.isnan(f0)
        if np.any(valid_mask):
            valid_times = times[valid_mask]
            valid_f0 = f0[valid_mask]
            
            # Plot pitch as line and points
            ax2.plot(valid_times, valid_f0, 'r-', linewidth=2, alpha=0.8, label='Pitch Contour')
            ax2.plot(valid_times, valid_f0, 'ro', markersize=3, alpha=0.6)
            
            # Set y-axis limits based on data
            f0_min = np.min(valid_f0)
            f0_max = np.max(valid_f0)
            f0_range = f0_max - f0_min
            margin = f0_range * 0.1 if f0_range > 0 else 50
            ax2.set_ylim(max(0, f0_min - margin), f0_max + margin)
        else:
            # No valid pitch data
            ax2.text(0.5, 0.5, 'No pitch data available', 
                    ha='center', va='center', transform=ax2.transAxes,
                    fontsize=10, color='gray', alpha=0.7)
            ax2.set_ylim(0, 500)
    else:
        # No pitch data provided
        ax2.text(0.5, 0.5, 'Pitch contour will appear here\nafter analysis', 
                ha='center', va='center', transform=ax2.transAxes,
                fontsize=10, color='gray', alpha=0.7)
        ax2.set_ylim(0, 500)
    
    # Configure pitch subplot
    ax2.set_title('Pitch Contour', fontsize=12, fontweight='bold')
    ax2.set_xlabel('Time (s)')
    ax2.set_ylabel('Frequency (Hz)')
    ax2.grid(True, alpha=0.3)
    
    # Add legends
    ax1.legend(loc='upper right', fontsize=8)
    if f0 is not None and len(f0) > 0 and np.any((f0 > 0) & ~np.isnan(f0)):
        ax2.legend(loc='upper right', fontsize=8)
    
    # Apply tight layout
    fig.tight_layout()
    
    # Refresh the canvas
    canvas.draw()


def create_analysis_figure(width: int = 8, height: int = 6, dpi: int = 100) -> Tuple[Figure, FigureCanvas]:
    """
    Create a new figure and canvas for analysis plots.
    
    Args:
        width (int): Figure width in inches
        height (int): Figure height in inches
        dpi (int): Dots per inch
    
    Returns:
        Tuple[Figure, FigureCanvas]: Figure and canvas objects
    """
    fig = Figure(figsize=(width, height), dpi=dpi)
    canvas = FigureCanvas(fig)
    return fig, canvas


def plot_spectrogram(canvas: FigureCanvas, 
                    y: np.ndarray, 
                    sr: int, 
                    hop_length: int = 512,
                    n_fft: int = 2048) -> None:
    """
    Plot spectrogram on a matplotlib canvas.
    
    Args:
        canvas (FigureCanvas): Matplotlib canvas to plot on
        y (np.ndarray): Audio waveform data
        sr (int): Sample rate
        hop_length (int): Hop length for STFT
        n_fft (int): FFT window size
    
    Returns:
        None: Modifies the canvas in place
    """
    try:
        import librosa
        from librosa import display
        
        # Get the figure from canvas
        fig = canvas.figure
        fig.clear()
        
        # Compute spectrogram
        D = librosa.amplitude_to_db(np.abs(librosa.stft(y, hop_length=hop_length, n_fft=n_fft)), ref=np.max)
        
        # Plot spectrogram
        ax = fig.add_subplot(111)
        img = display.specshow(D, y_axis='hz', x_axis='time', sr=sr, 
                              hop_length=hop_length, ax=ax, cmap='viridis')
        
        ax.set_title('Spectrogram', fontsize=12, fontweight='bold')
        ax.set_ylabel('Frequency (Hz)')
        ax.set_xlabel('Time (s)')
        
        # Add colorbar
        fig.colorbar(img, ax=ax, format='%+2.0f dB')
        
        # Apply tight layout
        fig.tight_layout()
        
        # Refresh the canvas
        canvas.draw()
        
    except ImportError:
        # Fallback if librosa not available
        fig = canvas.figure
        fig.clear()
        ax = fig.add_subplot(111)
        ax.text(0.5, 0.5, 'Spectrogram requires librosa\n(not installed)', 
                ha='center', va='center', transform=ax.transAxes,
                fontsize=12, color='gray')
        ax.set_title('Spectrogram', fontsize=12, fontweight='bold')
        fig.tight_layout()
        canvas.draw()


def plot_analysis_summary(canvas: FigureCanvas, 
                         analysis_data: dict) -> None:
    """
    Plot analysis summary with key metrics.
    
    Args:
        canvas (FigureCanvas): Matplotlib canvas to plot on
        analysis_data (dict): Analysis results dictionary
    
    Returns:
        None: Modifies the canvas in place
    """
    fig = canvas.figure
    fig.clear()
    
    # Extract key metrics
    metrics = {
        'Duration': analysis_data.get('duration', 0),
        'Mean F0': analysis_data.get('mean_f0', 0),
        'Pitch Range': analysis_data.get('pitch_range', 0),
        'Max F0': analysis_data.get('max_f0', 0),
        'Spectral Centroid': analysis_data.get('spectral_centroid', 0),
        'Voice Quality': analysis_data.get('classification', {}).get('quality', 'Unknown')
    }
    
    # Create bar plot
    ax = fig.add_subplot(111)
    
    # Filter out zero values for better visualization
    filtered_metrics = {k: v for k, v in metrics.items() if v != 0 and v != 'Unknown'}
    
    if filtered_metrics:
        names = list(filtered_metrics.keys())
        values = list(filtered_metrics.values())
        
        # Normalize values for display (except duration)
        normalized_values = []
        for name, value in zip(names, values):
            if name == 'Duration':
                normalized_values.append(value)
            elif name in ['Mean F0', 'Max F0', 'Spectral Centroid']:
                normalized_values.append(value / 1000)  # Convert to kHz
            else:
                normalized_values.append(value)
        
        bars = ax.bar(range(len(names)), normalized_values, alpha=0.7)
        
        # Color bars differently
        colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c']
        for bar, color in zip(bars, colors[:len(bars)]):
            bar.set_color(color)
        
        ax.set_xticks(range(len(names)))
        ax.set_xticklabels(names, rotation=45, ha='right')
        ax.set_ylabel('Value')
        ax.set_title('Analysis Summary', fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # Add value labels on bars
        for i, (bar, value) in enumerate(zip(bars, values)):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                   f'{value:.2f}', ha='center', va='bottom', fontsize=8)
    else:
        ax.text(0.5, 0.5, 'No analysis data available', 
                ha='center', va='center', transform=ax.transAxes,
                fontsize=12, color='gray')
        ax.set_title('Analysis Summary', fontsize=12, fontweight='bold')
    
    fig.tight_layout()
    canvas.draw()


def apply_dark_theme(fig: Figure) -> None:
    """
    Apply dark theme to a matplotlib figure.
    
    Args:
        fig (Figure): Matplotlib figure to apply theme to
    """
    # Set dark background
    fig.patch.set_facecolor('#2b2b2b')
    
    # Apply to all axes
    for ax in fig.get_axes():
        ax.set_facecolor('#2b2b2b')
        ax.tick_params(colors='white')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')
        
        # Update grid color
        ax.grid(True, alpha=0.3, color='white')
        
        # Update spine colors
        for spine in ax.spines.values():
            spine.set_color('white')


def create_offline_plot(y: np.ndarray, 
                       sr: int, 
                       times: Optional[np.ndarray] = None, 
                       f0: Optional[np.ndarray] = None,
                       output_path: str = 'analysis_plot.png',
                       dark_mode: bool = False) -> None:
    """
    Create an offline plot and save to file.
    
    Args:
        y (np.ndarray): Audio waveform data
        sr (int): Sample rate
        times (np.ndarray, optional): Time axis for pitch data
        f0 (np.ndarray, optional): Pitch contour data
        output_path (str): Path to save the plot
        dark_mode (bool): Whether to use dark theme
    """
    # Create figure and canvas
    fig, canvas = create_analysis_figure()
    
    # Apply dark theme if requested
    if dark_mode:
        apply_dark_theme(fig)
    
    # Plot the data
    plot_waveform_pitch(canvas, y, sr, times, f0)
    
    # Save to file
    fig.savefig(output_path, dpi=150, bbox_inches='tight', 
                facecolor=fig.get_facecolor(), edgecolor='none')
    
    print(f"Plot saved to: {output_path}")


# Example usage
if __name__ == "__main__":
    # Create sample data
    sr = 44100
    duration = 2.0
    t = np.linspace(0, duration, int(sr * duration))
    
    # Generate glissando
    f0_start = 100
    f0_end = 400
    f0 = f0_start + (f0_end - f0_start) * t / duration
    y = 0.3 * np.sin(2 * np.pi * f0 * t)
    
    # Add some noise
    y += 0.05 * np.random.randn(len(y))
    
    # Create offline plot
    create_offline_plot(y, sr, t, f0, 'sample_glissando.png')
    
    print("Sample plot created: sample_glissando.png")
