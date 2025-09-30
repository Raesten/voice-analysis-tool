"""
Plugin Architecture for Voice Analysis Tool

This module provides a flexible plugin system that allows third-party developers
and researchers to extend the voice analysis tool with new metrics, analysis types,
and features without modifying the core codebase.
"""

import os
import sys
import importlib
import inspect
from typing import Dict, List, Any, Optional, Type, Callable, Protocol
from dataclasses import dataclass
from abc import ABC, abstractmethod
import json
import uuid
from datetime import datetime

from .metric_classes import BaseMetric
from .metrics_config import AnalysisMetricsConfig, MetricCategory


class PluginProtocol(Protocol):
    """Protocol that all plugins must implement."""
    
    def get_plugin_info(self) -> Dict[str, Any]:
        """Get plugin metadata."""
        ...
    
    def initialize(self, config: Dict[str, Any]) -> bool:
        """Initialize the plugin."""
        ...
    
    def cleanup(self) -> None:
        """Cleanup plugin resources."""
        ...


@dataclass
class PluginInfo:
    """Information about a plugin."""
    name: str
    version: str
    description: str
    author: str
    plugin_type: str  # 'metric', 'analyzer', 'visualization', 'export'
    dependencies: List[str] = None
    min_version: str = "1.0.0"
    max_version: str = "2.0.0"
    created_at: datetime = None
    plugin_id: str = None
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.plugin_id is None:
            self.plugin_id = str(uuid.uuid4())


class MetricPlugin(ABC):
    """Base class for metric plugins."""
    
    @abstractmethod
    def get_metric_class(self) -> Type[BaseMetric]:
        """Return the metric class for this plugin."""
        pass
    
    @abstractmethod
    def get_metric_config(self) -> Dict[str, Any]:
        """Return metric configuration."""
        pass


class AnalyzerPlugin(ABC):
    """Base class for analyzer plugins."""
    
    @abstractmethod
    def analyze(self, audio_data: Any, sample_rate: int, **kwargs) -> Dict[str, Any]:
        """Perform analysis."""
        pass
    
    @abstractmethod
    def get_supported_formats(self) -> List[str]:
        """Get supported audio formats."""
        pass


class VisualizationPlugin(ABC):
    """Base class for visualization plugins."""
    
    @abstractmethod
    def create_visualization(self, data: Dict[str, Any], **kwargs) -> Any:
        """Create visualization from data."""
        pass
    
    @abstractmethod
    def get_visualization_types(self) -> List[str]:
        """Get supported visualization types."""
        pass


class ExportPlugin(ABC):
    """Base class for export plugins."""
    
    @abstractmethod
    def export(self, data: Dict[str, Any], file_path: str, **kwargs) -> bool:
        """Export data to file."""
        pass
    
    @abstractmethod
    def get_supported_formats(self) -> List[str]:
        """Get supported export formats."""
        pass


