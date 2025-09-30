"""
Button Components

Reusable button components with consistent styling and accessibility.
Includes PrimaryButton, SecondaryButton, and LinkButton variants.
"""

from PyQt5.QtWidgets import QPushButton, QSizePolicy
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QIcon, QColor
from typing import Optional, Union

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from newui.theme_tokens import get_theme_tokens
from styles.effects import apply_shadow, get_button_rounded_style


class BaseButton(QPushButton):
    """
    Base button class with common functionality.
    
    Features:
    - Consistent sizing using design tokens
    - Proper accessibility support
    - Icon support
    - Loading state support
    - Customizable styling
    
    Args:
        text (str): Button text
        icon (QIcon, optional): Button icon
        size (str): Button size ('small', 'medium', 'large')
        parent (QWidget, optional): Parent widget
    """
    
    # Signals
    button_clicked = pyqtSignal()  # Emitted when button is clicked
    
    def __init__(self, text: str = "", icon: Optional[QIcon] = None, 
                 size: str = "medium", parent=None):
        super().__init__(text, parent)
        
        # Store properties
        self._size = size
        self._icon = icon
        self._loading = False
        self._original_text = text
        
        # Get design tokens
        self.tokens = get_theme_tokens()
        
        # Set accessibility properties
        self.setAccessibleName(text or "Button")
        self.setAccessibleDescription("Click to activate")
        self.setFocusPolicy(Qt.TabFocus)
        
        # Initialize UI
        self.init_ui()
        
        # Connect signals
        self.clicked.connect(self.button_clicked.emit)
    
    def init_ui(self):
        """Initialize the button UI."""
        # Set icon if provided
        if self._icon:
            self.setIcon(self._icon)
        
        # Set size policy
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        
        # Apply sizing
        self.apply_sizing()
        
        # Apply base styling
        self.apply_base_styling()
    
    def apply_sizing(self):
        """Apply sizing based on the button size."""
        # Get size from design tokens
        height_key = f'height_{self._size[0]}'  # small -> height_s, medium -> height_m, large -> height_l
        if self._size == "small":
            height_key = "height_sm"
        elif self._size == "large":
            height_key = "height_lg"
        else:
            height_key = "height_md"
        
        min_height = 40 if self._size == "small" else 50 if self._size == "large" else 44
        min_width = 120
        
        # Set minimum size
        self.setMinimumSize(min_width, min_height)
        
        # Set font size based on button size
        if self._size == "small":
            font_size = 12  # small
        elif self._size == "large":
            font_size = 16  # large
        else:
            font_size = 14  # medium/base
        
        # Apply font
        font = QFont()
        font.setPointSize(font_size)
        font.setWeight(self.tokens.typography.font_weight_medium)
        self.setFont(font)
    
    def apply_base_styling(self):
        """Apply base styling (to be overridden by subclasses)."""
        # Base styling will be applied by subclasses
        pass
    
    def apply_button_shadow(self):
        """Apply soft shadow to the button."""
        # Apply very subtle shadow to buttons to avoid text blurriness
        apply_shadow(self, blur=4, x_offset=0, y_offset=1, color=QColor(0, 0, 0, 30))
    
    def set_loading(self, loading: bool, loading_text: str = "Loading..."):
        """
        Set the loading state of the button.
        
        Args:
            loading (bool): Whether the button is in loading state
            loading_text (str): Text to show while loading
        """
        if self._loading != loading:
            self._loading = loading
            
            if loading:
                self._original_text = self.text()
                self.setText(loading_text)
                self.setEnabled(False)
            else:
                self.setText(self._original_text)
                self.setEnabled(True)
    
    def set_size(self, size: str):
        """
        Set the button size and update styling.
        
        Args:
            size (str): Button size ('small', 'medium', 'large')
        """
        if self._size != size and size in ['small', 'medium', 'large']:
            self._size = size
            self.apply_sizing()
            self.apply_base_styling()
    
    def set_icon(self, icon: QIcon):
        """
        Set the button icon.
        
        Args:
            icon (QIcon): Icon to set
        """
        self._icon = icon
        super().setIcon(icon)
    
    def set_accessible_name(self, name: str):
        """
        Set the accessible name for screen readers.
        
        Args:
            name (str): Accessible name
        """
        super().setAccessibleName(name)
    
    def set_accessible_description(self, description: str):
        """
        Set the accessible description for screen readers.
        
        Args:
            description (str): Accessible description
        """
        super().setAccessibleDescription(description)
    
    @property
    def size(self) -> str:
        """Get the current button size."""
        return self._size
    
    @property
    def is_loading(self) -> bool:
        """Check if the button is in loading state."""
        return self._loading


