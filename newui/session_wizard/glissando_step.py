"""
Glissando Exercise Step

Second step of the session wizard for the glissando voice exercise.
Focuses on smooth pitch transitions and vocal flexibility.
"""

import sys
import os
import time
import numpy as np
from typing import Dict, Any, Optional

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QTextEdit, QSpinBox, QCheckBox, QGroupBox,
                             QSlider, QProgressBar, QComboBox, QSizePolicy)
from PyQt5.QtCore import Qt, QTimer, QSettings, pyqtSignal

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Import primitive components
from ..primitives import Panel, Card, SimpleFormGroup, PrimaryButton, SecondaryButton
from ..primitives.microphone_settings_button import MicrophoneSettingsButton
from .exercise_step import ExerciseStep, LevelMeter
from .wizard_step import WizardStep
from widgets.collapsible_section import CollapsibleSection
from core.audio.global_microphone_manager import get_global_microphone_manager


class GlissandoStep(ExerciseStep):
    """
    Glissando exercise step.
    
    Provides:
    - Glissando-specific instructions
    - Recording controls for smooth pitch transitions
    - Analysis of pitch range and smoothness
    - Clinician rating sliders for glissando quality
    """
    
    # Signals
    exerciseCompleted = pyqtSignal(str, dict)  # exercise_type, exercise_data
    dataChanged = pyqtSignal(dict)  # step_data
    completeChanged = pyqtSignal()  # completion state changed
    
    def __init__(self, parent=None):
        # Call parent constructor but skip its content creation
        super(WizardStep, self).__init__(parent)
        
        # Set up the step properties
        self.step_title = "Glissando Exercise"
        self.step_subtitle = "Record and analyze glissando voice exercises"
        self.exercise_type = "glissando"
        
        # Initialize step data
        self.step_data = {}
        self.session_data = {}
        self.audio_data = None
        self.analysis_results = {}
        self.clinician_ratings = {}
        
        # Recording state
        self.is_recording = False
        self.recorder = None
        
        # Initialize global microphone manager and audio monitoring
        self.global_mic_manager = get_global_microphone_manager()
        self.audio_monitor = None
        self.monitor_timer = QTimer()
        self.monitor_timer.timeout.connect(self._update_audio_level)
        self.is_monitoring = False
        self.audio_level = 0.0
        
        # Set size policy to expand and fill available space
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        
        # Initialize the content layout
        self.content_layout = QVBoxLayout(self)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(16)
        
        # Create the content
        self.create_content()
        
        # Emit initial completeChanged to ensure buttons works
        self.completeChanged.emit()
    
    def create_content(self):
        """Override to control content order and spacing."""
        # Exercise header
        self.create_exercise_header()
        
        # Recording controls (use base class implementation)
        super().create_recording_controls()
        
        # Real-time feedback (glissando specific)
        self.create_exercise_content()
        
        # Analysis summary
        self.create_analysis_summary()
        
        # Clinician ratings
        self.create_clinician_ratings()
        
        # Add spacer
        self.add_spacer()
    
    def add_spacer(self):
        """Add a spacer to push content to top."""
        self.content_layout.addStretch()
    
    def create_exercise_header(self):
        """Create glissando-specific header."""
        
        # Create instructions content widget
        instructions_content = QWidget()
        instructions_content.setObjectName("instructionsContent")
        instructions_content_layout = QVBoxLayout(instructions_content)
        instructions_content_layout.setContentsMargins(0, 0, 0, 0)
        instructions_content_layout.setSpacing(8)
        
        # Numbered steps as QLabels
        steps = [
            "Take a deep, supported breath",
            "Choose a starting note in your comfortable range", 
            "Begin singing a sustained note on that pitch",
            "Slowly slide your voice up or down in pitch",
            "Keep the transition smooth and continuous",
            "Avoid any breaks or jumps in the pitch",
            "Focus on maintaining steady breath support throughout"
        ]
        
        for i, step in enumerate(steps, 1):
            step_label = QLabel(f"{i}. {step}")
            step_label.setWordWrap(True)
            step_label.setObjectName(f"StepLabel{i}")
            instructions_content_layout.addWidget(step_label)
        
        # Add focus areas
        focus_label = QLabel("Focus on: Smooth pitch transitions, vocal flexibility, breath control, range exploration")
        focus_label.setWordWrap(True)
        focus_label.setStyleSheet("font-weight: bold; color: #666; margin-top: 8px;")
        focus_label.setObjectName("FocusLabel")
        instructions_content_layout.addWidget(focus_label)
        
        # Add tips section
        tips_label = QLabel("Tips: Start slowly and gradually increase speed. Listen for smoothness rather than speed. Practice both ascending and descending glissandos.")
        tips_label.setWordWrap(True)
        tips_label.setStyleSheet("font-style: italic; color: #888; margin-top: 4px;")
        tips_label.setObjectName("TipsLabel")
        instructions_content_layout.addWidget(tips_label)
        
        # Load saved state for instructions
        instructions_open = self.load_settings()
        
        # Create collapsible section for instructions
        self.instructions_section = CollapsibleSection(
            "Glissando exercise instructions", 
            start_open=instructions_open
        )
        self.instructions_section.setContent(instructions_content)
        self.instructions_section.setObjectName("glissandoInstructions")
        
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
    
    def create_exercise_content(self):
        """Create glissando-specific content."""
        # Create content widget for the real-time feedback
        feedback_content = QWidget()
        feedback_content.setObjectName("feedbackContent")
        feedback_content.setStyleSheet("background-color: transparent;")
        
        feedback_layout = QVBoxLayout(feedback_content)
        feedback_layout.setContentsMargins(8, 8, 8, 8)
        feedback_layout.setSpacing(12)
        
        # Pitch range display
        range_group = QGroupBox("Pitch Range")
        range_layout = QVBoxLayout(range_group)
        
        self.pitch_range_bar = QProgressBar()
        self.pitch_range_bar.setRange(0, 100)
        self.pitch_range_bar.setValue(0)
        self.pitch_range_bar.setObjectName("PitchRangeBar")
        range_layout.addWidget(self.pitch_range_bar)
        
        self.pitch_range_label = QLabel("Pitch Range: --")
        self.pitch_range_label.setAlignment(Qt.AlignCenter)
        self.pitch_range_label.setObjectName("PitchRangeLabel")
        range_layout.addWidget(self.pitch_range_label)
        
        feedback_layout.addWidget(range_group)
        
        # Smoothness indicator
        smoothness_group = QGroupBox("Smoothness")
        smoothness_layout = QVBoxLayout(smoothness_group)
        
        self.smoothness_bar = QProgressBar()
        self.smoothness_bar.setRange(0, 100)
        self.smoothness_bar.setValue(0)
        self.smoothness_bar.setObjectName("SmoothnessBar")
        smoothness_layout.addWidget(self.smoothness_bar)
        
        self.smoothness_label = QLabel("Smoothness: --")
        self.smoothness_label.setAlignment(Qt.AlignCenter)
        self.smoothness_label.setObjectName("SmoothnessLabel")
        smoothness_layout.addWidget(self.smoothness_label)
        
        feedback_layout.addWidget(smoothness_group)
        
        # Vocal flexibility indicator
        flexibility_group = QGroupBox("Vocal Flexibility")
        flexibility_layout = QVBoxLayout(flexibility_group)
        
        self.flexibility_bar = QProgressBar()
        self.flexibility_bar.setRange(0, 100)
        self.flexibility_bar.setValue(0)
        self.flexibility_bar.setObjectName("FlexibilityBar")
        flexibility_layout.addWidget(self.flexibility_bar)
        
        self.flexibility_label = QLabel("Vocal Flexibility: --")
        self.flexibility_label.setAlignment(Qt.AlignCenter)
        self.flexibility_label.setObjectName("FlexibilityLabel")
        flexibility_layout.addWidget(self.flexibility_label)
        
        feedback_layout.addWidget(flexibility_group)
        
        # Create collapsible section for real-time feedback
        self.feedback_section = CollapsibleSection(
            "📊 Real-time Feedback", 
            start_open=True  # Start expanded to show all variables
        )
        self.feedback_section.setContent(feedback_content)
        self.feedback_section.setObjectName("realTimeFeedback")
        
        # Load QSS styling
        qss_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "styles", "collapsible.qss")
        self.feedback_section.load_qss_styling(qss_path)
        
        # Add feedback section with proper margins
        feedback_container = QWidget()
        feedback_container_layout = QVBoxLayout(feedback_container)
        feedback_container_layout.setContentsMargins(24, 0, 24, 0)
        feedback_container_layout.setSpacing(16)
        feedback_container_layout.addWidget(self.feedback_section)
        
        self.content_layout.addWidget(feedback_container)
    
    
    def create_analysis_summary(self):
        """Create collapsible analysis summary panel."""
        # Create content widget for the analysis
        analysis_content = QWidget()
        analysis_content.setObjectName("analysisContent")
        analysis_content.setStyleSheet("background-color: transparent;")
        
        content_layout = QVBoxLayout(analysis_content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # Analysis results display
        self.analysis_display = QTextEdit()
        self.analysis_display.setReadOnly(True)
        self.analysis_display.setPlaceholderText("Analysis results will appear here after recording...")
        self.analysis_display.setObjectName("AnalysisDisplay")
        content_layout.addWidget(self.analysis_display)
        
        # Analysis status
        self.analysis_status = QLabel("No analysis available")
        self.analysis_status.setAlignment(Qt.AlignCenter)
        self.analysis_status.setObjectName("AnalysisStatus")
        content_layout.addWidget(self.analysis_status)
        
        # Create collapsible section for analysis
        self.analysis_section = CollapsibleSection(
            "📊 Analysis Summary", 
            start_open=False  # Start collapsed
        )
        self.analysis_section.setContent(analysis_content)
        self.analysis_section.setObjectName("analysisSummary")
        
        # Load QSS styling
        qss_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "styles", "collapsible.qss")
        self.analysis_section.load_qss_styling(qss_path)
        
        # Add analysis section with proper margins
        analysis_container = QWidget()
        analysis_container_layout = QVBoxLayout(analysis_container)
        analysis_container_layout.setContentsMargins(24, 0, 24, 0)
        analysis_container_layout.setSpacing(16)
        analysis_container_layout.addWidget(self.analysis_section)
        
        self.content_layout.addWidget(analysis_container)
    
    def create_clinician_ratings(self):
        """Create collapsible clinician rating sliders panel."""
        # Create content widget for the ratings
        ratings_content = QWidget()
        ratings_content.setObjectName("ratingsContent")
        ratings_content.setStyleSheet("background-color: transparent;")
        
        content_layout = QVBoxLayout(ratings_content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # Rating sliders
        self.rating_sliders = {}
        rating_categories = [
            ("Overall Quality", "overall_quality"),
            ("Pitch Accuracy", "pitch_accuracy"),
            ("Smoothness", "smoothness"),
            ("Range Coverage", "range_coverage"),
            ("Breath Control", "breath_control"),
            ("Confidence", "confidence")
        ]
        
        for label, key in rating_categories:
            slider_group = QGroupBox(label)
            slider_layout = QHBoxLayout(slider_group)
            
            # Slider
            slider = QSlider(Qt.Horizontal)
            slider.setRange(0, 100)
            slider.setValue(50)
            slider.setObjectName(f"RatingSlider_{key}")
            slider.valueChanged.connect(lambda v, k=key: self.update_rating(k, v))
            self.rating_sliders[key] = slider
            slider_layout.addWidget(slider)
            
            # Value label
            value_label = QLabel("50")
            value_label.setMinimumWidth(30)
            value_label.setObjectName(f"RatingValue_{key}")
            slider_layout.addWidget(value_label)
            
            # Connect slider to label
            slider.valueChanged.connect(lambda v, lbl=value_label: lbl.setText(str(v)))
            
            content_layout.addWidget(slider_group)
        
        # Create collapsible section for ratings
        self.ratings_section = CollapsibleSection(
            "⭐ Clinician Ratings", 
            start_open=False  # Start collapsed
        )
        self.ratings_section.setContent(ratings_content)
        self.ratings_section.setObjectName("clinicianRatings")
        
        # Load QSS styling
        qss_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "styles", "collapsible.qss")
        self.ratings_section.load_qss_styling(qss_path)
        
        # Add ratings section with proper margins
        ratings_container = QWidget()
        ratings_container_layout = QVBoxLayout(ratings_container)
        ratings_container_layout.setContentsMargins(24, 0, 24, 0)
        ratings_container_layout.setSpacing(16)
        ratings_container_layout.addWidget(self.ratings_section)
        
        self.content_layout.addWidget(ratings_container)
    
    def start_recording(self):
        """Start audio recording."""
        if not hasattr(self, 'recorder') or self.recorder is None:
            from .exercise_step import AudioRecorder
            self.recorder = AudioRecorder()
            self.recorder.audioData.connect(self.on_audio_data)
            self.recorder.recordingFinished.connect(self.on_recording_finished)
            self.recorder.levelChanged.connect(self.on_level_changed)
        
        self.is_recording = True
        self.recording_status.setText("Recording...")
        self.recording_status.setStyleSheet("color: #ff4444; font-weight: bold;")
        
        # Start recording thread
        self.recorder.start()
        
        # Update button states
        self.record_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.play_button.setEnabled(False)
    
    def stop_recording(self):
        """Stop audio recording and any ongoing playback."""
        try:
            # Stop recording if active
            if hasattr(self, 'recorder') and self.recorder and self.recorder.isRunning():
                self.recorder.stop_recording()
                self.recorder.wait()  # Wait for thread to finish
            
            # Stop playback if active
            if hasattr(self, 'is_playing') and self.is_playing:
                self.is_playing = False
                self.recording_status.setText("Playback stopped")
                self.recording_status.setStyleSheet("color: #ffaa44; font-weight: bold;")
            
            self.is_recording = False
            
            # Update status if not playing
            if not (hasattr(self, 'is_playing') and self.is_playing):
                self.recording_status.setText("Recording complete")
                self.recording_status.setStyleSheet("color: #44ff44; font-weight: bold;")
            
            # Update button states
            self.record_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            self.play_button.setEnabled(self.audio_data is not None)
            
            # Reset real-time feedback
            self.reset_realtime_feedback()
            
        except Exception as e:
            print(f"Error in stop_recording: {e}")
            # Ensure buttons are in a safe state
            self.record_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            self.play_button.setEnabled(self.audio_data is not None)
    
    
    def on_audio_data(self, audio_chunk):
        """Handle incoming audio data during recording."""
        # Store audio data
        if not hasattr(self, 'audio_data') or self.audio_data is None:
            self.audio_data = []
        self.audio_data.extend(audio_chunk)
    
    def on_recording_finished(self, final_audio_data):
        """Handle recording completion."""
        self.audio_data = final_audio_data
        self.recording_status.setText("Recording complete")
        self.recording_status.setStyleSheet("color: #44ff44; font-weight: bold;")
        
        # Update button states
        self.record_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.play_button.setEnabled(True)
        
        # Update step data
        self.update_step_data()
        
        # Auto-analyze the recording
        self.analyze_audio()
    
    def on_level_changed(self, level):
        """Handle audio level changes during recording."""
        # Update level meter
        if hasattr(self, 'level_meter'):
            self.level_meter.update_level(level)
        
        # Update progress (simulate based on recording time)
        if hasattr(self, 'progress_bar'):
            # Simple progress simulation - in real implementation this would be based on actual recording duration
            current_progress = min(100, self.progress_bar.value() + 1)
            self.progress_bar.setValue(current_progress)
        
        # Update real-time feedback variables
        self.update_realtime_feedback(level)
    
    def update_realtime_feedback(self, level):
        """Update real-time feedback variables during recording."""
        if not hasattr(self, 'recording_start_time'):
            self.recording_start_time = time.time()
            self.pitch_history = []
            self.level_history = []
        
        # Store level history for analysis
        self.level_history.append(level)
        if len(self.level_history) > 100:  # Keep last 100 samples
            self.level_history.pop(0)
        
        # Calculate real-time metrics
        current_time = time.time()
        recording_duration = current_time - self.recording_start_time
        
        # Simulate pitch range calculation (in real implementation, this would use actual pitch detection)
        import random
        pitch_range = min(100, max(0, int(50 + (level * 100) + random.uniform(-10, 10))))
        
        # Simulate smoothness calculation (based on level stability)
        if len(self.level_history) > 10:
            level_variance = np.var(self.level_history[-10:]) if len(self.level_history) >= 10 else 0
            smoothness = max(0, min(100, int(100 - (level_variance * 1000))))  # Lower variance = higher smoothness
        else:
            smoothness = 75  # Default smoothness
        
        # Simulate vocal flexibility (based on level changes and duration)
        flexibility = min(100, max(0, int(60 + (recording_duration * 5) + (level * 30))))
        
        # Update progress bars
        if hasattr(self, 'pitch_range_bar'):
            self.pitch_range_bar.setValue(pitch_range)
        if hasattr(self, 'pitch_range_label'):
            self.pitch_range_label.setText(f"Pitch Range: {pitch_range}%")
        
        if hasattr(self, 'smoothness_bar'):
            self.smoothness_bar.setValue(smoothness)
        if hasattr(self, 'smoothness_label'):
            self.smoothness_label.setText(f"Smoothness: {smoothness}%")
        
        if hasattr(self, 'flexibility_bar'):
            self.flexibility_bar.setValue(flexibility)
        if hasattr(self, 'flexibility_label'):
            self.flexibility_label.setText(f"Vocal Flexibility: {flexibility}%")
    
    def reset_realtime_feedback(self):
        """Reset real-time feedback variables when recording stops."""
        # Reset progress bars to 0
        if hasattr(self, 'pitch_range_bar'):
            self.pitch_range_bar.setValue(0)
        if hasattr(self, 'pitch_range_label'):
            self.pitch_range_label.setText("Pitch Range: --")
        
        if hasattr(self, 'smoothness_bar'):
            self.smoothness_bar.setValue(0)
        if hasattr(self, 'smoothness_label'):
            self.smoothness_label.setText("Smoothness: --")
        
        if hasattr(self, 'flexibility_bar'):
            self.flexibility_bar.setValue(0)
        if hasattr(self, 'flexibility_label'):
            self.flexibility_label.setText("Vocal Flexibility: --")
        
        # Reset tracking variables
        if hasattr(self, 'recording_start_time'):
            delattr(self, 'recording_start_time')
        if hasattr(self, 'pitch_history'):
            delattr(self, 'pitch_history')
        if hasattr(self, 'level_history'):
            delattr(self, 'level_history')
    
    def analyze_audio(self):
        """Analyze glissando audio with specific metrics."""
        if self.audio_data is None:
            return
        
        # Simulate analysis
        if hasattr(self, 'analysis_status'):
            self.analysis_status.setText("Analyzing audio...")
        
        # Perform base analysis (simulated)
        duration = len(self.audio_data) / 44100
        rms_level = np.sqrt(np.mean(self.audio_data**2))
        peak_level = np.max(np.abs(self.audio_data))
        
        # Calculate basic metrics
        self.analysis_results = {
            'duration': duration,
            'rms_level': rms_level,
            'peak_level': peak_level,
            'sample_rate': 44100,
            'samples': len(self.audio_data),
            'exercise_type': 'glissando',
            'pitch_range': self.calculate_pitch_range(),
            'smoothness': self.calculate_smoothness()
        }
        
        # Update analysis display
        self.update_analysis_display()
        
        # Update step data
        self.update_step_data()
    
    def calculate_pitch_range(self):
        """Calculate the pitch range of the glissando."""
        # Simulate pitch range calculation
        return np.random.uniform(200, 800)  # Hz
    
    def calculate_smoothness(self):
        """Calculate the smoothness of the glissando."""
        # Simulate smoothness calculation
        return np.random.uniform(0.7, 0.95)  # 0-1 scale
    
    def update_analysis_display(self):
        """Update the analysis display with results."""
        if hasattr(self, 'analysis_display') and self.analysis_results:
            results_text = f"""
Glissando Analysis Results:
- Duration: {self.analysis_results.get('duration', 0):.2f} seconds
- Pitch Range: {self.analysis_results.get('pitch_range', 0):.1f} Hz
- Smoothness: {self.analysis_results.get('smoothness', 0):.2f}
- RMS Level: {self.analysis_results.get('rms_level', 0):.3f}
- Peak Level: {self.analysis_results.get('peak_level', 0):.3f}
            """.strip()
            self.analysis_display.setPlainText(results_text)
    
    def update_rating(self, key: str, value: int):
        """Update clinician rating."""
        if not hasattr(self, 'clinician_ratings'):
            self.clinician_ratings = {}
        self.clinician_ratings[key] = value
        self.update_step_data()
    
    def update_step_data(self):
        """Update step data."""
        self.step_data = {
            'exercise_type': self.exercise_type,
            'audio_data': self.audio_data,
            'analysis_results': self.analysis_results,
            'clinician_ratings': self.clinician_ratings.copy(),
            'completed': self.audio_data is not None
        }
        
        # Emit data changed signal
        self.dataChanged.emit(self.step_data)
        
        # Update wizard completion state
        self.completeChanged.emit()
    
    def load_settings(self):
        """Load settings from QSettings."""
        settings = QSettings()
        return settings.value("ui/glissando/instructions_open", False, type=bool)
    
    def save_settings(self, is_open: bool):
        """Save settings to QSettings."""
        settings = QSettings()
        settings.setValue("ui/glissando/instructions_open", is_open)
    
    def isComplete(self) -> bool:
        """Check if the page is complete and ready to proceed."""
        return True
    
    def validatePage(self) -> bool:
        """Validate the page data."""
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
                    print(f"Glissando audio callback status: {status}")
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
            
            print("Glissando step audio monitoring started")
            
        except Exception as e:
            print(f"Failed to start glissando step audio monitoring: {e}")
            self.is_monitoring = False
    
    def stop_audio_monitoring(self):
        """Stop audio monitoring."""
        self.is_monitoring = False
        
        if self.audio_monitor:
            self.audio_monitor.stop()
            self.audio_monitor.close()
            self.audio_monitor = None
            
        self.monitor_timer.stop()
        print("Glissando step audio monitoring stopped")
    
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
    
    def _on_mic_settings_changed(self, settings):
        """Handle microphone settings changes."""
        print(f"Glissando step: Microphone settings changed - {settings}")
        # The global manager already handles the changes, so we just need to
        # update our audio monitoring to reflect the new settings
        if hasattr(self, 'mic_settings_button'):
            self.mic_settings_button.update_button_status()
    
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
        return 2  # Core Tone step
