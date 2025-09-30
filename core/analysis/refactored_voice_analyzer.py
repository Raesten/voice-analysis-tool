"""
Refactored Voice Analyzer

This module provides a refactored version of the voice analyzer that uses
the new modular, configuration-driven approach for better maintainability.
"""

import numpy as np
import parselmouth
from typing import Dict, Any, Optional, List
import time
import os

from .modular_analyzer import ModularAnalyzer, MemoryOptimizedAnalyzer
from .metrics_config import AnalysisMetricsConfig, get_default_config
from .memory_manager import MemoryManager, get_global_memory_manager


class RefactoredVoiceAnalyzer:
    """
    Refactored voice analyzer using modular, configuration-driven approach.
    
    This analyzer replaces the monolithic analyze_audio functions with a
    flexible, testable, and maintainable system.
    """
    
    def __init__(self, sample_rate: int = 44100, 
                 use_memory_optimization: bool = True,
                 config_file: Optional[str] = None):
        """
        Initialize the refactored voice analyzer.
        
        Args:
            sample_rate: Default sample rate for audio processing
            use_memory_optimization: Whether to use memory-optimized analyzer
            config_file: Optional path to metrics configuration file
        """
        self.sample_rate = sample_rate
        
        # Load configuration
        if config_file and os.path.exists(config_file):
            self.config = AnalysisMetricsConfig(config_file)
        else:
            self.config = get_default_config()
        
        # Create appropriate analyzer
        if use_memory_optimization:
            self.analyzer = MemoryOptimizedAnalyzer(self.config, sample_rate)
        else:
            self.analyzer = ModularAnalyzer(self.config, sample_rate)
        
        # Initialize memory manager
        self.memory_manager = get_global_memory_manager()
        
        # Performance tracking
        self.analysis_count = 0
        self.total_analysis_time = 0.0
    
    def analyze_audio(self, audio_data: np.ndarray, 
                     sample_rate: Optional[int] = None,
                     file_path: Optional[str] = None,
                     enabled_metrics: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Perform comprehensive voice analysis.
        
        Args:
            audio_data: Audio data as numpy array
            sample_rate: Sample rate of the audio
            file_path: Optional file path for logging and caching
            enabled_metrics: Optional list of specific metrics to compute
            
        Returns:
            Dictionary containing analysis results
        """
        start_time = time.time()
        
        # Use custom metrics if specified
        if enabled_metrics is not None:
            analyzer = self.analyzer.create_custom_config(enabled_metrics)
        else:
            analyzer = self.analyzer
        
        # Perform analysis
        results = analyzer.analyze_audio(audio_data, sample_rate, file_path)
        
        # Track performance
        analysis_time = time.time() - start_time
        self.analysis_count += 1
        self.total_analysis_time += analysis_time
        
        # Add metadata
        results['analyzer_version'] = 'refactored_modular'
        results['analysis_count'] = self.analysis_count
        results['average_analysis_time'] = self.total_analysis_time / self.analysis_count
        
        # Log memory usage
        self.memory_manager.log_memory_usage(f"analysis_{self.analysis_count}")
        
        return results
    
    def analyze_audio_file(self, file_path: str, 
                          enabled_metrics: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Analyze audio from file.
        
        Args:
            file_path: Path to audio file
            enabled_metrics: Optional list of specific metrics to compute
            
        Returns:
            Dictionary containing analysis results
        """
        try:
            import librosa
            audio_data, sample_rate = librosa.load(file_path, sr=None)
            return self.analyze_audio(audio_data, sample_rate, file_path, enabled_metrics)
        except Exception as e:
            return {'error': f'Failed to load audio file: {e}', 'file_path': file_path}
    
    def get_available_metrics(self, category: Optional[str] = None) -> List[str]:
        """Get list of available metrics, optionally filtered by category."""
        return self.analyzer.get_enabled_metrics(category)
    
    def enable_metric(self, metric_name: str):
        """Enable a specific metric."""
        self.analyzer.enable_metric(metric_name)
    
    def disable_metric(self, metric_name: str):
        """Disable a specific metric."""
        self.analyzer.disable_metric(metric_name)
    
    def create_analysis_preset(self, name: str, metrics: List[str]) -> Dict[str, Any]:
        """
        Create a named analysis preset.
        
        Args:
            name: Name for the preset
            metrics: List of metrics to include in the preset
            
        Returns:
            Preset configuration dictionary
        """
        preset = {
            'name': name,
            'metrics': metrics,
            'created_at': time.time(),
            'description': f"Custom analysis preset with {len(metrics)} metrics"
        }
        
        # Validate metrics
        available_metrics = self.get_available_metrics()
        invalid_metrics = [m for m in metrics if m not in available_metrics]
        
        if invalid_metrics:
            preset['warnings'] = f"Invalid metrics: {invalid_metrics}"
        
        return preset
    
    def analyze_with_preset(self, audio_data: np.ndarray, 
                           preset: Dict[str, Any],
                           sample_rate: Optional[int] = None,
                           file_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Analyze audio using a predefined preset.
        
        Args:
            audio_data: Audio data as numpy array
            preset: Preset configuration dictionary
            sample_rate: Sample rate of the audio
            file_path: Optional file path for logging
            
        Returns:
            Dictionary containing analysis results
        """
        metrics = preset.get('metrics', [])
        return self.analyze_audio(audio_data, sample_rate, file_path, metrics)
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics."""
        stats = self.analyzer.get_performance_stats()
        stats.update({
            'total_analyses': self.analysis_count,
            'average_analysis_time': self.total_analysis_time / max(1, self.analysis_count),
            'memory_stats': self.memory_manager.get_memory_stats()
        })
        return stats
    
    def cleanup_memory(self):
        """Perform memory cleanup."""
        self.memory_manager.cleanup_memory(force=True)
        if hasattr(self.analyzer, 'clear_cache'):
            self.analyzer.clear_cache()
    
    def validate_configuration(self) -> List[str]:
        """Validate the current configuration."""
        return self.analyzer.validate_configuration()
    
    def export_configuration(self, file_path: str):
        """Export current configuration to file."""
        self.config.save_to_file(file_path)
    
    def import_configuration(self, file_path: str):
        """Import configuration from file."""
        if os.path.exists(file_path):
            self.config = AnalysisMetricsConfig(file_path)
            # Recreate analyzer with new config
            if hasattr(self.analyzer, 'clear_cache'):
                self.analyzer = MemoryOptimizedAnalyzer(self.config, self.sample_rate)
            else:
                self.analyzer = ModularAnalyzer(self.config, self.sample_rate)


# Convenience functions for backward compatibility
def analyze_audio_refactored(audio_data: np.ndarray, 
                           sample_rate: int = 44100,
                           file_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Refactored analyze_audio function for backward compatibility.
    
    This function provides the same interface as the original analyze_audio
    but uses the new modular approach internally.
    """
    analyzer = RefactoredVoiceAnalyzer(sample_rate)
    return analyzer.analyze_audio(audio_data, sample_rate, file_path)


def create_voice_analyzer(sample_rate: int = 44100, 
                         memory_optimized: bool = True,
                         config_file: Optional[str] = None) -> RefactoredVoiceAnalyzer:
    """
    Create a voice analyzer instance.
    
    Args:
        sample_rate: Default sample rate for audio processing
        memory_optimized: Whether to use memory optimization
        config_file: Optional path to configuration file
        
    Returns:
        Configured voice analyzer instance
    """
    return RefactoredVoiceAnalyzer(sample_rate, memory_optimized, config_file)


# Example usage and testing
if __name__ == "__main__":
    # Test the refactored analyzer
    print("Testing Refactored Voice Analyzer")
    print("=" * 40)
    
    # Create test audio
    sample_rate = 44100
    duration = 2.0
    t = np.linspace(0, duration, int(sample_rate * duration))
    test_audio = np.sin(2 * np.pi * 220 * t) + 0.1 * np.random.randn(len(t))
    
    # Create analyzer
    analyzer = create_voice_analyzer(sample_rate)
    
    # Test basic analysis
    print("Testing basic analysis...")
    results = analyzer.analyze_audio(test_audio, sample_rate)
    
    if 'error' not in results:
        print("✓ Analysis completed successfully")
        print(f"  Duration: {results.get('duration', 'N/A')} seconds")
        print(f"  Sample rate: {results.get('sample_rate', 'N/A')} Hz")
        print(f"  Analysis time: {results.get('analysis_time', 'N/A')} seconds")
        print(f"  Metrics computed: {results.get('metrics_computed', 'N/A')}")
    else:
        print(f"✗ Analysis failed: {results['error']}")
    
    # Test custom metrics
    print("\nTesting custom metrics...")
    custom_metrics = ['duration', 'mean_f0', 'spectral_centroid']
    custom_results = analyzer.analyze_audio(test_audio, sample_rate, 
                                          enabled_metrics=custom_metrics)
    
    if 'error' not in custom_results:
        print("✓ Custom analysis completed successfully")
        print(f"  Custom metrics: {custom_metrics}")
        for metric in custom_metrics:
            if metric in custom_results:
                print(f"  {metric}: {custom_results[metric]}")
    else:
        print(f"✗ Custom analysis failed: {custom_results['error']}")
    
    # Test performance stats
    print("\nPerformance Statistics:")
    stats = analyzer.get_performance_stats()
    print(f"  Total analyses: {stats.get('total_analyses', 0)}")
    print(f"  Average time: {stats.get('average_analysis_time', 0):.3f} seconds")
    
    # Test memory stats
    memory_stats = stats.get('memory_stats', {})
    if memory_stats:
        print(f"  Memory usage: {memory_stats.get('current', {}).get('process_rss_mb', 0):.1f} MB")
    
    print("\n✓ Refactored analyzer test completed!")
