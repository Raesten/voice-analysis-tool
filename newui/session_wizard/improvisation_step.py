"""
Improvisation Exercise Step

Fifth step of the session wizard for the improvisation voice exercise.
Focuses on creativity, spontaneity, and vocal flexibility.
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


class ImprovisationStep(ExerciseStep):
    """
    Improvisation exercise step.
    
    Provides:
    - Improvisation-specific instructions
    - Recording controls for creative vocal exercises
    - Analysis of creativity and vocal flexibility
    - Clinician rating sliders for improvisation quality
    """
    
    def __init__(self, parent=None):
        super().__init__(
            "Improvisation Exercise",
            "Record and analyze creative improvisation exercises",
            "improvisation",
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
        return settings.value("ui/improvisation/instructions_open", False, type=bool)
    
    def save_settings(self, is_open: bool):
        """Save settings to QSettings."""
        settings = QSettings()
        settings.setValue("ui/improvisation/instructions_open", is_open)
    
    def create_exercise_header(self):
        """Create improvisation-specific header."""
        
        # Create instructions content widget
        instructions_content = QWidget()
        instructions_content.setObjectName("instructionsContent")
        instructions_content_layout = QVBoxLayout(instructions_content)
        instructions_content_layout.setContentsMargins(0, 0, 0, 0)
        instructions_content_layout.setSpacing(8)
        
        # Numbered steps as QLabels
        steps = [
            "Take a moment to center yourself and get into a creative mindset",
            "Choose a starting note or let your voice find its natural pitch", 
            "Begin improvising freely - there are no wrong notes",
            "Explore different vocal sounds, pitches, and rhythms",
            "Let your voice express whatever comes to mind",
            "Don't worry about being \"musical\" - focus on expression",
            "Use your voice as an instrument of creativity"
        ]
        
        for i, step in enumerate(steps, 1):
            step_label = QLabel(f"{i}. {step}")
            step_label.setWordWrap(True)
            step_label.setObjectName(f"StepLabel{i}")
            instructions_content_layout.addWidget(step_label)
        
        # Add focus areas
        focus_label = QLabel("Focus on: Creativity, spontaneity, vocal exploration, emotional expression, freedom")
        focus_label.setWordWrap(True)
        focus_label.setStyleSheet("font-weight: bold; color: #666; margin-top: 8px;")
        focus_label.setObjectName("FocusLabel")
        instructions_content_layout.addWidget(focus_label)
        
        # Add tips section
        tips_label = QLabel("Tips: There are no wrong notes in improvisation. Trust your instincts and let your voice explore freely. The goal is creative expression, not perfection.")
        tips_label.setWordWrap(True)
        tips_label.setStyleSheet("font-style: italic; color: #888; margin-top: 4px;")
        tips_label.setObjectName("TipsLabel")
        instructions_content_layout.addWidget(tips_label)
        
        # Load saved state for instructions
        instructions_open = self.load_settings()
        
        # Create collapsible section for instructions
        self.instructions_section = CollapsibleSection(
            "Improvisation exercise instructions", 
            start_open=instructions_open
        )
        self.instructions_section.setContent(instructions_content)
        self.instructions_section.setObjectName("improvisationInstructions")
        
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
        
        # Improvisation style
        style_layout = QHBoxLayout()
        style_layout.addWidget(QLabel("Style:"))
        self.style_combo = QComboBox()
        self.style_combo.addItems([
            "Free improvisation",
            "Melodic exploration",
            "Rhythmic patterns",
            "Vocal sounds only",
            "Emotional expression",
            "Storytelling through voice"
        ])
        self.style_combo.setObjectName("StyleCombo")
        style_layout.addWidget(self.style_combo)
        style_layout.addStretch()
        params_layout.addLayout(style_layout)
        
        # Duration
        duration_layout = QHBoxLayout()
        duration_layout.addWidget(QLabel("Duration:"))
        self.duration_spinbox = QSpinBox()
        self.duration_spinbox.setRange(30, 300)
        self.duration_spinbox.setValue(120)
        self.duration_spinbox.setSuffix(" seconds")
        self.duration_spinbox.setObjectName("DurationSpinbox")
        duration_layout.addWidget(self.duration_spinbox)
        duration_layout.addStretch()
        params_layout.addLayout(duration_layout)
        
        # Starting note
        note_layout = QHBoxLayout()
        note_layout.addWidget(QLabel("Starting Note:"))
        self.starting_note_combo = QComboBox()
        self.starting_note_combo.addItems([
            "Let voice find natural pitch",
            "C3 (Low C)",
            "D3", "E3", "F3", "G3", "A3", "B3",
            "C4 (Middle C)", "D4", "E4", "F4", "G4", "A4", "B4",
            "C5 (High C)"
        ])
        self.starting_note_combo.setObjectName("StartingNoteCombo")
        note_layout.addWidget(self.starting_note_combo)
        note_layout.addStretch()
        params_layout.addLayout(note_layout)
        
        # Creativity prompts
        prompt_layout = QHBoxLayout()
        prompt_layout.addWidget(QLabel("Creativity Prompt:"))
        self.prompt_combo = QComboBox()
        self.prompt_combo.addItems([
            "No specific prompt",
            "Express joy and happiness",
            "Show sadness or melancholy",
            "Create a story with your voice",
            "Imitate nature sounds",
            "Express anger or frustration",
            "Show love and tenderness",
            "Create a conversation between voices"
        ])
        self.prompt_combo.setObjectName("PromptCombo")
        prompt_layout.addWidget(self.prompt_combo)
        prompt_layout.addStretch()
        params_layout.addLayout(prompt_layout)
        
        # Add parameters with proper margins
        params_container = QWidget()
        params_container_layout = QVBoxLayout(params_container)
        params_container_layout.setContentsMargins(24, 0, 24, 0)
        params_container_layout.setSpacing(16)
        params_container_layout.addWidget(params_group)
        
        self.content_layout.addWidget(params_container)
    
    def create_exercise_content(self):
        """Create improvisation-specific content."""
        # Create Creativity Indicators collapsible section (includes all creative feedback)
        creativity_content = QWidget()
        creativity_content.setObjectName("creativityContent")
        creativity_content.setStyleSheet("background-color: transparent;")
        
        creativity_layout = QVBoxLayout(creativity_content)
        creativity_layout.setContentsMargins(8, 8, 8, 8)
        creativity_layout.setSpacing(12)
        
        # Pitch variety group
        pitch_group = QGroupBox("Pitch Variety")
        pitch_layout = QVBoxLayout(pitch_group)
        
        self.pitch_variety_bar = QProgressBar()
        self.pitch_variety_bar.setRange(0, 100)
        self.pitch_variety_bar.setValue(0)
        self.pitch_variety_bar.setObjectName("PitchVarietyBar")
        pitch_layout.addWidget(self.pitch_variety_bar)
        
        self.pitch_variety_label = QLabel("Pitch Variety: --")
        self.pitch_variety_label.setAlignment(Qt.AlignCenter)
        self.pitch_variety_label.setObjectName("PitchVarietyLabel")
        pitch_layout.addWidget(self.pitch_variety_label)
        
        creativity_layout.addWidget(pitch_group)
        
        # Rhythmic variety group
        rhythm_group = QGroupBox("Rhythmic Variety")
        rhythm_layout = QVBoxLayout(rhythm_group)
        
        self.rhythmic_variety_bar = QProgressBar()
        self.rhythmic_variety_bar.setRange(0, 100)
        self.rhythmic_variety_bar.setValue(0)
        self.rhythmic_variety_bar.setObjectName("RhythmicVarietyBar")
        rhythm_layout.addWidget(self.rhythmic_variety_bar)
        
        self.rhythmic_variety_label = QLabel("Rhythmic Variety: --")
        self.rhythmic_variety_label.setAlignment(Qt.AlignCenter)
        self.rhythmic_variety_label.setObjectName("RhythmicVarietyLabel")
        rhythm_layout.addWidget(self.rhythmic_variety_label)
        
        creativity_layout.addWidget(rhythm_group)
        
        # Vocal flexibility group
        flexibility_group = QGroupBox("Vocal Flexibility")
        flexibility_layout = QVBoxLayout(flexibility_group)
        
        self.vocal_flexibility_bar = QProgressBar()
        self.vocal_flexibility_bar.setRange(0, 100)
        self.vocal_flexibility_bar.setValue(0)
        self.vocal_flexibility_bar.setObjectName("VocalFlexibilityBar")
        flexibility_layout.addWidget(self.vocal_flexibility_bar)
        
        self.vocal_flexibility_label = QLabel("Vocal Flexibility: --")
        self.vocal_flexibility_label.setAlignment(Qt.AlignCenter)
        self.vocal_flexibility_label.setObjectName("VocalFlexibilityLabel")
        flexibility_layout.addWidget(self.vocal_flexibility_label)
        
        creativity_layout.addWidget(flexibility_group)
        
        # Emotional expression group
        emotion_group = QGroupBox("Emotional Expression")
        emotion_layout = QVBoxLayout(emotion_group)
        
        self.emotional_expression_bar = QProgressBar()
        self.emotional_expression_bar.setRange(0, 100)
        self.emotional_expression_bar.setValue(0)
        self.emotional_expression_bar.setObjectName("EmotionalExpressionBar")
        emotion_layout.addWidget(self.emotional_expression_bar)
        
        self.emotional_expression_label = QLabel("Emotional Expression: --")
        self.emotional_expression_label.setAlignment(Qt.AlignCenter)
        self.emotional_expression_label.setObjectName("EmotionalExpressionLabel")
        emotion_layout.addWidget(self.emotional_expression_label)
        
        creativity_layout.addWidget(emotion_group)
        
        # Create collapsible section for all creativity indicators
        self.creativity_section = CollapsibleSection(
            "🎨 Creativity Indicators", 
            start_open=True  # Start expanded to show all variables
        )
        self.creativity_section.setContent(creativity_content)
        self.creativity_section.setObjectName("creativityIndicators")
        
        # Load QSS styling
        qss_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "styles", "collapsible.qss")
        self.creativity_section.load_qss_styling(qss_path)
        
        # Add creativity section with proper margins
        creativity_container = QWidget()
        creativity_container_layout = QVBoxLayout(creativity_container)
        creativity_container_layout.setContentsMargins(24, 0, 24, 0)
        creativity_container_layout.setSpacing(16)
        creativity_container_layout.addWidget(self.creativity_section)
        
        self.content_layout.addWidget(creativity_container)
    
    def setup_connections(self):
        """Setup improvisation-specific connections."""
        super().setup_connections()
        
        # Connect parameter changes
        self.style_combo.currentTextChanged.connect(self.update_exercise_parameters)
        self.duration_spinbox.valueChanged.connect(self.update_exercise_parameters)
        self.starting_note_combo.currentTextChanged.connect(self.update_exercise_parameters)
        self.prompt_combo.currentTextChanged.connect(self.update_exercise_parameters)
    
    def update_exercise_parameters(self):
        """Update exercise parameters."""
        self.exercise_parameters = {
            'style': self.style_combo.currentText(),
            'duration': self.duration_spinbox.value(),
            'starting_note': self.starting_note_combo.currentText(),
            'creativity_prompt': self.prompt_combo.currentText()
        }
        self.update_step_data()
    
    def analyze_audio(self):
        """Analyze improvisation audio with specific metrics."""
        if self.audio_data is None:
            return
        
        # Call parent analysis first
        super().analyze_audio()
        
        # Add improvisation-specific analysis
        QTimer.singleShot(1500, self.complete_improvisation_analysis)
    
    def complete_improvisation_analysis(self):
        """Complete improvisation-specific analysis."""
        if self.audio_data is None:
            return
        
        # Simulate improvisation analysis
        duration = len(self.audio_data) / 44100
        
        # Calculate improvisation-specific metrics
        creativity_score = self.calculate_creativity_score()
        pitch_variety = self.calculate_pitch_variety()
        rhythmic_variety = self.calculate_rhythmic_variety()
        vocal_flexibility = self.calculate_vocal_flexibility()
        emotional_expression = self.calculate_emotional_expression()
        
        # Update analysis results
        self.analysis_results.update({
            'creativity_score': creativity_score,
            'pitch_variety_score': pitch_variety,
            'rhythmic_variety_score': rhythmic_variety,
            'vocal_flexibility_score': vocal_flexibility,
            'emotional_expression_score': emotional_expression,
            'improvisation_quality': self.assess_improvisation_quality(
                creativity_score, pitch_variety, rhythmic_variety, vocal_flexibility
            )
        })
        
        # Update real-time feedback UI
        self.update_creativity_indicators_display()
        
        # Update analysis display
        self.update_improvisation_analysis_display()
        
        # Update step data
        self.update_step_data()
    
    def update_creativity_indicators_display(self):
        """Update the creativity indicators UI with calculated values."""
        if not self.analysis_results:
            return
        
        # Get calculated values
        pitch_variety = self.analysis_results.get('pitch_variety_score', 0)
        rhythmic_variety = self.analysis_results.get('rhythmic_variety_score', 0)
        vocal_flexibility = self.analysis_results.get('vocal_flexibility_score', 0)
        emotional_expression = self.analysis_results.get('emotional_expression_score', 0)
        
        # Update progress bars
        self.pitch_variety_bar.setValue(int(pitch_variety))
        self.rhythmic_variety_bar.setValue(int(rhythmic_variety))
        self.vocal_flexibility_bar.setValue(int(vocal_flexibility))
        self.emotional_expression_bar.setValue(int(emotional_expression))
        
        # Update labels
        self.pitch_variety_label.setText(f"Pitch Variety: {pitch_variety:.1f}%")
        self.rhythmic_variety_label.setText(f"Rhythmic Variety: {rhythmic_variety:.1f}%")
        self.vocal_flexibility_label.setText(f"Vocal Flexibility: {vocal_flexibility:.1f}%")
        self.emotional_expression_label.setText(f"Emotional Expression: {emotional_expression:.1f}%")
    
    def calculate_creativity_score(self) -> float:
        """Calculate creativity score (0-100)."""
        # Simulate creativity calculation
        import random
        return random.uniform(60, 95)  # 60-95%
    
    def calculate_pitch_variety(self) -> float:
        """Calculate pitch variety score (0-100)."""
        # Simulate pitch variety calculation
        import random
        return random.uniform(50, 90)  # 50-90%
    
    def calculate_rhythmic_variety(self) -> float:
        """Calculate rhythmic variety score (0-100)."""
        # Simulate rhythmic variety calculation
        import random
        return random.uniform(45, 85)  # 45-85%
    
    def calculate_vocal_flexibility(self) -> float:
        """Calculate vocal flexibility score (0-100)."""
        # Simulate vocal flexibility calculation
        import random
        return random.uniform(55, 90)  # 55-90%
    
    def calculate_emotional_expression(self) -> float:
        """Calculate emotional expression score (0-100)."""
        # Simulate emotional expression calculation
        import random
        return random.uniform(50, 85)  # 50-85%
    
    def assess_improvisation_quality(self, creativity_score: float, pitch_variety: float, 
                                   rhythmic_variety: float, vocal_flexibility: float) -> str:
        """Assess overall improvisation quality."""
        avg_score = (creativity_score + pitch_variety + rhythmic_variety + vocal_flexibility) / 4
        
        if avg_score >= 80:
            return "Excellent"
        elif avg_score >= 70:
            return "Good"
        elif avg_score >= 60:
            return "Fair"
        else:
            return "Needs Improvement"
    
    def update_improvisation_analysis_display(self):
        """Update analysis display with improvisation-specific results."""
        if not self.analysis_results:
            return
        
        # Get basic analysis
        duration = self.analysis_results.get('duration', 0)
        rms_level = self.analysis_results.get('rms_level', 0)
        peak_level = self.analysis_results.get('peak_level', 0)
        
        # Get improvisation-specific analysis
        creativity_score = self.analysis_results.get('creativity_score', 0)
        pitch_variety = self.analysis_results.get('pitch_variety_score', 0)
        rhythmic_variety = self.analysis_results.get('rhythmic_variety_score', 0)
        vocal_flexibility = self.analysis_results.get('vocal_flexibility_score', 0)
        emotional_expression = self.analysis_results.get('emotional_expression_score', 0)
        quality = self.analysis_results.get('improvisation_quality', 'Unknown')
        
        # Get exercise parameters
        style = self.exercise_parameters.get('style', 'Unknown')
        duration_target = self.exercise_parameters.get('duration', 120)
        starting_note = self.exercise_parameters.get('starting_note', 'Unknown')
        prompt = self.exercise_parameters.get('creativity_prompt', 'No specific prompt')
        
        analysis_text = f"""Improvisation Analysis Results:

