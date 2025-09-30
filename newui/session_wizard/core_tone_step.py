"""
Core Tone Exercise Step

Third step of the session wizard for the core tone voice exercise.
Focuses on sustained pitch accuracy and breath control.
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


class CoreToneStep(ExerciseStep):
    """
    Core tone exercise step.
    
    Provides:
    - Core tone-specific instructions
    - Recording controls for sustained pitch exercises
    - Analysis of pitch stability and breath control
    - Clinician rating sliders for core tone quality
    """
    
    # Signals
    exerciseCompleted = pyqtSignal(str, dict)  # exercise_type, exercise_data
    dataChanged = pyqtSignal(dict)  # step_data
    completeChanged = pyqtSignal()  # completion state changed
    
    def __init__(self, parent=None):
        # Call parent constructor but skip its content creation
        super(WizardStep, self).__init__(parent)
        
        # Set up the step properties
        self.step_title = "Core Tone Exercise"
        self.step_subtitle = "Record and analyze sustained core tone exercises"
        self.exercise_type = "core_tone"
        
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
        
        # Real-time feedback (core tone specific)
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
            ("Volume Control", "volume_control"),
            ("Breath Support", "breath_support"),
            ("Articulation", "articulation"),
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
            self.level_history = []
        
        # Store level history for analysis
        self.level_history.append(level)
        if len(self.level_history) > 100:  # Keep last 100 samples
            self.level_history.pop(0)
        
        # Calculate real-time metrics
        current_time = time.time()
        recording_duration = current_time - self.recording_start_time
        
        # Simulate pitch stability calculation (based on level consistency)
        if len(self.level_history) > 10:
            level_std = np.std(self.level_history[-10:]) if len(self.level_history) >= 10 else 0
            pitch_stability = max(0, min(100, int(100 - (level_std * 1000))))  # Lower std = higher stability
        else:
            pitch_stability = 80  # Default stability
        
        # Simulate breath control (based on level consistency over time)
        breath_control = min(100, max(0, int(70 + (recording_duration * 3) + (level * 20))))
        
        # Simulate tone quality (based on level and consistency)
        tone_quality = min(100, max(0, int(65 + (level * 25) + (pitch_stability * 0.3))))
        
        # Update progress bars
        if hasattr(self, 'current_pitch_label'):
            current_pitch = int(220 + (level * 200))  # Simulate pitch in Hz
            self.current_pitch_label.setText(f"Current Pitch: {current_pitch} Hz")
        
        if hasattr(self, 'pitch_deviation_bar'):
            pitch_deviation = 100 - pitch_stability  # Invert for deviation display
            self.pitch_deviation_bar.setValue(pitch_deviation)
        if hasattr(self, 'pitch_deviation_label'):
            self.pitch_deviation_label.setText(f"Pitch Deviation: {pitch_deviation}%")
        
        if hasattr(self, 'breath_control_bar'):
            self.breath_control_bar.setValue(breath_control)
        if hasattr(self, 'breath_control_label'):
            self.breath_control_label.setText(f"Breath Control: {breath_control}%")
        
        if hasattr(self, 'tone_quality_bar'):
            self.tone_quality_bar.setValue(tone_quality)
        if hasattr(self, 'tone_quality_label'):
            self.tone_quality_label.setText(f"Tone Quality: {tone_quality}%")
    
    def reset_realtime_feedback(self):
        """Reset real-time feedback variables when recording stops."""
        # Reset progress bars to 0
        if hasattr(self, 'current_pitch_label'):
            self.current_pitch_label.setText("Current Pitch: --")
        
        if hasattr(self, 'pitch_deviation_bar'):
            self.pitch_deviation_bar.setValue(0)
        if hasattr(self, 'pitch_deviation_label'):
            self.pitch_deviation_label.setText("Pitch Deviation: --")
        
        if hasattr(self, 'breath_control_bar'):
            self.breath_control_bar.setValue(0)
        if hasattr(self, 'breath_control_label'):
            self.breath_control_label.setText("Breath Control: --")
        
        if hasattr(self, 'tone_quality_bar'):
            self.tone_quality_bar.setValue(0)
        if hasattr(self, 'tone_quality_label'):
            self.tone_quality_label.setText("Tone Quality: --")
        
        # Reset tracking variables
        if hasattr(self, 'recording_start_time'):
            delattr(self, 'recording_start_time')
        if hasattr(self, 'level_history'):
            delattr(self, 'level_history')
    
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
                    print(f"Core tone audio callback status: {status}")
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
            
            print("Core tone step audio monitoring started")
            
        except Exception as e:
            print(f"Failed to start core tone step audio monitoring: {e}")
            self.is_monitoring = False
    
    def stop_audio_monitoring(self):
        """Stop audio monitoring."""
        self.is_monitoring = False
        
        if self.audio_monitor:
            self.audio_monitor.stop()
            self.audio_monitor.close()
            self.audio_monitor = None
            
        self.monitor_timer.stop()
        print("Core tone step audio monitoring stopped")
    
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
        print(f"Core tone step: Microphone settings changed - {settings}")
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
        return 3  # Song step
    
    def load_settings(self):
        """Load settings from QSettings."""
        settings = QSettings()
        return settings.value("ui/coretone/instructions_open", False, type=bool)
    
    def save_settings(self, is_open: bool):
        """Save settings to QSettings."""
        settings = QSettings()
        settings.setValue("ui/coretone/instructions_open", is_open)
    
    
    def create_exercise_header(self):
        """Create core tone-specific header."""
        
        # Create instructions content widget
        instructions_content = QWidget()
        instructions_content.setObjectName("instructionsContent")
        instructions_content_layout = QVBoxLayout(instructions_content)
        instructions_content_layout.setContentsMargins(0, 0, 0, 0)
        instructions_content_layout.setSpacing(8)
        
        # Numbered steps as QLabels
        steps = [
            "Take a deep, supported breath",
            "Choose a comfortable pitch in your middle range", 
            "Sing a sustained \"ah\" sound on that pitch",
            "Hold the note for as long as comfortable",
            "Maintain steady pitch throughout",
            "Keep breath support consistent",
            "Focus on clear, resonant tone quality"
        ]
        
        for i, step in enumerate(steps, 1):
            step_label = QLabel(f"{i}. {step}")
            step_label.setWordWrap(True)
            step_label.setObjectName(f"StepLabel{i}")
            instructions_content_layout.addWidget(step_label)
        
        # Add focus areas
        focus_label = QLabel("Focus on: Pitch stability, breath control, tone quality, resonance")
        focus_label.setWordWrap(True)
        focus_label.setStyleSheet("font-weight: bold; color: #666; margin-top: 8px;")
        focus_label.setObjectName("FocusLabel")
        instructions_content_layout.addWidget(focus_label)
        
        # Add tips section
        tips_label = QLabel("Tips: Start with a comfortable volume and gradually increase. Listen for any wavering in pitch.")
        tips_label.setWordWrap(True)
        tips_label.setStyleSheet("font-style: italic; color: #888; margin-top: 4px;")
        tips_label.setObjectName("TipsLabel")
        instructions_content_layout.addWidget(tips_label)
        
        # Load saved state for instructions
        instructions_open = self.load_settings()
        
        # Create collapsible section for instructions
        self.instructions_section = CollapsibleSection(
            "Core tone exercise instructions", 
            start_open=instructions_open
        )
        self.instructions_section.setContent(instructions_content)
        self.instructions_section.setObjectName("coreToneInstructions")
        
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
        """Create core tone-specific content."""
        # Create content widget for the real-time feedback
        feedback_content = QWidget()
        feedback_content.setObjectName("feedbackContent")
        feedback_content.setStyleSheet("background-color: transparent;")
        
        feedback_layout = QVBoxLayout(feedback_content)
        feedback_layout.setContentsMargins(8, 8, 8, 8)
        feedback_layout.setSpacing(12)
        
        # Pitch stability display
        stability_group = QGroupBox("Pitch Stability")
        stability_layout = QVBoxLayout(stability_group)
        
        # Current pitch
        self.current_pitch_label = QLabel("Current Pitch: --")
        self.current_pitch_label.setAlignment(Qt.AlignCenter)
        self.current_pitch_label.setObjectName("CurrentPitchLabel")
        stability_layout.addWidget(self.current_pitch_label)
        
        # Pitch deviation
        self.pitch_deviation_bar = QProgressBar()
        self.pitch_deviation_bar.setRange(0, 100)
        self.pitch_deviation_bar.setValue(0)
        self.pitch_deviation_bar.setObjectName("PitchDeviationBar")
        stability_layout.addWidget(self.pitch_deviation_bar)
        
        self.pitch_deviation_label = QLabel("Pitch Deviation: --")
        self.pitch_deviation_label.setAlignment(Qt.AlignCenter)
        self.pitch_deviation_label.setObjectName("PitchDeviationLabel")
        stability_layout.addWidget(self.pitch_deviation_label)
        
        feedback_layout.addWidget(stability_group)
        
        # Breath control indicator
        breath_group = QGroupBox("Breath Control")
        breath_layout = QVBoxLayout(breath_group)
        
        self.breath_control_bar = QProgressBar()
        self.breath_control_bar.setRange(0, 100)
        self.breath_control_bar.setValue(0)
        self.breath_control_bar.setObjectName("BreathControlBar")
        breath_layout.addWidget(self.breath_control_bar)
        
        self.breath_control_label = QLabel("Breath Control: --")
        self.breath_control_label.setAlignment(Qt.AlignCenter)
        self.breath_control_label.setObjectName("BreathControlLabel")
        breath_layout.addWidget(self.breath_control_label)
        
        feedback_layout.addWidget(breath_group)
        
        # Tone quality indicator
        tone_group = QGroupBox("Tone Quality")
        tone_layout = QVBoxLayout(tone_group)
        
        self.tone_quality_bar = QProgressBar()
        self.tone_quality_bar.setRange(0, 100)
        self.tone_quality_bar.setValue(0)
        self.tone_quality_bar.setObjectName("ToneQualityBar")
        tone_layout.addWidget(self.tone_quality_bar)
        
        self.tone_quality_label = QLabel("Tone Quality: --")
        self.tone_quality_label.setAlignment(Qt.AlignCenter)
        self.tone_quality_label.setObjectName("ToneQualityLabel")
        tone_layout.addWidget(self.tone_quality_label)
        
        feedback_layout.addWidget(tone_group)
        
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
    
    def setup_connections(self):
        """Setup core tone-specific connections."""
        super().setup_connections()
    
    def update_exercise_parameters(self):
        """Update exercise parameters."""
        self.exercise_parameters = {}
        self.update_step_data()
    
    def analyze_audio(self):
        """Analyze core tone audio with specific metrics."""
        if self.audio_data is None:
            return
        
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
            'exercise_type': 'core_tone'
        }
        
        # Add core tone-specific analysis
        QTimer.singleShot(1500, self.complete_core_tone_analysis)
    
    def complete_core_tone_analysis(self):
        """Complete core tone-specific analysis."""
        if self.audio_data is None:
            return
        
        # Simulate core tone analysis
        duration = len(self.audio_data) / 44100
        
        # Calculate core tone-specific metrics
        pitch_stability = self.calculate_pitch_stability()
        breath_control = self.calculate_breath_control()
        tone_quality = self.calculate_tone_quality()
        resonance = self.calculate_resonance()
        
        # Update analysis results
        self.analysis_results.update({
            'pitch_stability_score': pitch_stability,
            'breath_control_score': breath_control,
            'tone_quality_score': tone_quality,
            'resonance_score': resonance,
            'core_tone_quality': self.assess_core_tone_quality(pitch_stability, breath_control, tone_quality)
        })
        
        # Update analysis display
        self.update_core_tone_analysis_display()
        
        # Update step data
        self.update_step_data()
    
    def calculate_pitch_stability(self) -> float:
        """Calculate pitch stability score (0-100)."""
        # Simulate pitch stability calculation
        import random
        return random.uniform(70, 95)  # 70-95%
    
    def calculate_breath_control(self) -> float:
        """Calculate breath control score (0-100)."""
        # Simulate breath control calculation
        import random
        return random.uniform(65, 90)  # 65-90%
    
    def calculate_tone_quality(self) -> float:
        """Calculate tone quality score (0-100)."""
        # Simulate tone quality calculation
        import random
        return random.uniform(60, 85)  # 60-85%
    
    def calculate_resonance(self) -> float:
        """Calculate resonance score (0-100)."""
        # Simulate resonance calculation
        import random
        return random.uniform(55, 80)  # 55-80%
    
    def assess_core_tone_quality(self, pitch_stability: float, breath_control: float, tone_quality: float) -> str:
        """Assess overall core tone quality."""
        avg_score = (pitch_stability + breath_control + tone_quality) / 3
        
        if avg_score >= 85:
            return "Excellent"
        elif avg_score >= 75:
            return "Good"
        elif avg_score >= 65:
            return "Fair"
        else:
            return "Needs Improvement"
    
    def update_core_tone_analysis_display(self):
        """Update analysis display with core tone-specific results."""
        if not self.analysis_results:
            return
        
        # Get basic analysis
        duration = self.analysis_results.get('duration', 0)
        rms_level = self.analysis_results.get('rms_level', 0)
        peak_level = self.analysis_results.get('peak_level', 0)
        
        # Get core tone-specific analysis
        pitch_stability = self.analysis_results.get('pitch_stability_score', 0)
        breath_control = self.analysis_results.get('breath_control_score', 0)
        tone_quality = self.analysis_results.get('tone_quality_score', 0)
        resonance = self.analysis_results.get('resonance_score', 0)
        quality = self.analysis_results.get('core_tone_quality', 'Unknown')
        
        analysis_text = f"""Core Tone Analysis Results:

