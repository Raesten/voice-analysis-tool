# UI Switching Guide

This guide explains how to use the new UI switching functionality in the Voice Analysis Tool.

## 🎯 **Overview**

The Voice Analysis Tool now supports two UI modes:
- **Legacy UI** - The traditional tabbed interface
- **New UI** - Modern interface with authentication dialog and session wizard

You can switch between these modes using environment variables, configuration files, or the launcher script.

## 🚀 **Quick Start**

### **Using Environment Variables**

```bash
# Launch with Legacy UI
export NEW_UI=false
python main.py

# Launch with New UI
export NEW_UI=true
python main.py
```

### **Using the Launcher Script**

```bash
# Launch with auto-detection (uses config file)
python launch.py

# Launch with specific UI mode
python launch.py --ui legacy
python launch.py --ui new

# Switch UI mode
python launch.py --switch

# Show current configuration
python launch.py --config
```

### **Using Configuration File**

```python
from config import enable_new_ui, disable_new_ui, get_ui_mode

# Enable new UI
enable_new_ui()

# Disable new UI (use legacy)
disable_new_ui()

# Check current mode
print(f"Current UI mode: {get_ui_mode()}")
```

## 🔧 **Configuration System**

### **Configuration File**

The configuration is stored in `config.json`:

```json
{
  "ui": {
    "mode": "legacy",
    "theme": "light",
    "accessibility": {
      "high_contrast": false,
      "large_text": false,
      "screen_reader": false
    }
  },
  "features": {
    "new_ui_enabled": false,
    "session_wizard": true,
    "advanced_analysis": true,
    "export_functionality": true
  }
}
```

### **Configuration Methods**

```python
from config import get_config

config = get_config()

# Get UI mode
ui_mode = config.get_ui_mode()

# Check if new UI is enabled
is_new = config.is_new_ui_enabled()

# Enable/disable new UI
config.enable_new_ui()
config.disable_new_ui()

# Get specific settings
theme = config.get('ui.theme')
sample_rate = config.get('audio.sample_rate')
```

## 🎮 **UI Modes**

### **Legacy UI Mode**

**Features:**
- Traditional tabbed interface
- Direct access to all functionality
- Familiar workflow for existing users
- All legacy features available

**Usage:**
```bash
export NEW_UI=false
python main.py
```

**Components:**
- `ui.main_window.MainWindow` - Main application window
- All existing UI components
- Traditional session management

### **New UI Mode**

**Features:**
- Modern authentication dialog
- Guided session wizard
- Enhanced accessibility
- Improved user experience
- Legacy functionality via "More..." menu

**Usage:**
```bash
export NEW_UI=true
python main.py
```

**Components:**
- `newui.auth_dialog.AuthDialog` - Modern authentication
- `newui.session_wizard.SessionWizard` - Guided workflow
- `newui.primitives.*` - Modern UI components
- `ui.theme_loader` - Theme system

## 🔄 **Switching Between Modes**

### **Runtime Switching**

In the New UI, you can switch to Legacy UI using the menu:

1. Click **More...** in the menu bar
2. Select **Switch to Legacy UI**
3. Confirm the switch

This will:
- Close the New UI window
- Open the Legacy UI window
- Preserve your session data

### **Configuration Switching**

```python
from config import switch_ui_mode

# Switch between modes
switch_ui_mode()
```

### **Environment Variable Switching**

```bash
# Switch to new UI
export NEW_UI=true
python main.py

# Switch to legacy UI
export NEW_UI=false
python main.py
```

## 🧪 **Testing UI Switching**

### **Run Tests**

```bash
# Test UI switching functionality
python test_ui_switching.py

# Test specific UI mode
python launch.py --ui new
python launch.py --ui legacy
```

### **Test Components**

```python
# Test configuration
from config import get_config
config = get_config()
print(f"UI Mode: {config.get_ui_mode()}")

# Test environment detection
import os
os.environ['NEW_UI'] = 'true'
from main import NEW_UI_ENABLED
print(f"New UI Enabled: {NEW_UI_ENABLED}")
```

## 📊 **UI Mode Comparison**

| Feature | Legacy UI | New UI |
|---------|-----------|--------|
| **Interface** | Tabbed | Wizard-based |
| **Authentication** | Built-in | Modern dialog |
| **Session Flow** | Manual | Guided |
| **Accessibility** | Basic | Enhanced |
| **Theme Support** | Limited | Full |
| **User Experience** | Familiar | Modern |
| **Learning Curve** | None | Minimal |

