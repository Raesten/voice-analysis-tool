"""
Base Wizard Step Class

Provides common functionality for all wizard steps including:
- Session data management
- Navigation controls
- Theme application
- Common UI patterns
"""

import sys
import os
from typing import Dict, Any, Optional

from PyQt5.QtWidgets import QWizardPage, QVBoxLayout, QHBoxLayout, QWidget, QSizePolicy, QScrollArea
from PyQt5.QtCore import Qt, pyqtSignal

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Import primitive components
from ..primitives import Header, Panel
from newui.theme_tokens import get_theme_tokens


class WizardStep(QWizardPage):
    """
    Base class for all wizard steps.
    
    Provides common functionality:
    - Session data management
    - Navigation controls
    - Theme integration
    - Common UI patterns
    """
    
    # Signals
    dataChanged = pyqtSignal(dict)  # step_data
    stepCompleted = pyqtSignal(str, dict)  # step_type, step_data
    
    def __init__(self, step_title: str, step_subtitle: str = "", parent=None):
        super().__init__(parent)
        
        # Set size policy to expand and fill available space
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        
        # Get design tokens
        self.tokens = get_theme_tokens()
        
        # Step properties
        self.step_title = step_title
        self.step_subtitle = step_subtitle
        self.step_data = {}
        self.session_data = {}
        
        # Initialize UI
        self.init_ui()
        self.setup_connections()
        
        # Emit initial completeChanged to ensure buttons work
        self.completeChanged.emit()
    
    def init_ui(self):
        """Initialize the step UI."""
        # Set page properties
        self.setTitle(self.step_title)
        self.setSubTitle(self.step_subtitle)
        
        # Create main layout
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(24, 24, 24, 24)  # Reduced from 32
        self.main_layout.setSpacing(16)  # Reduced from 24
        
        # Create scroll area for content
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setFrameShape(QScrollArea.NoFrame)
        
        # Create content area
        self.content_widget = QWidget()
        self.content_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self.content_widget.setMinimumWidth(900)
        
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(16)  # Reduced from 32 for compact layout
        
        # Set content widget in scroll area
        self.scroll_area.setWidget(self.content_widget)
        self.main_layout.addWidget(self.scroll_area)
        
        # Create step-specific content
        self.create_content()
    
    def create_content(self):
        """Create step-specific content. Override in subclasses."""
        pass
    
    def setup_connections(self):
        """Setup signal connections. Override in subclasses."""
        pass
    
    def set_session_data(self, data: dict):
        """Set session data for this step."""
        self.session_data = data.copy()
        self.load_step_data()
    
    def load_step_data(self):
        """Load step data from session. Override in subclasses."""
        pass
    
    def save_step_data(self):
        """Save step data to session. Override in subclasses."""
        pass
    
    def validate_step(self) -> bool:
        """Validate step data. Override in subclasses."""
        return True
    
    def isComplete(self) -> bool:
        """Check if step is complete."""
        return self.validate_step()
    
    def nextId(self) -> int:
        """Get next step ID. Override in subclasses."""
        return super().nextId()
    
    def cleanup(self):
        """Cleanup step resources. Override in subclasses."""
        pass
    
    def get_step_data(self) -> dict:
        """Get current step data."""
        return self.step_data.copy()
    
    def set_step_data(self, data: dict):
        """Set step data."""
        self.step_data.update(data)
        self.dataChanged.emit(self.step_data)
    
    def emit_step_completed(self, step_type: str, data: dict = None):
        """Emit step completed signal."""
        if data is None:
            data = self.step_data
        self.stepCompleted.emit(step_type, data)
    
    def create_header(self, title: str, subtitle: str = "", size: str = "medium") -> Header:
        """Create a header for the step."""
        header = Header(title, subtitle, size=size)
        self.content_layout.addWidget(header)
        return header
    
    def create_panel(self, title: str = "", content_widget: QWidget = None) -> Panel:
        """Create a panel for the step."""
        panel = Panel(title=title)
        if content_widget:
            panel.add_widget(content_widget)
        self.content_layout.addWidget(panel)
        return panel
    
    def add_spacer(self):
        """Add a spacer to push content to top."""
        self.content_layout.addStretch()
    
    def apply_theme(self):
        """Apply theme to the step."""
        # This will be handled by the main wizard
        pass