class PluginManager:
    """Manages plugin loading, registration, and execution."""
    
    def __init__(self, plugin_directory: str = "plugins"):
        self.plugin_directory = plugin_directory
        self.loaded_plugins: Dict[str, Any] = {}
        self.plugin_info: Dict[str, PluginInfo] = {}
        self.metric_plugins: Dict[str, MetricPlugin] = {}
        self.analyzer_plugins: Dict[str, AnalyzerPlugin] = {}
        self.visualization_plugins: Dict[str, VisualizationPlugin] = {}
        self.export_plugins: Dict[str, ExportPlugin] = {}
        
        # Ensure plugin directory exists
        os.makedirs(plugin_directory, exist_ok=True)
        
        # Load plugins on initialization
        self.load_all_plugins()
    
    def load_plugin(self, plugin_path: str) -> bool:
        """Load a single plugin from file path."""
        try:
            # Add plugin directory to Python path
            plugin_dir = os.path.dirname(plugin_path)
            if plugin_dir not in sys.path:
                sys.path.insert(0, plugin_dir)
            
            # Import plugin module
            module_name = os.path.splitext(os.path.basename(plugin_path))[0]
            module = importlib.import_module(module_name)
            
            # Find plugin classes
            plugin_classes = self._find_plugin_classes(module)
            
            for plugin_class in plugin_classes:
                plugin_instance = plugin_class()
                
                # Get plugin info
                if hasattr(plugin_instance, 'get_plugin_info'):
                    info_dict = plugin_instance.get_plugin_info()
                    plugin_info = PluginInfo(**info_dict)
                else:
                    # Create default info
                    plugin_info = PluginInfo(
                        name=module_name,
                        version="1.0.0",
                        description="No description provided",
                        author="Unknown",
                        plugin_type="unknown"
                    )
                
                # Register plugin
                self._register_plugin(plugin_instance, plugin_info)
            
            return True
            
        except Exception as e:
            print(f"Error loading plugin {plugin_path}: {e}")
            return False
    
    def load_all_plugins(self):
        """Load all plugins from the plugin directory."""
        if not os.path.exists(self.plugin_directory):
            return
        
        for filename in os.listdir(self.plugin_directory):
            if filename.endswith('.py') and not filename.startswith('__'):
                plugin_path = os.path.join(self.plugin_directory, filename)
                self.load_plugin(plugin_path)
    
    def _find_plugin_classes(self, module) -> List[Type]:
        """Find plugin classes in a module."""
        plugin_classes = []
        
        for name, obj in inspect.getmembers(module, inspect.isclass):
            if (inspect.ismodule(obj.__module__) and 
                obj.__module__ == module.__name__ and
                not name.startswith('_')):
                
                # Check if it's a plugin class
                if (issubclass(obj, (MetricPlugin, AnalyzerPlugin, 
                                   VisualizationPlugin, ExportPlugin)) and
                    obj not in (MetricPlugin, AnalyzerPlugin, 
                              VisualizationPlugin, ExportPlugin)):
                    plugin_classes.append(obj)
        
        return plugin_classes
    
    def _register_plugin(self, plugin_instance: Any, plugin_info: PluginInfo):
        """Register a plugin instance."""
        plugin_id = plugin_info.plugin_id
        
        self.loaded_plugins[plugin_id] = plugin_instance
        self.plugin_info[plugin_id] = plugin_info
        
        # Register by type
        if isinstance(plugin_instance, MetricPlugin):
            self.metric_plugins[plugin_id] = plugin_instance
        elif isinstance(plugin_instance, AnalyzerPlugin):
            self.analyzer_plugins[plugin_id] = plugin_instance
        elif isinstance(plugin_instance, VisualizationPlugin):
            self.visualization_plugins[plugin_id] = plugin_instance
        elif isinstance(plugin_instance, ExportPlugin):
            self.export_plugins[plugin_id] = plugin_instance
    
    def get_plugin_info(self, plugin_id: str) -> Optional[PluginInfo]:
        """Get information about a specific plugin."""
        return self.plugin_info.get(plugin_id)
    
    def list_plugins(self, plugin_type: Optional[str] = None) -> List[PluginInfo]:
        """List all loaded plugins, optionally filtered by type."""
        plugins = list(self.plugin_info.values())
        
        if plugin_type:
            plugins = [p for p in plugins if p.plugin_type == plugin_type]
        
        return plugins
    
    def get_metric_plugins(self) -> Dict[str, MetricPlugin]:
        """Get all metric plugins."""
        return self.metric_plugins.copy()
    
    def get_analyzer_plugins(self) -> Dict[str, AnalyzerPlugin]:
        """Get all analyzer plugins."""
        return self.analyzer_plugins.copy()
    
    def get_visualization_plugins(self) -> Dict[str, VisualizationPlugin]:
        """Get all visualization plugins."""
        return self.visualization_plugins.copy()
    
    def get_export_plugins(self) -> Dict[str, ExportPlugin]:
        """Get all export plugins."""
        return self.export_plugins.copy()
    
    def execute_metric_plugin(self, plugin_id: str, audio_data: Any, 
                            sample_rate: int, **kwargs) -> Dict[str, Any]:
        """Execute a metric plugin."""
        if plugin_id not in self.metric_plugins:
            raise ValueError(f"Metric plugin {plugin_id} not found")
        
        plugin = self.metric_plugins[plugin_id]
        metric_class = plugin.get_metric_class()
        metric_instance = metric_class(plugin_id, plugin.get_metric_config())
        
        return metric_instance.compute(audio_data, sample_rate, **kwargs)
    
    def execute_analyzer_plugin(self, plugin_id: str, audio_data: Any, 
                              sample_rate: int, **kwargs) -> Dict[str, Any]:
        """Execute an analyzer plugin."""
        if plugin_id not in self.analyzer_plugins:
            raise ValueError(f"Analyzer plugin {plugin_id} not found")
        
        plugin = self.analyzer_plugins[plugin_id]
        return plugin.analyze(audio_data, sample_rate, **kwargs)
    
    def execute_visualization_plugin(self, plugin_id: str, data: Dict[str, Any], 
                                   **kwargs) -> Any:
        """Execute a visualization plugin."""
        if plugin_id not in self.visualization_plugins:
            raise ValueError(f"Visualization plugin {plugin_id} not found")
        
        plugin = self.visualization_plugins[plugin_id]
        return plugin.create_visualization(data, **kwargs)
    
    def execute_export_plugin(self, plugin_id: str, data: Dict[str, Any], 
                            file_path: str, **kwargs) -> bool:
        """Execute an export plugin."""
        if plugin_id not in self.export_plugins:
            raise ValueError(f"Export plugin {plugin_id} not found")
        
        plugin = self.export_plugins[plugin_id]
        return plugin.export(data, file_path, **kwargs)
    
    def unload_plugin(self, plugin_id: str) -> bool:
        """Unload a plugin."""
        if plugin_id not in self.loaded_plugins:
            return False
        
        plugin = self.loaded_plugins[plugin_id]
        
        # Call cleanup if available
        if hasattr(plugin, 'cleanup'):
            plugin.cleanup()
        
        # Remove from all registries
        del self.loaded_plugins[plugin_id]
        del self.plugin_info[plugin_id]
        
        if plugin_id in self.metric_plugins:
            del self.metric_plugins[plugin_id]
        if plugin_id in self.analyzer_plugins:
            del self.analyzer_plugins[plugin_id]
        if plugin_id in self.visualization_plugins:
            del self.visualization_plugins[plugin_id]
        if plugin_id in self.export_plugins:
            del self.export_plugins[plugin_id]
        
        return True
    
    def reload_plugin(self, plugin_id: str) -> bool:
        """Reload a plugin."""
        if plugin_id not in self.plugin_info:
            return False
        
        plugin_info = self.plugin_info[plugin_id]
        plugin_path = os.path.join(self.plugin_directory, f"{plugin_info.name}.py")
        
        # Unload first
        self.unload_plugin(plugin_id)
        
        # Reload
        return self.load_plugin(plugin_path)