## 🎯 **Use Cases**

### **When to Use Legacy UI**

- **Existing Users** - Familiar with current workflow
- **Power Users** - Need direct access to all features
- **Troubleshooting** - When new UI has issues
- **Development** - Testing legacy functionality

### **When to Use New UI**

- **New Users** - Easier to learn and use
- **Clinical Workflow** - Guided session process
- **Accessibility** - Better screen reader support
- **Modern Experience** - Contemporary interface design

## 🔧 **Troubleshooting**

### **Common Issues**

**1. UI Not Switching**
```bash
# Check environment variable
echo $NEW_UI

# Check configuration
python launch.py --config

# Reset configuration
python -c "from config import get_config; get_config().reset_to_defaults()"
```

**2. Import Errors**
```bash
# Check if new UI components exist
ls newui/
ls newui/primitives/
ls newui/session_wizard/

# Test imports
python -c "from newui.auth_dialog import AuthDialog; print('OK')"
```

**3. Theme Issues**
```bash
# Check theme files
ls ui/theme*
ls ui/design_tokens.py

# Test theme loading
python -c "from ui.theme_loader import apply_theme_to_app; print('OK')"
```

### **Debug Mode**

```bash
# Enable debug output
export DEBUG=1
python main.py

# Test with verbose output
python launch.py --ui new --verbose
```

## 📚 **API Reference**

### **Configuration API**

```python
from config import get_config

config = get_config()

# UI Mode
config.get_ui_mode()                    # 'legacy' or 'new'
config.is_new_ui_enabled()             # True or False
config.enable_new_ui()                 # Enable new UI
config.disable_new_ui()                # Disable new UI

# Settings
config.get('ui.theme')                 # Get theme
config.set('ui.theme', 'dark')         # Set theme
config.get('audio.sample_rate')        # Get audio setting
config.set('audio.sample_rate', 48000) # Set audio setting

# Configuration management
config.save_config()                   # Save to file
config.reset_to_defaults()             # Reset to defaults
config.export_config('backup.json')    # Export config
config.import_config('backup.json')    # Import config
```

### **Launcher API**

```bash
# Basic usage
python launch.py                       # Auto-detect UI mode
python launch.py --ui legacy          # Force legacy UI
python launch.py --ui new             # Force new UI

# Configuration
python launch.py --config             # Show configuration
python launch.py --switch             # Switch UI mode
python launch.py --enable-new         # Enable new UI
python launch.py --disable-new        # Disable new UI
```

### **Main Application API**

```python
# Environment variable detection
import os
os.environ['NEW_UI'] = 'true'         # Enable new UI
os.environ['NEW_UI'] = 'false'        # Enable legacy UI

# Import based on mode
from main import NEW_UI_ENABLED        # Check current mode
from main import NewUIMainWindow       # New UI window
from main import MainWindow            # Legacy UI window
```

## 🎉 **Best Practices**

### **Development**

1. **Test Both Modes** - Always test in both UI modes
2. **Use Configuration** - Prefer config file over environment variables
3. **Handle Errors** - Gracefully handle missing components
4. **Document Changes** - Update documentation when adding features

### **Deployment**

1. **Default Mode** - Set appropriate default UI mode
2. **User Choice** - Allow users to choose their preferred mode
3. **Migration Path** - Provide clear migration from legacy to new UI
4. **Rollback Plan** - Always have a rollback plan

### **User Experience**

1. **Consistent Behavior** - Maintain consistent behavior across modes
2. **Data Compatibility** - Ensure data works in both modes
3. **Feature Parity** - Keep feature parity between modes
4. **Clear Communication** - Clearly communicate which mode is active

---

## ✅ **Summary**

The UI switching system provides:

- **Flexible Deployment** - Choose UI mode based on user needs
- **Easy Migration** - Gradual transition from legacy to new UI
- **User Choice** - Users can choose their preferred interface
- **Development Support** - Easy testing and development in both modes
- **Configuration Management** - Centralized configuration system
- **Troubleshooting Tools** - Comprehensive debugging and testing tools

**Quick Commands:**
```bash
# Launch with new UI
python launch.py --ui new

# Launch with legacy UI
python launch.py --ui legacy

# Switch UI mode
python launch.py --switch

# Show configuration
python launch.py --config
```

---

*This UI switching system ensures a smooth transition between legacy and new UI modes while maintaining full functionality.*
