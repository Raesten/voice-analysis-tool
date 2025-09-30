"""
Modular Voice Analysis Engine

This module provides a configuration-driven analysis engine that uses
individual metric classes for better modularity and testability.
"""

import numpy as np
import parselmouth
from typing import Dict, Any, Optional, List
import time
import gc
import matplotlib.pyplot as plt

from .metrics_config import AnalysisMetricsConfig, get_default_config
from .metric_classes import create_metric, BaseMetric


class ModularAnalyzer:
    """
    Modular voice analyzer using configuration-driven approach.
    
    This analyzer uses individual metric classes and a configuration system
    to provide flexible, testable, and maintainable voice analysis.
    """
    
    def __init__(self, config: Optional[AnalysisMetricsConfig] = None, 
                 sample_rate: int = 44100):
        """
        Initialize the modular analyzer.
        
        Args:
            config: Analysis metrics configuration. If None, uses default config.
            sample_rate: Default sample rate for audio processing
        """
        self.config = config or get_default_config()
        self.sample_rate = sample_rate
        self.metrics_cache = {}
        self.performance_stats = {
            'total_analyses': 0,
            'total_time': 0.0,
            'metric_times': {}
        }
    
    def analyze_audio(self, audio_data: np.ndarray, 
                     sample_rate: Optional[int] = None,
                     file_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Perform comprehensive voice analysis using configuration-driven approach.
        
        Args:
            audio_data: Audio data as numpy array
            sample_rate: Sample rate of the audio. If None, uses instance default.
            file_path: Optional file path for logging
            
        Returns:
            Dictionary containing all analysis results
        """
        start_time = time.time()
        
        if sample_rate is None:
            sample_rate = self.sample_rate
        
        # Validate input
        if audio_data is None or len(audio_data) == 0:
            return {'error': 'No audio data provided for analysis'}
        
        # Initialize results
        results = {
            'file_path': file_path,
            'analysis_timestamp': time.time(),
            'sample_rate': sample_rate,
            'duration': len(audio_data) / sample_rate
        }
        
        try:
            # Create Praat Sound object for metrics that need it
            sound = parselmouth.Sound(audio_data, sample_rate)
            
            # Get execution order based on dependencies
            execution_order = self.config.get_execution_order()
            
            # Execute metrics in dependency order
            for metric_name in execution_order:
                metric_config = self.config.get_metric_config(metric_name)
                if not metric_config or not metric_config.enabled:
                    continue
                
                try:
                    # Create metric instance
                    metric = create_metric(metric_name, metric_config.parameters)
                    
                    # Compute metric
                    metric_start = time.time()
                    metric_results = metric.compute(audio_data, sample_rate, sound, results)
                    metric_time = time.time() - metric_start
                    
                    # Update performance stats
                    self.performance_stats['metric_times'][metric_name] = (
                        self.performance_stats['metric_times'].get(metric_name, 0) + metric_time
                    )
                    
                    # Merge results
                    results.update(metric_results)
                    
                except Exception as e:
                    print(f"Error computing metric {metric_name}: {e}")
                    results[metric_name] = None
            
            # Add analysis metadata
            total_time = time.time() - start_time
            results['analysis_time'] = total_time
            results['metrics_computed'] = len(execution_order)
            
            # Update performance stats
            self.performance_stats['total_analyses'] += 1
            self.performance_stats['total_time'] += total_time
            
            # Clean up
            del sound
            gc.collect()
            
            return results
            
        except Exception as e:
            print(f"Analysis error: {e}")
            return {'error': str(e), 'file_path': file_path}
    
    def analyze_audio_file(self, file_path: str) -> Dict[str, Any]:
        """
        Analyze audio from file.
        
        Args:
            file_path: Path to audio file
            
        Returns:
            Dictionary containing analysis results
        """
        try:
            import librosa
            audio_data, sample_rate = librosa.load(file_path, sr=None)
            return self.analyze_audio(audio_data, sample_rate, file_path)
        except Exception as e:
            return {'error': f'Failed to load audio file: {e}', 'file_path': file_path}
    
    def get_enabled_metrics(self, category: Optional[str] = None) -> List[str]:
        """Get list of enabled metrics, optionally filtered by category."""
        if category:
            from .metrics_config import MetricCategory
            try:
                category_enum = MetricCategory(category)
                return self.config.get_enabled_metrics(category_enum)
            except ValueError:
                return []
        return self.config.get_enabled_metrics()
    
    def enable_metric(self, metric_name: str):
        """Enable a specific metric."""
        self.config.enable_metric(metric_name)
    
    def disable_metric(self, metric_name: str):
        """Disable a specific metric."""
        self.config.disable_metric(metric_name)
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics."""
        stats = self.performance_stats.copy()
        if stats['total_analyses'] > 0:
            stats['average_time'] = stats['total_time'] / stats['total_analyses']
        return stats
    
    def reset_performance_stats(self):
        """Reset performance statistics."""
        self.performance_stats = {
            'total_analyses': 0,
            'total_time': 0.0,
            'metric_times': {}
        }
    
    def create_custom_config(self, enabled_metrics: List[str]) -> 'ModularAnalyzer':
        """
        Create a new analyzer with custom metric selection.
        
        Args:
            enabled_metrics: List of metric names to enable
            
        Returns:
            New ModularAnalyzer instance with custom configuration
        """
        from .metrics_config import create_custom_config
        custom_config = create_custom_config(enabled_metrics)
        return ModularAnalyzer(custom_config, self.sample_rate)
    
    def get_metric_dependencies(self, metric_name: str) -> List[str]:
        """Get dependencies for a specific metric."""
        return self.config.get_dependencies(metric_name)
    
    def validate_configuration(self) -> List[str]:
        """
        Validate the current configuration for issues.
        
        Returns:
            List of validation warnings/errors
        """
        warnings = []
        
        # Check for circular dependencies
        try:
            self.config.get_execution_order()
        except ValueError as e:
            warnings.append(f"Circular dependency detected: {e}")
        
        # Check for missing dependencies
        for metric_name in self.config.get_enabled_metrics():
            dependencies = self.config.get_dependencies(metric_name)
            for dep in dependencies:
                if dep not in self.config.metrics:
                    warnings.append(f"Metric '{metric_name}' depends on unknown metric '{dep}'")
                elif not self.config.metrics[dep].enabled:
                    warnings.append(f"Metric '{metric_name}' depends on disabled metric '{dep}'")
        
        return warnings


class MemoryOptimizedAnalyzer(ModularAnalyzer):
    """
    Memory-optimized version of the modular analyzer.
    
    This analyzer includes additional memory management features
    for long-running applications.
    """
    
    def __init__(self, config: Optional[AnalysisMetricsConfig] = None, 
                 sample_rate: int = 44100, max_cache_size: int = 100):
        """
        Initialize memory-optimized analyzer.
        
        Args:
            config: Analysis metrics configuration
            sample_rate: Default sample rate
            max_cache_size: Maximum number of results to cache
        """
        super().__init__(config, sample_rate)
        self.max_cache_size = max_cache_size
        self.memory_stats = {
            'cache_hits': 0,
            'cache_misses': 0,
            'memory_cleanups': 0
        }
    
    def analyze_audio(self, audio_data: np.ndarray, 
                     sample_rate: Optional[int] = None,
                     file_path: Optional[str] = None,
                     use_cache: bool = True) -> Dict[str, Any]:
        """
        Perform analysis with memory optimization.
        
        Args:
            audio_data: Audio data as numpy array
            sample_rate: Sample rate of the audio
            file_path: Optional file path for caching
            use_cache: Whether to use result caching
            
        Returns:
            Dictionary containing analysis results
        """
        # Check cache first
        if use_cache and file_path and file_path in self.metrics_cache:
            self.memory_stats['cache_hits'] += 1
            return self.metrics_cache[file_path].copy()
        
        self.memory_stats['cache_misses'] += 1
        
        # Perform analysis
        results = super().analyze_audio(audio_data, sample_rate, file_path)
        
        # Cache results if file path provided
        if use_cache and file_path and 'error' not in results:
            self._cache_results(file_path, results)
        
        # Periodic memory cleanup
        if self.performance_stats['total_analyses'] % 10 == 0:
            self._cleanup_memory()
        
        return results
    
    def _cache_results(self, file_path: str, results: Dict[str, Any]):
        """Cache analysis results."""
        # Remove oldest entries if cache is full
        if len(self.metrics_cache) >= self.max_cache_size:
            oldest_key = min(self.metrics_cache.keys(), 
                           key=lambda k: self.metrics_cache[k].get('analysis_timestamp', 0))
            del self.metrics_cache[oldest_key]
        
        self.metrics_cache[file_path] = results.copy()
    
    def _cleanup_memory(self):
        """Perform memory cleanup."""
        # Clear matplotlib figure cache
        plt.close('all')
        
        # Force garbage collection
        gc.collect()
        
        self.memory_stats['memory_cleanups'] += 1
    
    def clear_cache(self):
        """Clear the results cache."""
        self.metrics_cache.clear()
        self._cleanup_memory()
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get memory usage statistics."""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        
        stats = self.memory_stats.copy()
        stats.update({
            'cache_size': len(self.metrics_cache),
            'rss_mb': memory_info.rss / (1024 * 1024),
            'vms_mb': memory_info.vms / (1024 * 1024),
            'cache_hit_rate': (self.memory_stats['cache_hits'] / 
                             max(1, self.memory_stats['cache_hits'] + self.memory_stats['cache_misses']))
        })
        
        return stats


# Convenience functions
def create_analyzer(metrics: Optional[List[str]] = None, 
                   memory_optimized: bool = False) -> ModularAnalyzer:
    """
    Create a voice analyzer with optional custom metric selection.
    
    Args:
        metrics: List of metric names to enable. If None, enables all metrics.
        memory_optimized: Whether to use memory-optimized analyzer
        
    Returns:
        Configured analyzer instance
    """
    if metrics is None:
        config = get_default_config()
    else:
        from .metrics_config import create_custom_config
        config = create_custom_config(metrics)
    
    if memory_optimized:
        return MemoryOptimizedAnalyzer(config)
    else:
        return ModularAnalyzer(config)


def analyze_voice_modular(audio_data: np.ndarray, 
                         sample_rate: int = 44100,
                         metrics: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Quick analysis function using modular approach.
    
    Args:
        audio_data: Audio data as numpy array
        sample_rate: Sample rate of the audio
        metrics: Optional list of specific metrics to compute
        
    Returns:
        Dictionary containing analysis results
    """
    analyzer = create_analyzer(metrics)
    return analyzer.analyze_audio(audio_data, sample_rate)