BASIC METRICS:
Duration: {duration:.2f} seconds
RMS Level: {rms_level:.3f}
Peak Level: {peak_level:.3f}

CORE TONE METRICS:
Pitch Stability: {pitch_stability:.1f}%
Breath Control: {breath_control:.1f}%
Tone Quality: {tone_quality:.1f}%
Resonance: {resonance:.1f}%
Overall Quality: {quality}

ASSESSMENT:
- Duration: {duration:.2f} seconds
- Pitch Stability: {'✓' if pitch_stability >= 80 else '✗'} {'Good' if pitch_stability >= 80 else 'Needs work'}
- Breath Control: {'✓' if breath_control >= 75 else '✗'} {'Good' if breath_control >= 75 else 'Needs work'}
- Tone Quality: {'✓' if tone_quality >= 70 else '✗'} {'Good' if tone_quality >= 70 else 'Needs work'}"""
        
        self.analysis_display.setPlainText(analysis_text)
        self.analysis_status.setText("Core tone analysis complete")
        self.analysis_status.setStyleSheet("color: #44ff44; font-weight: bold;")
    
    def load_step_data(self):
        """Load core tone step data from session."""
        super().load_step_data()
    
    def validate_step(self) -> bool:
        """Validate core tone step completion."""
        # Check if recording and analysis are complete
        if not super().validate_step():
            return False
        
        # Check if core tone-specific analysis is complete
        return hasattr(self, 'analysis_results') and 'core_tone_quality' in self.analysis_results
    
    def isComplete(self) -> bool:
        """Check if the page is complete and ready to proceed."""
        # Allow proceeding without completing the exercise
        return True
    
    def validatePage(self) -> bool:
        """Validate the page data."""
        # Allow proceeding without completing the exercise
        return True
    
    def nextId(self) -> int:
        """Get next step ID."""
        return 3  # Song step
