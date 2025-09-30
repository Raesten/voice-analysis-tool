"""
Analysis Metrics Configuration System

This module provides a configuration-driven approach to voice analysis,
making it easy to add, remove, or modify analysis metrics without changing
the core analysis logic.
"""

import json
import os
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass
from enum import Enum


class MetricCategory(Enum):
    """Categories for organizing analysis metrics."""
    BASIC = "basic"
    PITCH = "pitch"
    INTENSITY = "intensity"
    SPECTRAL = "spectral"
    FORMANT = "formant"
    QUALITY = "quality"
    TIMING = "timing"
    CLASSIFICATION = "classification"


@dataclass
class MetricConfig:
    """Configuration for a single analysis metric."""
    name: str
    category: MetricCategory
    enabled: bool = True
    weight: float = 1.0
    parameters: Dict[str, Any] = None
    dependencies: List[str] = None
    description: str = ""
    
    def __post_init__(self):
        if self.parameters is None:
            self.parameters = {}
        if self.dependencies is None:
            self.dependencies = []


class AnalysisMetricsConfig:
    """Configuration manager for analysis metrics."""
    
    def __init__(self, config_file: Optional[str] = None):
        """
        Initialize the metrics configuration.
        
        Args:
            config_file: Path to JSON configuration file. If None, uses default config.
        """
        self.metrics: Dict[str, MetricConfig] = {}
        self.categories: Dict[MetricCategory, List[str]] = {cat: [] for cat in MetricCategory}
        
        if config_file and os.path.exists(config_file):
            self.load_from_file(config_file)
        else:
            self._load_default_config()
    
    def _load_default_config(self):
        """Load the default metrics configuration."""
        default_metrics = {
            # Basic Information
            "duration": MetricConfig(
                name="duration",
                category=MetricCategory.BASIC,
                description="Audio duration in seconds"
            ),
            "sample_rate": MetricConfig(
                name="sample_rate", 
                category=MetricCategory.BASIC,
                description="Audio sample rate"
            ),
            "rms_amplitude": MetricConfig(
                name="rms_amplitude",
                category=MetricCategory.BASIC,
                description="Root mean square amplitude"
            ),
            "zero_crossing_rate": MetricConfig(
                name="zero_crossing_rate",
                category=MetricCategory.BASIC,
                description="Zero crossing rate"
            ),
            
            # Pitch Analysis
            "mean_f0": MetricConfig(
                name="mean_f0",
                category=MetricCategory.PITCH,
                weight=0.25,
                parameters={"pitch_floor": 50.0, "pitch_ceiling": 500.0},
                description="Mean fundamental frequency"
            ),
            "f0_range": MetricConfig(
                name="f0_range",
                category=MetricCategory.PITCH,
                weight=0.20,
                dependencies=["mean_f0"],
                description="Fundamental frequency range"
            ),
            "f0_std": MetricConfig(
                name="f0_std",
                category=MetricCategory.PITCH,
                weight=0.15,
                dependencies=["mean_f0"],
                description="F0 standard deviation"
            ),
            "voicing_ratio": MetricConfig(
                name="voicing_ratio",
                category=MetricCategory.PITCH,
                weight=0.10,
                description="Ratio of voiced frames"
            ),
            
            # Intensity Analysis
            "mean_intensity": MetricConfig(
                name="mean_intensity",
                category=MetricCategory.INTENSITY,
                weight=0.20,
                description="Mean intensity in dB"
            ),
            "intensity_range": MetricConfig(
                name="intensity_range",
                category=MetricCategory.INTENSITY,
                weight=0.15,
                dependencies=["mean_intensity"],
                description="Intensity range in dB"
            ),
            "intensity_std": MetricConfig(
                name="intensity_std",
                category=MetricCategory.INTENSITY,
                weight=0.10,
                dependencies=["mean_intensity"],
                description="Intensity standard deviation"
            ),
            
            # Spectral Analysis
            "spectral_centroid": MetricConfig(
                name="spectral_centroid",
                category=MetricCategory.SPECTRAL,
                weight=0.15,
                description="Spectral centroid frequency"
            ),
            "spectral_rolloff": MetricConfig(
                name="spectral_rolloff",
                category=MetricCategory.SPECTRAL,
                weight=0.10,
                description="Spectral rolloff frequency"
            ),
            "spectral_bandwidth": MetricConfig(
                name="spectral_bandwidth",
                category=MetricCategory.SPECTRAL,
                weight=0.10,
                description="Spectral bandwidth"
            ),
            "mfccs": MetricConfig(
                name="mfccs",
                category=MetricCategory.SPECTRAL,
                weight=0.15,
                parameters={"n_mfcc": 13},
                description="Mel-frequency cepstral coefficients"
            ),
            
            # Formant Analysis
            "f1_mean": MetricConfig(
                name="f1_mean",
                category=MetricCategory.FORMANT,
                weight=0.15,
                parameters={"max_formant": 5500.0},
                description="Mean first formant frequency"
            ),
            "f2_mean": MetricConfig(
                name="f2_mean",
                category=MetricCategory.FORMANT,
                weight=0.15,
                parameters={"max_formant": 5500.0},
                description="Mean second formant frequency"
            ),
            "f3_mean": MetricConfig(
                name="f3_mean",
                category=MetricCategory.FORMANT,
                weight=0.10,
                parameters={"max_formant": 5500.0},
                description="Mean third formant frequency"
            ),
            
            # Voice Quality
            "jitter_local": MetricConfig(
                name="jitter_local",
                category=MetricCategory.QUALITY,
                weight=-0.10,  # Negative weight (lower is better)
                description="Local jitter (pitch period variability)"
            ),
            "shimmer_local": MetricConfig(
                name="shimmer_local",
                category=MetricCategory.QUALITY,
                weight=-0.10,  # Negative weight (lower is better)
                description="Local shimmer (amplitude variability)"
            ),
            "hnr": MetricConfig(
                name="hnr",
                category=MetricCategory.QUALITY,
                weight=0.15,
                description="Harmonic-to-noise ratio"
            ),
            
            # Timing Analysis
            "speaking_rate": MetricConfig(
                name="speaking_rate",
                category=MetricCategory.TIMING,
                weight=0.10,
                description="Speaking rate (syllables per second)"
            ),
            "pause_ratio": MetricConfig(
                name="pause_ratio",
                category=MetricCategory.TIMING,
                weight=0.05,
                description="Ratio of pause time to total time"
            ),
            
            # Classification
            "voice_type": MetricConfig(
                name="voice_type",
                category=MetricCategory.CLASSIFICATION,
                weight=0.20,
                dependencies=["mean_f0", "f0_range", "intensity_range"],
                description="Voice type classification"
            ),
            "overall_quality": MetricConfig(
                name="overall_quality",
                category=MetricCategory.CLASSIFICATION,
                weight=0.15,
                dependencies=["jitter_local", "shimmer_local", "hnr"],
                description="Overall voice quality score"
            )
        }
        
        for metric_name, metric_config in default_metrics.items():
            self.add_metric(metric_name, metric_config)
    
    def add_metric(self, name: str, config: MetricConfig):
        """Add a metric configuration."""
        self.metrics[name] = config
        self.categories[config.category].append(name)
    
    def get_enabled_metrics(self, category: Optional[MetricCategory] = None) -> List[str]:
        """Get list of enabled metric names, optionally filtered by category."""
        if category:
            return [name for name in self.categories[category] 
                   if self.metrics[name].enabled]
        return [name for name, config in self.metrics.items() if config.enabled]
    
    def get_metric_config(self, name: str) -> Optional[MetricConfig]:
        """Get configuration for a specific metric."""
        return self.metrics.get(name)
    
    def enable_metric(self, name: str):
        """Enable a metric."""
        if name in self.metrics:
            self.metrics[name].enabled = True
    
    def disable_metric(self, name: str):
        """Disable a metric."""
        if name in self.metrics:
            self.metrics[name].enabled = False
    
    def get_dependencies(self, metric_name: str) -> List[str]:
        """Get dependencies for a metric."""
        config = self.get_metric_config(metric_name)
        return config.dependencies if config else []
    
    def get_execution_order(self) -> List[str]:
        """Get metrics in dependency-resolved execution order."""
        # Simple topological sort for dependencies
        visited = set()
        temp_visited = set()
        result = []
        
        def visit(metric_name):
            if metric_name in temp_visited:
                raise ValueError(f"Circular dependency detected involving {metric_name}")
            if metric_name in visited:
                return
            
            temp_visited.add(metric_name)
            for dep in self.get_dependencies(metric_name):
                visit(dep)
            temp_visited.remove(metric_name)
            visited.add(metric_name)
            result.append(metric_name)
        
        for metric_name in self.get_enabled_metrics():
            if metric_name not in visited:
                visit(metric_name)
        
        return result
    
    def save_to_file(self, filepath: str):
        """Save configuration to JSON file."""
        config_data = {
            "metrics": {
                name: {
                    "name": config.name,
                    "category": config.category.value,
                    "enabled": config.enabled,
                    "weight": config.weight,
                    "parameters": config.parameters,
                    "dependencies": config.dependencies,
                    "description": config.description
                }
                for name, config in self.metrics.items()
            }
        }
        
        with open(filepath, 'w') as f:
            json.dump(config_data, f, indent=2)
    
    def load_from_file(self, filepath: str):
        """Load configuration from JSON file."""
        with open(filepath, 'r') as f:
            config_data = json.load(f)
        
        self.metrics.clear()
        self.categories = {cat: [] for cat in MetricCategory}
        
        for name, data in config_data["metrics"].items():
            config = MetricConfig(
                name=data["name"],
                category=MetricCategory(data["category"]),
                enabled=data["enabled"],
                weight=data["weight"],
                parameters=data.get("parameters", {}),
                dependencies=data.get("dependencies", []),
                description=data.get("description", "")
            )
            self.add_metric(name, config)
    
    def get_category_weights(self) -> Dict[MetricCategory, float]:
        """Get total weights for each category."""
        category_weights = {}
        for category in MetricCategory:
            total_weight = sum(
                abs(config.weight) for name, config in self.metrics.items()
                if config.category == category and config.enabled
            )
            category_weights[category] = total_weight
        return category_weights
    
    def validate_configuration(self) -> List[str]:
        """Validate the current configuration and return warnings."""
        warnings = []
        
        # Check for circular dependencies
        for metric_name in self.metrics:
            if self._has_circular_dependency(metric_name, set()):
                warnings.append(f"Circular dependency detected for metric: {metric_name}")
        
        # Check for missing dependencies
        for metric_name, config in self.metrics.items():
            if config.enabled:
                for dep in config.dependencies:
                    if dep not in self.metrics:
                        warnings.append(f"Metric {metric_name} depends on missing metric: {dep}")
                    elif not self.metrics[dep].enabled:
                        warnings.append(f"Metric {metric_name} depends on disabled metric: {dep}")
        
        # Check for reasonable weight distribution
        total_weight = sum(abs(config.weight) for config in self.metrics.values() if config.enabled)
        if total_weight == 0:
            warnings.append("No metrics have non-zero weights")
        elif total_weight > 10:
            warnings.append(f"Total weight ({total_weight:.2f}) is very high, consider normalizing")
        
        return warnings
    
    def _has_circular_dependency(self, metric_name: str, visited: set) -> bool:
        """Check if a metric has circular dependencies."""
        if metric_name in visited:
            return True
        
        if metric_name not in self.metrics:
            return False
        
        visited.add(metric_name)
        config = self.metrics[metric_name]
        
        for dep in config.dependencies:
            if self._has_circular_dependency(dep, visited.copy()):
                return True
        
        return False


# Default configuration instance
DEFAULT_CONFIG = AnalysisMetricsConfig()


def get_default_config() -> AnalysisMetricsConfig:
    """Get the default metrics configuration."""
    return DEFAULT_CONFIG


def create_custom_config(metrics_to_enable: List[str], 
                        config_file: Optional[str] = None) -> AnalysisMetricsConfig:
    """
    Create a custom configuration with only specified metrics enabled.
    
    Args:
        metrics_to_enable: List of metric names to enable
        config_file: Optional path to base configuration file
        
    Returns:
        Custom AnalysisMetricsConfig instance
    """
    config = AnalysisMetricsConfig(config_file)
    
    # Disable all metrics first
    for metric_name in config.metrics:
        config.disable_metric(metric_name)
    
    # Enable only specified metrics
    for metric_name in metrics_to_enable:
        if metric_name in config.metrics:
            config.enable_metric(metric_name)
        else:
            print(f"Warning: Unknown metric '{metric_name}' requested")
    
    return config