BASIC METRICS:
Duration: {duration:.2f} seconds
RMS Level: {rms_level:.3f}
Peak Level: {peak_level:.3f}

IMPROVISATION METRICS:
Creativity Score: {creativity_score:.1f}%
Pitch Variety: {pitch_variety:.1f}%
Rhythmic Variety: {rhythmic_variety:.1f}%
Vocal Flexibility: {vocal_flexibility:.1f}%
Emotional Expression: {emotional_expression:.1f}%
Overall Quality: {quality}

EXERCISE DETAILS:
Style: {style}
Target Duration: {duration_target} seconds
Starting Note: {starting_note}
Creativity Prompt: {prompt}

ASSESSMENT:
- Duration Achievement: {(duration/duration_target*100):.1f}%
- Creativity: {'✓' if creativity_score >= 75 else '✗'} {'Good' if creativity_score >= 75 else 'Needs work'}
- Pitch Variety: {'✓' if pitch_variety >= 70 else '✗'} {'Good' if pitch_variety >= 70 else 'Needs work'}
- Rhythmic Variety: {'✓' if rhythmic_variety >= 65 else '✗'} {'Good' if rhythmic_variety >= 65 else 'Needs work'}
- Vocal Flexibility: {'✓' if vocal_flexibility >= 70 else '✗'} {'Good' if vocal_flexibility >= 70 else 'Needs work'}"""
        
        self.analysis_display.setPlainText(analysis_text)
        self.analysis_status.setText("Improvisation analysis complete")
        self.analysis_status.setStyleSheet("color: #44ff44; font-weight: bold;")
    
    def load_step_data(self):
        """Load improvisation step data from session."""
        super().load_step_data()
        
        # Load exercise parameters
        if 'exercises' in self.session_data and 'improvisation' in self.session_data['exercises']:
            data = self.session_data['exercises']['improvisation']
            
            if 'exercise_parameters' in data:
                params = data['exercise_parameters']
                
                # Set style
                style = params.get('style', 'Free improvisation')
                index = self.style_combo.findText(style)
                if index >= 0:
                    self.style_combo.setCurrentIndex(index)
                
                # Set other parameters
                self.duration_spinbox.setValue(params.get('duration', 120))
                
                starting_note = params.get('starting_note', 'Let voice find natural pitch')
                index = self.starting_note_combo.findText(starting_note)
                if index >= 0:
                    self.starting_note_combo.setCurrentIndex(index)
                
                prompt = params.get('creativity_prompt', 'No specific prompt')
                index = self.prompt_combo.findText(prompt)
                if index >= 0:
                    self.prompt_combo.setCurrentIndex(index)
    
    def validate_step(self) -> bool:
        """Validate improvisation step completion."""
        # Check if recording and analysis are complete
        if not super().validate_step():
            return False
        
        # Check if improvisation-specific analysis is complete
        return hasattr(self, 'analysis_results') and 'improvisation_quality' in self.analysis_results
    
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
                    print(f"Improvisation audio callback status: {status}")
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
            
            print("Improvisation step audio monitoring started")
            
        except Exception as e:
            print(f"Failed to start improvisation step audio monitoring: {e}")
            self.is_monitoring = False
    
    def stop_audio_monitoring(self):
        """Stop audio monitoring."""
        self.is_monitoring = False
        
        if self.audio_monitor:
            self.audio_monitor.stop()
            self.audio_monitor.close()
            self.audio_monitor = None
            
        self.monitor_timer.stop()
        print("Improvisation step audio monitoring stopped")
    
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
        return 5  # Review step
