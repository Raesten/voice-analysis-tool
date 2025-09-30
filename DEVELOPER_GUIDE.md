# Voice Analysis Tool - Developer Guide

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Modular UI System](#modular-ui-system)
3. [Versioned Session System](#versioned-session-system)
4. [Plugin Architecture](#plugin-architecture)
5. [Adding New Exercises](#adding-new-exercises)
6. [Adding New Metrics](#adding-new-metrics)
7. [VOIAS Integration](#voias-integration)
8. [Data Migration](#data-migration)
9. [Testing Guidelines](#testing-guidelines)
10. [Code Style and Conventions](#code-style-and-conventions)

## Architecture Overview

The Voice Analysis Tool is built with a modular, extensible architecture that allows for easy addition of new features without modifying core code.

### Core Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Voice Analysis Tool                      │
├─────────────────────────────────────────────────────────────┤
│  UI Layer (Modular UI System)                              │
│  ├── Exercise Templates                                     │
│  ├── Component Library                                      │
│  └── Tab Generator                                          │
├─────────────────────────────────────────────────────────────┤
│  Analysis Layer (Plugin System)                            │
│  ├── Metric Plugins                                         │
│  ├── Analyzer Plugins                                       │
│  ├── Visualization Plugins                                  │
│  └── Export Plugins                                         │
├─────────────────────────────────────────────────────────────┤
│  Data Layer (Versioned Sessions)                           │
│  ├── Session Manager                                        │
│  ├── Migration System                                       │
│  └── Schema Evolution                                       │
├─────────────────────────────────────────────────────────────┤
│  Core Layer (Modular Analyzer)                             │
│  ├── Configuration System                                   │
│  ├── Metric Classes                                         │
│  └── Memory Management                                      │
└─────────────────────────────────────────────────────────────┘
```

## Modular UI System

The UI system is designed to be template-driven, allowing new exercises to be added without code changes.

### Key Concepts

- **Exercise Templates**: JSON-based definitions of exercise UI layouts
- **UI Components**: Reusable, configurable UI elements
- **Tab Generator**: Creates exercise tabs from templates
- **Component Library**: Standardized UI components

### Adding a New Exercise

1. **Create Exercise Template** (`ui/templates/new_exercise.json`):
```json
{
  "name": "new_exercise",
  "exercise_type": "custom",
  "display_name": "New Exercise",
  "description": "Description of the new exercise",
  "icon": "🎵",
  "version": "1.0",
  "ui_components": [
    {
      "component_type": "group",
      "name": "recording_controls",
      "properties": {"title": "Recording Controls"},
      "position": {"x": 10, "y": 10, "width": 300, "height": 150},
      "children": [
        {
          "component_type": "button",
          "name": "record_button",
          "properties": {"text": "Record", "enabled": true},
          "position": {"x": 10, "y": 10, "width": 80, "height": 30}
        }
      ]
    }
  ],
  "metrics": ["duration", "mean_f0", "custom_metric"],
  "recording_settings": {"sample_rate": 44100, "channels": 1},
  "analysis_settings": {"pitch_floor": 50, "pitch_ceiling": 500}
}
```

2. **Register Exercise Type** (in `ui/modular_ui_system.py`):
```python
class ExerciseType(Enum):
    # ... existing types ...
    NEW_EXERCISE = "new_exercise"
```

3. **Load Template** (in your application):
```python
ui_manager = ModularUIManager(main_window)
ui_manager.load_templates_from_directory()
new_tab = ui_manager.create_exercise_tab("new_exercise")
```

### Custom UI Components

To create a custom UI component:

1. **Inherit from Base Class**:
```python
class CustomComponent(ModularUIComponent):
    def __init__(self, config: UIComponent, parent=None):
        super().__init__(config, parent)
        self.setup_ui()
    
    def setup_ui(self):
        # Custom UI setup
        pass
    
    def get_value(self) -> Any:
        # Return component value
        pass
    
    def set_value(self, value: Any):
        # Set component value
        pass
```

2. **Register Component** (in `ExerciseTabGenerator`):
```python
component_classes = {
    # ... existing components ...
    'custom': CustomComponent
}
```

## Versioned Session System

The session system supports data evolution while maintaining backward compatibility.

### Session Data Structure

```python
@dataclass
class SessionData:
    version: str = "2.0"
    session_id: str
    patient_info: PatientInfo
    exercises: List[ExerciseSession]
    global_settings: Dict[str, Any]
    created_at: datetime
    modified_at: datetime
    tags: List[str]
    custom_data: Dict[str, Any]
```

### Adding New Fields

1. **Update Data Classes**:
```python
@dataclass
class ExerciseSession:
    # ... existing fields ...
    new_field: Optional[str] = None  # New field with default
```

2. **Add Migration** (in `SessionMigrator`):
```python
def _migrate_2_0_to_2_1(self, data: Dict[str, Any]) -> Dict[str, Any]:
    """Migrate from version 2.0 to 2.1 - Add new field."""
    data['version'] = '2.1'
    
    # Add new field with default value
    if 'exercises' in data:
        for exercise in data['exercises']:
            if 'new_field' not in exercise:
                exercise['new_field'] = 'default_value'
    
    return data
```

3. **Update Version Enum**:
```python
class SessionVersion(Enum):
    # ... existing versions ...
    V2_1 = "2.1"
    CURRENT = V2_1
```

### Schema Evolution Best Practices

- **Always provide defaults** for new fields
- **Use Optional types** for new fields that might not exist in older data
- **Test migrations** with real data from all supported versions
- **Document breaking changes** in migration comments
- **Version your schemas** clearly and consistently

## Plugin Architecture

The plugin system allows third-party developers to extend functionality.

### Plugin Types

1. **Metric Plugins**: Add new analysis metrics
2. **Analyzer Plugins**: Add new analysis algorithms
3. **Visualization Plugins**: Add new visualization types
4. **Export Plugins**: Add new export formats

### Creating a Metric Plugin

1. **Create Plugin File** (`plugins/my_metric_plugin.py`):
```python
from analysis.plugin_system import MetricPlugin
from analysis.metric_classes import BaseMetric

class MyMetricPlugin(MetricPlugin):
    def get_plugin_info(self) -> Dict[str, Any]:
        return {
            "name": "my_metric",
            "version": "1.0.0",
            "description": "My custom metric",
            "author": "Your Name",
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
        class MyMetric(BaseMetric):
            def compute(self, audio_data, sample_rate, **kwargs):
                # Your metric computation here
                return {self.name: computed_value}
        
        return MyMetric
    
    def get_metric_config(self) -> Dict[str, Any]:
        return {
            "category": "custom",
            "weight": 1.0,
            "description": "My custom metric description"
        }
```

2. **Plugin is automatically loaded** when placed in the `plugins/` directory

### Creating an Analyzer Plugin

```python
from analysis.plugin_system import AnalyzerPlugin

class MyAnalyzerPlugin(AnalyzerPlugin):
    def get_plugin_info(self) -> Dict[str, Any]:
        return {
            "name": "my_analyzer",
            "version": "1.0.0",
            "description": "My custom analyzer",
            "author": "Your Name",
            "plugin_type": "analyzer"
        }
    
    def analyze(self, audio_data: Any, sample_rate: int, **kwargs) -> Dict[str, Any]:
        # Your analysis logic here
        return {"result": "analysis_complete"}
    
    def get_supported_formats(self) -> List[str]:
        return ["wav", "mp3"]
```

## Adding New Exercises

### Method 1: Template-Based (Recommended)

1. Create JSON template file
2. Load template in application
3. No code changes required

### Method 2: Custom Widget Class

1. **Create Custom Widget**:
```python
class HummingExerciseWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        # Custom UI setup
        pass
```

2. **Register Widget** (in `ModularUIManager`):
```python
ui_manager.register_custom_widget("humming", HummingExerciseWidget)
```

3. **Use in Template**:
```json
{
  "custom_widget_class": "humming",
  "properties": {
    "target_frequency": 220,
    "duration": 5.0
  }
}
```

## Adding New Metrics

### Method 1: Configuration-Based

1. **Add to Configuration** (`analysis/metrics_config.py`):
```python
"new_metric": MetricConfig(
    name="new_metric",
    category=MetricCategory.CUSTOM,
    weight=1.0,
    parameters={"param1": "value1"},
    description="Description of new metric"
)
```

2. **Create Metric Class** (`analysis/metric_classes.py`):
```python
class NewMetric(BaseMetric):
    def compute(self, audio_data, sample_rate, **kwargs):
        # Your metric computation
        return {self.name: computed_value}
```

3. **Register in Factory**:
```python
metric_classes = {
    # ... existing metrics ...
    "new_metric": NewMetric
}
```

### Method 2: Plugin-Based

1. Create metric plugin (see Plugin Architecture section)
2. Place in `plugins/` directory
3. Plugin is automatically loaded and available

## VOIAS Integration

The system is designed to easily integrate with different VOIAS versions.

### VOIAS Plugin Structure

```python
class VOIASPlugin:
    def __init__(self, version: str):
        self.version = version
    
    def get_plugin_info(self) -> Dict[str, Any]:
        return {
            "name": f"voias_{self.version}",
            "version": self.version,
            "description": f"VOIAS-{self.version} integration",
            "plugin_type": "analyzer"
        }
    
    def analyze(self, audio_data: Any, sample_rate: int, **kwargs) -> Dict[str, Any]:
        # VOIAS-specific analysis
        return voias_results
```

### Adding New VOIAS Version

1. **Create VOIAS Plugin**:
```python
class VOIAS3Plugin(VOIASPlugin):
    def __init__(self):
        super().__init__("3.0")
    
    def analyze(self, audio_data: Any, sample_rate: int, **kwargs) -> Dict[str, Any]:
        # VOIAS-3 specific implementation
        return self._voias3_analysis(audio_data, sample_rate)
```

2. **Register Plugin**:
```python
voias_manager = VOIASPluginManager(plugin_manager)
voias_manager.register_voias_plugin("3.0", VOIAS3Plugin())
```

3. **Use in Analysis**:
```python
results = voias_manager.execute_voias_analysis("3.0", audio_data, sample_rate)
```

## Data Migration

### Migration System

The migration system automatically handles data format changes:

```python
class SessionMigrator:
    def migrate_session(self, session_data: Dict[str, Any], 
                       target_version: str) -> SessionData:
        # Automatic migration through version chain
        pass
```

### Adding New Migration

1. **Add Migration Method**:
```python
def _migrate_2_0_to_2_1(self, data: Dict[str, Any]) -> Dict[str, Any]:
    """Migrate from version 2.0 to 2.1."""
    data['version'] = '2.1'
    
    # Migration logic here
    # - Add new fields with defaults
    # - Transform existing data
    # - Remove deprecated fields
    
    return data
```

2. **Register Migration**:
```python
self.migrators["2.0->2.1"] = self._migrate_2_0_to_2_1
```

3. **Update Version Enum**:
```python
class SessionVersion(Enum):
    V2_1 = "2.1"
    CURRENT = V2_1
```

### Migration Best Practices

- **Always test migrations** with real data
- **Provide clear error messages** for migration failures
- **Document breaking changes** in migration comments
- **Use version-specific migration functions**
- **Handle edge cases** and missing data gracefully

## Testing Guidelines

### Unit Tests

1. **Test Individual Components**:
```python
def test_metric_computation():
    metric = NewMetric("test_metric")
    result = metric.compute(test_audio, 44100)
    assert "test_metric" in result
```

2. **Test Plugin Loading**:
```python
def test_plugin_loading():
    manager = PluginManager()
    manager.load_plugin("plugins/test_plugin.py")
    assert "test_plugin" in manager.loaded_plugins
```

3. **Test Data Migration**:
```python
def test_data_migration():
    migrator = SessionMigrator()
    old_data = load_old_session_data()
    migrated = migrator.migrate_session(old_data, "2.0")
    assert migrated.version == "2.0"
```

### Integration Tests

1. **Test Full Workflow**:
```python
def test_exercise_workflow():
    # Create session
    # Add exercise
    # Record audio
    # Analyze
    # Export results
    pass
```

2. **Test UI Generation**:
```python
def test_ui_generation():
    generator = ExerciseTabGenerator()
    tab = generator.create_tab_from_template("glissando")
    assert tab is not None
```

### Test Data

- Use **synthetic test data** for unit tests
- Use **real session data** for integration tests
- Include **edge cases** and **error conditions**
- Test with **different data versions**

## Code Style and Conventions

### Python Code Style

- Follow **PEP 8** guidelines
- Use **type hints** for all function parameters and return values
- Use **docstrings** for all classes and functions
- Use **dataclasses** for data structures
- Use **enums** for constants

### Naming Conventions

- **Classes**: PascalCase (`ModularUIComponent`)
- **Functions/Methods**: snake_case (`create_tab_from_template`)
- **Constants**: UPPER_CASE (`DEFAULT_SAMPLE_RATE`)
- **Variables**: snake_case (`audio_data`)
- **Files**: snake_case (`modular_ui_system.py`)

### Documentation

- **Class docstrings**: Describe purpose and usage
- **Method docstrings**: Describe parameters, return values, and side effects
- **Inline comments**: Explain complex logic and non-obvious choices
- **README files**: Provide overview and quick start guides

### Error Handling

- Use **specific exception types** when possible
- Provide **clear error messages** with context
- **Log errors** appropriately
- **Handle edge cases** gracefully

### Performance Considerations

- Use **lazy loading** for expensive operations
- **Cache results** when appropriate
- **Clean up resources** properly
- **Monitor memory usage** in long-running applications

## Extension Points

### UI Extensions

- **Custom exercise templates** (JSON-based)
- **Custom UI components** (Python classes)
- **Custom visualization widgets** (PyQt5 widgets)
- **Custom export formats** (Plugin-based)

### Analysis Extensions

- **New metric types** (Plugin-based)
- **New analysis algorithms** (Plugin-based)
- **New visualization types** (Plugin-based)
- **New export formats** (Plugin-based)

### Data Extensions

- **New session fields** (Schema evolution)
- **New exercise types** (Template-based)
- **New analysis configurations** (Configuration-based)
- **New data formats** (Migration-based)

## Future Development

### Planned Features

1. **Real-time Analysis**: Streaming analysis capabilities
2. **Machine Learning**: ML-based voice classification
3. **Cloud Integration**: Cloud-based analysis and storage
4. **Mobile Support**: Mobile app for data collection
5. **API Integration**: REST API for external access

### Extension Guidelines

- **Maintain backward compatibility** when possible
- **Use versioning** for breaking changes
- **Provide migration paths** for data format changes
- **Document all changes** thoroughly
- **Test thoroughly** before release

## Troubleshooting

### Common Issues

1. **Plugin Loading Failures**:
   - Check plugin directory path
   - Verify plugin implements required interfaces
   - Check for import errors

2. **UI Generation Errors**:
   - Validate template JSON syntax
   - Check component type names
   - Verify required properties

3. **Data Migration Issues**:
   - Test with sample data from all versions
   - Check for missing required fields
   - Verify migration logic

4. **Memory Issues**:
   - Use memory-optimized analyzer
   - Clean up resources properly
   - Monitor memory usage

### Debug Tools

- **Plugin Manager**: List loaded plugins and their status
- **Memory Manager**: Monitor memory usage and cleanup
- **Session Manager**: Validate session data and migrations
- **UI Generator**: Test template loading and rendering

## Conclusion

This developer guide provides the foundation for extending the Voice Analysis Tool. The modular architecture, plugin system, and versioned data structures ensure that the tool can evolve with changing requirements while maintaining stability and compatibility.

For questions or contributions, please refer to the project documentation or contact the development team.
