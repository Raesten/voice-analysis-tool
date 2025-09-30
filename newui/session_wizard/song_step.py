"""
Song Exercise Step

Fourth step of the session wizard for the song voice exercise.
Focuses on musical expression, phrasing, and emotional delivery.
"""

import sys
import os
from typing import Dict, Any, Optional

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QTextEdit, QSpinBox, QCheckBox, QGroupBox,
                             QSlider, QProgressBar, QComboBox, QLineEdit, QSizePolicy)
from PyQt5.QtCore import Qt, QTimer, QSettings

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Import primitive components
from ..primitives import Panel, Card, SimpleFormGroup
from ..primitives.microphone_settings_button import MicrophoneSettingsButton
from .exercise_step import ExerciseStep
from widgets.collapsible_section import CollapsibleSection
from core.audio.global_microphone_manager import get_global_microphone_manager


class SongStep(ExerciseStep):
    """
    Song exercise step.
    
    Provides:
    - Song-specific instructions
    - Recording controls for musical performance
    - Analysis of musical expression and phrasing
    - Clinician rating sliders for song performance
    """
    
    def __init__(self, parent=None):
        super().__init__(
            "Song Exercise",
            "Record and analyze song performance exercises",
            "song",
            parent
        )
        
        # Initialize global microphone manager and audio monitoring
        self.global_mic_manager = get_global_microphone_manager()
        self.audio_monitor = None
        self.monitor_timer = QTimer()
        self.monitor_timer.timeout.connect(self._update_audio_level)
        self.is_monitoring = False
        self.audio_level = 0.0
        
        # Set size policy to expand and fill available space
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
    
    def load_settings(self):
        """Load settings from QSettings."""
        settings = QSettings()
        return settings.value("ui/song/instructions_open", False, type=bool)
    
    def save_settings(self, is_open: bool):
        """Save settings to QSettings."""
        settings = QSettings()
        settings.setValue("ui/song/instructions_open", is_open)
    
    def create_exercise_header(self):
        """Create song-specific header."""
        
        # Create instructions content widget
        instructions_content = QWidget()
        instructions_content.setObjectName("instructionsContent")
        instructions_content_layout = QVBoxLayout(instructions_content)
        instructions_content_layout.setContentsMargins(0, 0, 0, 0)
        instructions_content_layout.setSpacing(8)
        
        # Numbered steps as QLabels
        steps = [
            "Choose a song that you know well and enjoy singing",
            "Take a moment to prepare and get into character", 
            "Sing the song with full expression and emotion",
            "Focus on clear diction and pronunciation",
            "Maintain good breath support throughout",
            "Express the emotional content of the song",
            "Use appropriate dynamics and phrasing"
        ]
        
        for i, step in enumerate(steps, 1):
            step_label = QLabel(f"{i}. {step}")
            step_label.setWordWrap(True)
            step_label.setObjectName(f"StepLabel{i}")
            instructions_content_layout.addWidget(step_label)
        
        # Add focus areas
        focus_label = QLabel("Focus on: Musical expression, emotional delivery, diction, phrasing, dynamics")
        focus_label.setWordWrap(True)
        focus_label.setStyleSheet("font-weight: bold; color: #666; margin-top: 8px;")
        focus_label.setObjectName("FocusLabel")
        instructions_content_layout.addWidget(focus_label)
        
        # Add tips section
        tips_label = QLabel("Tips: Choose a song that showcases your vocal range and allows for emotional expression. Focus on storytelling through your voice.")
        tips_label.setWordWrap(True)
        tips_label.setStyleSheet("font-style: italic; color: #888; margin-top: 4px;")
        tips_label.setObjectName("TipsLabel")
        instructions_content_layout.addWidget(tips_label)
        
        # Load saved state for instructions
        instructions_open = self.load_settings()
        
        # Create collapsible section for instructions
        self.instructions_section = CollapsibleSection(
            "Song exercise instructions", 
            start_open=instructions_open
        )
        self.instructions_section.setContent(instructions_content)
        self.instructions_section.setObjectName("songInstructions")
        
        # Load QSS styling
        qss_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "styles", "collapsible.qss")
        self.instructions_section.load_qss_styling(qss_path)
        
        # Connect toggled signal to save settings
        self.instructions_section.toggled.connect(self.save_settings)
        
        # Add instructions section with proper margins
        instructions_container = QWidget()
        instructions_container_layout = QVBoxLayout(instructions_container)
        instructions_container_layout.setContentsMargins(24, 0, 24, 0)
        instructions_container_layout.setSpacing(16)
        instructions_container_layout.addWidget(self.instructions_section)
        
        self.content_layout.addWidget(instructions_container)
        
        # Exercise parameters
        params_group = QGroupBox("Exercise Parameters")
        params_layout = QVBoxLayout(params_group)
        
        # Song selection
        song_layout = QHBoxLayout()
        song_layout.addWidget(QLabel("Song:"))
        self.song_input = QLineEdit()
        self.song_input.setPlaceholderText("Enter song title or choose from list")
        self.song_input.setObjectName("SongInput")
        song_layout.addWidget(self.song_input)
        
        self.song_combo = QComboBox()
        self.song_combo.addItems([
            "Choose from list",
            "Amazing Grace",
            "Somewhere Over the Rainbow",
            "You Are My Sunshine",
            "This Little Light of Mine",
            "Lean on Me",
            "What a Wonderful World",
            "Stand by Me",
            "Other (specify above)"
        ])
        self.song_combo.setObjectName("SongCombo")
        song_layout.addWidget(self.song_combo)
        params_layout.addLayout(song_layout)
        
        # Song length, key, and tempo parameters removed - simplified interface
        
        # Add parameters with proper margins
        params_container = QWidget()
        params_container_layout = QVBoxLayout(params_container)
        params_container_layout.setContentsMargins(24, 0, 24, 0)
        params_container_layout.setSpacing(16)
        params_container_layout.addWidget(params_group)
        
        self.content_layout.addWidget(params_container)
    
    def create_exercise_content(self):
        """Create song-specific content."""
        # Real-time feedback panel
        feedback_panel = Panel("Real-time Feedback")
        feedback_layout = QVBoxLayout()
        
        # Musical expression display
        expression_group = QGroupBox("Musical Expression")
        expression_layout = QVBoxLayout(expression_group)
        
        # Dynamics
        self.dynamics_bar = QProgressBar()
        self.dynamics_bar.setRange(0, 100)
        self.dynamics_bar.setValue(0)
        self.dynamics_bar.setObjectName("DynamicsBar")
        expression_layout.addWidget(self.dynamics_bar)
        
        self.dynamics_label = QLabel("Dynamics: --")
        self.dynamics_label.setAlignment(Qt.AlignCenter)
        self.dynamics_label.setObjectName("DynamicsLabel")
        expression_layout.addWidget(self.dynamics_label)
        
        # Phrasing
        self.phrasing_bar = QProgressBar()
        self.phrasing_bar.setRange(0, 100)
        self.phrasing_bar.setValue(0)
        self.phrasing_bar.setObjectName("PhrasingBar")
        expression_layout.addWidget(self.phrasing_bar)
        
        self.phrasing_label = QLabel("Phrasing: --")
        self.phrasing_label.setAlignment(Qt.AlignCenter)
        self.phrasing_label.setObjectName("PhrasingLabel")
        expression_layout.addWidget(self.phrasing_label)
        
        feedback_layout.addWidget(expression_group)
        
        # Diction indicator
        diction_group = QGroupBox("Diction & Clarity")
        diction_layout = QVBoxLayout(diction_group)
        
        self.diction_bar = QProgressBar()
        self.diction_bar.setRange(0, 100)
        self.diction_bar.setValue(0)
        self.diction_bar.setObjectName("DictionBar")
        diction_layout.addWidget(self.diction_bar)
        
        self.diction_label = QLabel("Diction: --")
        self.diction_label.setAlignment(Qt.AlignCenter)
        self.diction_label.setObjectName("DictionLabel")
        diction_layout.addWidget(self.diction_label)
        
        feedback_layout.addWidget(diction_group)
        
        # Emotional expression
        emotion_group = QGroupBox("Emotional Expression")
        emotion_layout = QVBoxLayout(emotion_group)
        
        self.emotion_bar = QProgressBar()
        self.emotion_bar.setRange(0, 100)
        self.emotion_bar.setValue(0)
        self.emotion_bar.setObjectName("EmotionBar")
        emotion_layout.addWidget(self.emotion_bar)
        
        self.emotion_label = QLabel("Emotional Expression: --")
        self.emotion_label.setAlignment(Qt.AlignCenter)
        self.emotion_label.setObjectName("EmotionLabel")
        emotion_layout.addWidget(self.emotion_label)
        
        feedback_layout.addWidget(emotion_group)
        
        feedback_panel.add_layout(feedback_layout)
        self.content_layout.addWidget(feedback_panel)
    
    def setup_connections(self):
        """Setup song-specific connections."""
        super().setup_connections()
        
        # Connect parameter changes
        self.song_input.textChanged.connect(self.update_exercise_parameters)
        self.song_combo.currentTextChanged.connect(self.update_exercise_parameters)
    
    def update_exercise_parameters(self):
        """Update exercise parameters."""
        self.exercise_parameters = {
            'song_title': self.song_input.text() or self.song_combo.currentText()
        }
        self.update_step_data()
    
    def analyze_audio(self):
        """Analyze song audio with specific metrics."""
        if self.audio_data is None:
            return
        
        # Call parent analysis first
        super().analyze_audio()
        
        # Add song-specific analysis
        QTimer.singleShot(1500, self.complete_song_analysis)
    
    def complete_song_analysis(self):
        """Complete song-specific analysis."""
        if self.audio_data is None:
            return
        
        # Simulate song analysis
        duration = len(self.audio_data) / 44100
        
        # Calculate song-specific metrics
        musical_expression = self.calculate_musical_expression()
        diction_clarity = self.calculate_diction_clarity()
        emotional_expression = self.calculate_emotional_expression()
        phrasing_quality = self.calculate_phrasing_quality()
        
        # Update analysis results
        self.analysis_results.update({
            'musical_expression_score': musical_expression,
            'diction_clarity_score': diction_clarity,
            'emotional_expression_score': emotional_expression,
            'phrasing_quality_score': phrasing_quality,
            'song_performance_quality': self.assess_song_performance_quality(
                musical_expression, diction_clarity, emotional_expression, phrasing_quality
            )
        })
        
        # Update analysis display
        self.update_song_analysis_display()
        
        # Update step data
        self.update_step_data()
    
    def calculate_musical_expression(self) -> float:
        """Calculate musical expression score (0-100)."""
        # Simulate musical expression calculation
        import random
        return random.uniform(60, 90)  # 60-90%
    
    def calculate_diction_clarity(self) -> float:
        """Calculate diction clarity score (0-100)."""
        # Simulate diction clarity calculation
        import random
        return random.uniform(55, 85)  # 55-85%
    
    def calculate_emotional_expression(self) -> float:
        """Calculate emotional expression score (0-100)."""
        # Simulate emotional expression calculation
        import random
        return random.uniform(50, 80)  # 50-80%
    
    def calculate_phrasing_quality(self) -> float:
        """Calculate phrasing quality score (0-100)."""
        # Simulate phrasing quality calculation
        import random
        return random.uniform(65, 90)  # 65-90%
    
    def assess_song_performance_quality(self, musical_expression: float, diction_clarity: float, 
                                      emotional_expression: float, phrasing_quality: float) -> str:
        """Assess overall song performance quality."""
        avg_score = (musical_expression + diction_clarity + emotional_expression + phrasing_quality) / 4
        
        if avg_score >= 80:
            return "Excellent"
        elif avg_score >= 70:
            return "Good"
        elif avg_score >= 60:
            return "Fair"
        else:
            return "Needs Improvement"
    
    def update_song_analysis_display(self):
        """Update analysis display with song-specific results."""
        if not self.analysis_results:
            return
        
        # Get basic analysis
        duration = self.analysis_results.get('duration', 0)
        rms_level = self.analysis_results.get('rms_level', 0)
        peak_level = self.analysis_results.get('peak_level', 0)
        
        # Get song-specific analysis
        musical_expression = self.analysis_results.get('musical_expression_score', 0)
        diction_clarity = self.analysis_results.get('diction_clarity_score', 0)
        emotional_expression = self.analysis_results.get('emotional_expression_score', 0)
        phrasing_quality = self.analysis_results.get('phrasing_quality_score', 0)
        quality = self.analysis_results.get('song_performance_quality', 'Unknown')
        
        # Get exercise parameters
        song_title = self.exercise_parameters.get('song_title', 'Unknown Song')
        
        analysis_text = f"""Song Performance Analysis Results:

BASIC METRICS:
Duration: {duration:.2f} seconds
RMS Level: {rms_level:.3f}
Peak Level: {peak_level:.3f}

PERFORMANCE METRICS:
Musical Expression: {musical_expression:.1f}%
Diction Clarity: {diction_clarity:.1f}%
Emotional Expression: {emotional_expression:.1f}%
Phrasing Quality: {phrasing_quality:.1f}%
Overall Quality: {quality}

EXERCISE DETAILS:
Song: {song_title}

ASSESSMENT:
- Musical Expression: {'✓' if musical_expression >= 75 else '✗'} {'Good' if musical_expression >= 75 else 'Needs work'}
- Diction Clarity: {'✓' if diction_clarity >= 70 else '✗'} {'Good' if diction_clarity >= 70 else 'Needs work'}
- Emotional Expression: {'✓' if emotional_expression >= 65 else '✗'} {'Good' if emotional_expression >= 65 else 'Needs work'}
- Phrasing Quality: {'✓' if phrasing_quality >= 75 else '✗'} {'Good' if phrasing_quality >= 75 else 'Needs work'}"""
        
        self.analysis_display.setPlainText(analysis_text)
        self.analysis_status.setText("Song performance analysis complete")
        self.analysis_status.setStyleSheet("color: #44ff44; font-weight: bold;")
    
    def load_step_data(self):
        """Load song step data from session."""
        super().load_step_data()
        
        # Load exercise parameters
        if 'exercises' in self.session_data and 'song' in self.session_data['exercises']:
            data = self.session_data['exercises']['song']
            
            if 'exercise_parameters' in data:
                params = data['exercise_parameters']
                
                # Set song title
                song_title = params.get('song_title', '')
                if song_title:
                    self.song_input.setText(song_title)
                    # Try to find in combo box
                    index = self.song_combo.findText(song_title)
                    if index >= 0:
                        self.song_combo.setCurrentIndex(index)
                
                # Other parameters removed - only song title remains
    
    def validate_step(self) -> bool:
        """Validate song step completion."""
        # Check if recording and analysis are complete
        if not super().validate_step():
            return False
        
        # Check if song-specific analysis is complete
        return hasattr(self, 'analysis_results') and 'song_performance_quality' in self.analysis_results
    
    def isComplete(self) -> bool:
        """Check if the page is complete and ready to proceed."""
        # Allow proceeding without completing the exercise
        return True
    
    def validatePage(self) -> bool:
        """Validate the page data."""
        # Allow proceeding without completing the exercise
        return True
    
    def start_audio_monitoring(self):
        """Start real audio monitoring for level meter."""
        try:
            import sounddevice as sd
            import numpy as np
            
            self.is_monitoring = True
            self.audio_level = 0.0
            
            def audio_callback(indata, frames, time, status):
                if status:
                    print(f"Song audio callback status: {status}")
                if self.is_monitoring:
                    # Calculate RMS level
                    rms = np.sqrt(np.mean(indata**2))
                    self.audio_level = float(rms)
            
            # Start audio stream
            self.audio_monitor = sd.InputStream(
                samplerate=44100,
                channels=1,
                dtype=np.float32,
                callback=audio_callback,
                blocksize=512
            )
            self.audio_monitor.start()
            
            # Start timer to update UI
            self.monitor_timer.start(50)  # Update every 50ms
            
            print("Song step audio monitoring started")
            
        except Exception as e:
            print(f"Failed to start song step audio monitoring: {e}")
            self.is_monitoring = False
    
    def stop_audio_monitoring(self):
        """Stop audio monitoring."""
        self.is_monitoring = False
        
        if self.audio_monitor:
            self.audio_monitor.stop()
            self.audio_monitor.close()
            self.audio_monitor = None
            
        self.monitor_timer.stop()
        print("Song step audio monitoring stopped")
    
    def _update_audio_level(self):
        """Update the audio level meter with real audio data."""
        if self.is_monitoring and hasattr(self, 'audio_level'):
            # Apply gain from global manager
            gain = self.global_mic_manager.get_gain()
            effective_gain = gain if gain > 0 else 1.0
            
            # Apply gain and increase sensitivity
            adjusted_level = min(1.0, self.audio_level * effective_gain * 10)
            
            # Update level meter
            if hasattr(self, 'level_meter'):
                self.level_meter.update_level(adjusted_level)
    
    def showEvent(self, event):
        """Handle show event - start audio monitoring."""
        super().showEvent(event)
        self.start_audio_monitoring()
    
    def hideEvent(self, event):
        """Handle hide event - stop audio monitoring."""
        super().hideEvent(event)
        self.stop_audio_monitoring()
    
    def nextId(self) -> int:
        """Get next step ID."""
        return 4  # Improvisation step