class PrimaryButton(BaseButton):
    """
    Primary button with prominent styling.
    
    Used for the main action in a context (e.g., "Save", "Submit", "Continue").
    """
    
    def __init__(self, text: str = "", icon: Optional[QIcon] = None, 
                 size: str = "medium", parent=None):
        super().__init__(text, icon, size, parent)
        self.setObjectName("PrimaryButton")
        self.apply_styling()
    
    def apply_base_styling(self):
        """Apply primary button styling."""
        self.apply_styling()
    
    def apply_styling(self):
        """Apply primary button specific styling."""
        # Get padding based on size
        if self._size == "small":
            padding_v = self.tokens.spacing.space_1
            padding_h = self.tokens.spacing.space_4
        elif self._size == "large":
            padding_v = self.tokens.spacing.space_4
            padding_h = self.tokens.spacing.space_8
        else:
            padding_v = self.tokens.spacing.space_2
            padding_h = self.tokens.spacing.space_6
        
        style = f"""
            QPushButton#PrimaryButton {{
                background-color: transparent;
                color: {self.tokens.colors.primary};
                border: 1px solid {self.tokens.colors.primary};
                border-radius: 24px;
                padding: {padding_v}px {padding_h}px;
                font-weight: {self.tokens.typography.font_weight_medium};
                text-align: center;
            }}
            
            QPushButton#PrimaryButton:hover {{
                background-color: {self.tokens.colors.primary};
                color: white;
                border-color: {self.tokens.colors.primary};
            }}
            
            QPushButton#PrimaryButton:pressed {{
                background-color: {self.tokens.colors.primary_active};
                color: white;
                border-color: {self.tokens.colors.primary_active};
            }}
            
            QPushButton#PrimaryButton:focus {{
                outline: 2px solid {self.tokens.colors.focus_ring};
                outline-offset: 2px;
            }}
            
            QPushButton#PrimaryButton:disabled {{
                background-color: transparent;
                color: {self.tokens.colors.text_disabled};
                border-color: {self.tokens.colors.text_disabled};
                opacity: 0.5;
            }}
        """
        self.setStyleSheet(style)
        # Apply soft shadow
        self.apply_button_shadow()


class SecondaryButton(BaseButton):
    """
    Secondary button with outlined styling.
    
    Used for secondary actions (e.g., "Cancel", "Back", "Edit").
    """
    
    def __init__(self, text: str = "", icon: Optional[QIcon] = None, 
                 size: str = "medium", parent=None):
        super().__init__(text, icon, size, parent)
        self.setObjectName("SecondaryButton")
        self.apply_styling()
    
    def apply_base_styling(self):
        """Apply secondary button styling."""
        self.apply_styling()
    
    def apply_styling(self):
        """Apply secondary button specific styling."""
        # Get padding based on size
        if self._size == "small":
            padding_v = self.tokens.spacing.space_1
            padding_h = self.tokens.spacing.space_4
        elif self._size == "large":
            padding_v = self.tokens.spacing.space_4
            padding_h = self.tokens.spacing.space_8
        else:
            padding_v = self.tokens.spacing.space_2
            padding_h = self.tokens.spacing.space_6
        
        style = f"""
            QPushButton#SecondaryButton {{
                background-color: transparent;
                color: {self.tokens.colors.primary};
                border: 1px solid {self.tokens.colors.primary};
                border-radius: 24px;
                padding: {padding_v}px {padding_h}px;
                font-weight: {self.tokens.typography.font_weight_medium};
                text-align: center;
            }}
            
            QPushButton#SecondaryButton:hover {{
                background-color: {self.tokens.colors.primary};
                color: white;
                border-color: {self.tokens.colors.primary};
            }}
            
            QPushButton#SecondaryButton:pressed {{
                background-color: {self.tokens.colors.primary_active};
                color: white;
                border-color: {self.tokens.colors.primary_active};
            }}
            
            QPushButton#SecondaryButton:focus {{
                outline: 2px solid {self.tokens.colors.focus_ring};
                outline-offset: 2px;
            }}
            
            QPushButton#SecondaryButton:disabled {{
                background-color: transparent;
                color: {self.tokens.colors.text_disabled};
                border-color: {self.tokens.colors.text_disabled};
                opacity: 0.5;
            }}
        """
        self.setStyleSheet(style)
        # Apply soft shadow
        self.apply_button_shadow()