class VOIASPluginManager:
    """Specialized plugin manager for VOIAS integration."""
    
    def __init__(self, plugin_manager: PluginManager):
        self.plugin_manager = plugin_manager
        self.voias_plugins: Dict[str, Any] = {}
        self.voias_versions = {
            "1.0": "VOIAS-1",
            "2.0": "VOIAS-2"
        }
    
    def register_voias_plugin(self, version: str, plugin_instance: Any):
        """Register a VOIAS plugin for a specific version."""
        self.voias_plugins[version] = plugin_instance
    
    def get_voias_plugin(self, version: str) -> Optional[Any]:
        """Get VOIAS plugin for specific version."""
        return self.voias_plugins.get(version)
    
    def get_available_voias_versions(self) -> List[str]:
        """Get list of available VOIAS versions."""
        return list(self.voias_plugins.keys())
    
    def execute_voias_analysis(self, version: str, audio_data: Any, 
                             sample_rate: int, **kwargs) -> Dict[str, Any]:
        """Execute VOIAS analysis for specific version."""
        plugin = self.get_voias_plugin(version)
        if not plugin:
            raise ValueError(f"VOIAS plugin for version {version} not found")
        
        return plugin.analyze(audio_data, sample_rate, **kwargs)


# Example plugin implementations
class ExampleMetricPlugin(MetricPlugin):
    """Example metric plugin for demonstration."""
    
    def get_plugin_info(self) -> Dict[str, Any]:
        return {
            "name": "example_metric",
            "version": "1.0.0",
            "description": "Example metric plugin",
            "author": "Developer",
            "plugin_type": "metric",
            "dependencies": [],
            "min_version": "1.0.0",
            "max_version": "2.0.0"
        }
    
    def initialize(self, config: Dict[str, Any]) -> bool:
        return True
    
    def cleanup(self) -> None:
        pass
    
    def get_metric_class(self) -> Type[BaseMetric]:
        from .metric_classes import BaseMetric
        
        class ExampleMetric(BaseMetric):
            def compute(self, audio_data, sample_rate, **kwargs):
                return {self.name: len(audio_data)}
        
        return ExampleMetric
    
    def get_metric_config(self) -> Dict[str, Any]:
        return {
            "category": "basic",
            "weight": 1.0,
            "description": "Example metric that returns audio length"
        }


class ExampleVOIASPlugin:
    """Example VOIAS plugin for demonstration."""
    
    def __init__(self, version: str):
        self.version = version
    
    def get_plugin_info(self) -> Dict[str, Any]:
        return {
            "name": f"voias_{self.version}",
            "version": self.version,
            "description": f"VOIAS-{self.version} analysis plugin",
            "author": "VOIAS Team",
            "plugin_type": "analyzer",
            "dependencies": [],
            "min_version": "1.0.0",
            "max_version": "2.0.0"
        }
    
    def analyze(self, audio_data: Any, sample_rate: int, **kwargs) -> Dict[str, Any]:
        """Perform VOIAS analysis."""
        # This is a simplified example
        return {
            "voias_version": self.version,
            "analysis_type": "voias",
            "results": {
                "basic_metrics": {
                    "duration": len(audio_data) / sample_rate,
                    "sample_rate": sample_rate
                }
            }
        }


# Example usage and testing
if __name__ == "__main__":
    # Create plugin manager
    manager = PluginManager()
    
    # Create example plugin
    example_plugin = ExampleMetricPlugin()
    
    # Register plugin
    plugin_info = PluginInfo(**example_plugin.get_plugin_info())
    manager._register_plugin(example_plugin, plugin_info)
    
    # List plugins
    plugins = manager.list_plugins()
    print(f"Loaded {len(plugins)} plugins")
    
    for plugin in plugins:
        print(f"- {plugin.name} v{plugin.version}: {plugin.description}")
    
    # Test VOIAS plugin
    voias_manager = VOIASPluginManager(manager)
    voias_plugin = ExampleVOIASPlugin("2.0")
    voias_manager.register_voias_plugin("2.0", voias_plugin)
    
    # Test VOIAS analysis
    import numpy as np
    test_audio = np.random.randn(44100)
    results = voias_manager.execute_voias_analysis("2.0", test_audio, 44100)
    print(f"VOIAS analysis results: {results}")