class LinkButton(BaseButton):
    """
    Link button with text-only styling.
    
    Used for tertiary actions that look like links (e.g., "Learn more", "Forgot password").
    """
    
    def __init__(self, text: str = "", icon: Optional[QIcon] = None, 
                 size: str = "medium", parent=None):
        super().__init__(text, icon, size, parent)
        self.setObjectName("LinkButton")
        self.apply_styling()
    
    def apply_base_styling(self):
        """Apply link button styling."""
        self.apply_styling()
    
    def apply_styling(self):
        """Apply link button specific styling."""
        # Apply ghost pill styling for demo mode button
        if self.objectName() == "demoModeButton":
            self.setStyleSheet("""
                QPushButton#demoModeButton {
                    background-color: transparent;
                    border: 1px solid palette(mid);
                    border-radius: 20px;
                    padding: 8px 16px;
                    color: palette(link);
                    text-decoration: none;
                }
                
                QPushButton#demoModeButton:hover {
                    background-color: palette(alternate-base);
                    border-color: palette(mid);
                    color: palette(link);
                }
                
                QPushButton#demoModeButton:pressed {
                    background-color: palette(midlight);
                    border-color: palette(mid);
                    color: palette(link);
                }
            """)
            return
        
        # Apply ghost pill styling for forgot password button
        if self.objectName() == "forgotPasswordButton":
            self.setStyleSheet("""
                QPushButton#forgotPasswordButton {
                    background-color: transparent;
                    border: 1px solid palette(mid);
                    border-radius: 20px;
                    padding: 8px 16px;
                    color: palette(link);
                    text-decoration: none;
                }
                
                QPushButton#forgotPasswordButton:hover {
                    background-color: palette(alternate-base);
                    border-color: palette(mid);
                    color: palette(link);
                }
                
                QPushButton#forgotPasswordButton:pressed {
                    background-color: palette(midlight);
                    border-color: palette(mid);
                    color: palette(link);
                }
            """)
            return
            
        # Get padding based on size
        if self._size == "small":
            padding_v = self.tokens.spacing.space_1
            padding_h = self.tokens.spacing.space_2
        elif self._size == "large":
            padding_v = self.tokens.spacing.space_2
            padding_h = self.tokens.spacing.space_4
        else:
            padding_v = self.tokens.spacing.space_1
            padding_h = self.tokens.spacing.space_2
        
        style = f"""
            QPushButton#LinkButton {{
                background-color: transparent;
                color: {self.tokens.colors.primary};
                border: 1px solid palette(mid);
                border-radius: 24px;
                padding: {padding_v}px {padding_h}px;
                font-weight: {self.tokens.typography.font_weight_medium};
                text-align: center;
                text-decoration: none;
            }}
            
            QPushButton#LinkButton:hover {{
                background-color: palette(alternate-base);
                color: {self.tokens.colors.primary};
                border-color: palette(mid);
            }}
            
            QPushButton#LinkButton:pressed {{
                background-color: palette(midlight);
                color: {self.tokens.colors.primary};
                border-color: palette(mid);
            }}
            
            QPushButton#LinkButton:focus {{
                outline: 2px solid {self.tokens.colors.focus_ring};
                outline-offset: 2px;
            }}
            
            QPushButton#LinkButton:disabled {{
                background-color: transparent;
                color: {self.tokens.colors.text_disabled};
                border-color: {self.tokens.colors.text_disabled};
                opacity: 0.5;
            }}
        """
        self.setStyleSheet(style)
        # Apply soft shadow
        self.apply_button_shadow()


class DangerButton(BaseButton):
    """
    Danger button with red styling for destructive actions.
    
    Used for destructive actions (e.g., "Delete", "Remove", "Clear").
    """
    
    def __init__(self, text: str = "", icon: Optional[QIcon] = None, 
                 size: str = "medium", parent=None):
        super().__init__(text, icon, size, parent)
        self.setObjectName("DangerButton")
        self.apply_styling()
    
    def apply_base_styling(self):
        """Apply danger button styling."""
        self.apply_styling()
    
    def apply_styling(self):
        """Apply danger button specific styling."""
        # Get padding based on size
        if self._size == "small":
            padding_v = self.tokens.spacing.space_1
            padding_h = self.tokens.spacing.space_4
        elif self._size == "large":
            padding_v = self.tokens.spacing.space_4
            padding_h = self.tokens.spacing.space_8
        else:
            padding_v = self.tokens.spacing.space_2
            padding_h = self.tokens.spacing.space_6
        
        style = f"""
            QPushButton#DangerButton {{
                background-color: transparent;
                color: {self.tokens.colors.danger};
                border: 1px solid {self.tokens.colors.danger};
                border-radius: 24px;
                padding: {padding_v}px {padding_h}px;
                font-weight: {self.tokens.typography.font_weight_medium};
                text-align: center;
            }}
            
            QPushButton#DangerButton:hover {{
                background-color: {self.tokens.colors.danger};
                color: white;
                border-color: {self.tokens.colors.danger};
            }}
            
            QPushButton#DangerButton:pressed {{
                background-color: {self.tokens.colors.danger_hover};
                color: white;
                border-color: {self.tokens.colors.danger_hover};
            }}
            
            QPushButton#DangerButton:focus {{
                outline: 2px solid {self.tokens.colors.focus_ring};
                outline-offset: 2px;
            }}
            
            QPushButton#DangerButton:disabled {{
                background-color: transparent;
                color: {self.tokens.colors.text_disabled};
                border-color: {self.tokens.colors.text_disabled};
                opacity: 0.5;
            }}
        """
        self.setStyleSheet(style)
        # Apply soft shadow
        self.apply_button_shadow()


class SuccessButton(BaseButton):
    """
    Success button with green styling for positive actions.
    
    Used for positive actions (e.g., "Confirm", "Approve", "Complete").
    """
    
    def __init__(self, text: str = "", icon: Optional[QIcon] = None, 
                 size: str = "medium", parent=None):
        super().__init__(text, icon, size, parent)
        self.setObjectName("SuccessButton")
        self.apply_styling()
    
    def apply_base_styling(self):
        """Apply success button styling."""
        self.apply_styling()
    
    def apply_styling(self):
        """Apply success button specific styling."""
        # Get padding based on size
        if self._size == "small":
            padding_v = self.tokens.spacing.space_1
            padding_h = self.tokens.spacing.space_4
        elif self._size == "large":
            padding_v = self.tokens.spacing.space_4
            padding_h = self.tokens.spacing.space_8
        else:
            padding_v = self.tokens.spacing.space_2
            padding_h = self.tokens.spacing.space_6
        
        style = f"""
            QPushButton#SuccessButton {{
                background-color: transparent;
                color: {self.tokens.colors.success};
                border: 1px solid {self.tokens.colors.success};
                border-radius: 24px;
                padding: {padding_v}px {padding_h}px;
                font-weight: {self.tokens.typography.font_weight_medium};
                text-align: center;
            }}
            
            QPushButton#SuccessButton:hover {{
                background-color: {self.tokens.colors.success};
                color: white;
                border-color: {self.tokens.colors.success};
            }}
            
            QPushButton#SuccessButton:pressed {{
                background-color: {self.tokens.colors.success_hover};
                color: white;
                border-color: {self.tokens.colors.success_hover};
            }}
            
            QPushButton#SuccessButton:focus {{
                outline: 2px solid {self.tokens.colors.focus_ring};
                outline-offset: 2px;
            }}
            
            QPushButton#SuccessButton:disabled {{
                background-color: transparent;
                color: {self.tokens.colors.text_disabled};
                border-color: {self.tokens.colors.text_disabled};
                opacity: 0.5;
            }}
        """
        self.setStyleSheet(style)
        # Apply soft shadow
        self.apply_button_shadow()
