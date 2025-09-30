"""
Base Exercise Step Class

Provides common functionality for all voice exercise steps including:
- Recording controls (record/stop/play)
- Live level meter
- Analysis summary display
- Clinician rating sliders
- Exercise-specific data management
"""

import sys
import os
from typing import Dict, Any, Optional, List, Tuple
import numpy as np

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                             QSlider, QLabel, QProgressBar, QGroupBox,
                             QTextEdit, QSpinBox, QCheckBox, QFrame, QSizePolicy)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread
from PyQt5.QtGui import QFont, QPalette

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Import primitive components
from ..primitives import (Header, Panel, PrimaryButton, SecondaryButton, 
                         SimpleFormGroup, Card)
from ..primitives.microphone_settings_button import MicrophoneSettingsButton
from .wizard_step import WizardStep
from core.audio.global_microphone_manager import get_global_microphone_manager

# Import custom widgets
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'widgets'))
from card import Card as CustomCard
from gradient_scrollarea import GradientScrollArea
from collapsible_section import CollapsibleSection


class AudioRecorder(QThread):
    """Audio recording thread for real-time audio capture."""
    
    # Signals
    audioData = pyqtSignal(np.ndarray)  # audio_data
    recordingFinished = pyqtSignal(np.ndarray)  # final_audio_data
    levelChanged = pyqtSignal(float)  # level (0.0 to 1.0)


class AudioPlaybackThread(QThread):
    """Audio playback thread for playing recorded audio."""
    
    # Signals
    playback_finished = pyqtSignal()
    playback_error = pyqtSignal(str)
    
    def __init__(self, audio_data, sample_rate=44100):
        super().__init__()
        self.audio_data = audio_data
        self.sample_rate = sample_rate
        self.is_playing = False
        
    def run(self):
        """Main playback loop."""
        try:
            import sounddevice as sd
            
            self.is_playing = True
            
            # Play audio using sounddevice
            sd.play(self.audio_data, samplerate=self.sample_rate, blocking=True)
            
            if self.is_playing:
                self.playback_finished.emit()
            
        except Exception as e:
            self.playback_error.emit(str(e))
    
    def stop_playback(self):
        """Stop audio playback."""
        self.is_playing = False
        try:
            import sounddevice as sd
            sd.stop()
        except:
            pass


class AudioRecorder(QThread):
    """Audio recording thread for real-time audio capture."""
    
    # Signals
    audioData = pyqtSignal(np.ndarray)  # audio_data
    recordingFinished = pyqtSignal(np.ndarray)  # final_audio_data
    levelChanged = pyqtSignal(float)  # level (0.0 to 1.0)
    
    def __init__(self, sample_rate=44100, chunk_size=1024):
        super().__init__()
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.is_recording = False
        self.audio_data = []
        self.global_mic_manager = get_global_microphone_manager()
        
    def run(self):
        """Main recording loop."""
        try:
            import sounddevice as sd
            import time
            
            # Get microphone settings from global manager
            settings = self.global_mic_manager.get_settings()
            device_id = settings.get('device_id', 0)
            gain = settings.get('gain', 0.5)
            
            self.is_recording = True
            
            # Record with real-time level monitoring (no duration limit)
            # duration = 5.0  # 5 seconds - REMOVED: No duration limit
            # samples = int(self.sample_rate * duration) - REMOVED: No duration limit
            
            # Use callback-based recording for real-time level monitoring
            audio_data = []
            level_history = []
            
            def audio_callback(indata, frames, time, status):
                if status:
                    print(f"Audio callback status: {status}")
                
                if self.is_recording:
                    # Apply gain
                    chunk = indata.flatten() * gain
                    audio_data.extend(chunk)
                    
                    # Calculate level with better smoothing
                    level = np.sqrt(np.mean(chunk**2))
                    level_history.append(level)
                    
                    # Keep more readings for ultra smooth response
                    if len(level_history) > 30:
                        level_history.pop(0)
                    
                    # Apply multiple smoothing layers for ultra smooth response
                    if len(level_history) >= 5:
                        # Use median filter for outlier rejection
                        recent_levels = level_history[-5:]
                        median_level = np.median(recent_levels)
                        
                        # Apply exponential smoothing with ultra smooth settings
                        if hasattr(self, 'last_smoothed_level'):
                            smoothed_level = 0.9 * self.last_smoothed_level + 0.1 * median_level
                        else:
                            smoothed_level = median_level
                        
                        self.last_smoothed_level = smoothed_level
                    else:
                        smoothed_level = level
                        self.last_smoothed_level = smoothed_level
                    
                    # Emit level update
                    self.levelChanged.emit(smoothed_level)
            
            # Start recording with callback (balanced blocksize for responsiveness)
            with sd.InputStream(
                device=device_id,
                channels=1,
                samplerate=self.sample_rate,
                callback=audio_callback,
                blocksize=self.chunk_size * 2  # 2x larger blocks for balanced updates
            ):
                # Record indefinitely until stopped (no duration limit)
                while self.is_recording:
                    time.sleep(0.1)  # Small sleep to prevent busy waiting
            
            # Store audio data
            self.audio_data = audio_data
            
            # Emit final audio data
            if self.audio_data:
                final_data = np.array(self.audio_data)
                self.recordingFinished.emit(final_data)
                
        except Exception as e:
            print(f"Recording error: {e}")
            self.is_recording = False
    
    
    def stop_recording(self):
        """Stop recording."""
        self.is_recording = False
        self.wait()


class LevelMeter(QWidget):
    """Real-time audio level meter widget with advanced smoothing."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.level = 0.0
        self.smoothed_level = 0.0
        self.peak_level = 0.0
        self.peak_timer = QTimer()
        self.peak_timer.timeout.connect(self.reset_peak)
        self.peak_timer.setSingleShot(True)
        
        # Ultra smooth parameters for clinical use
        self.smoothing_factor = 0.1  # Ultra smooth smoothing
        self.level_history = []
        self.max_history = 50  # More readings for smoother response
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_display)
        self.update_timer.start(100)  # Update display every 100ms for ultra smooth response
        self.pending_level = 0.0
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize the level meter UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Level bar
        self.level_bar = QProgressBar()
        self.level_bar.setRange(0, 100)
        self.level_bar.setValue(0)
        self.level_bar.setObjectName("LevelMeter")
        layout.addWidget(self.level_bar)
        
        # Level label
        self.level_label = QLabel("Level: 0%")
        self.level_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.level_label)
    
    def update_level(self, level: float):
        """Update the level meter with advanced smoothing."""
        # Store the level for processing in the timer callback
        self.pending_level = level
    
    def update_display(self):
        """Update the display with smoothed level (called by timer)."""
        if self.pending_level is None:
            return
            
        # Add to history
        self.level_history.append(self.pending_level)
        if len(self.level_history) > self.max_history:
            self.level_history.pop(0)
        
        # Apply balanced smoothing layers
        if len(self.level_history) >= 8:
            # Use weighted moving average (more weight to recent values)
            weights = np.linspace(0.6, 1.0, len(self.level_history))
            weighted_avg = np.average(self.level_history, weights=weights)
            
            # Apply balanced exponential smoothing
            self.smoothed_level = (1 - self.smoothing_factor) * self.smoothed_level + self.smoothing_factor * weighted_avg
        else:
            # Not enough data yet, use simple smoothing
            self.smoothed_level = (1 - self.smoothing_factor) * self.smoothed_level + self.smoothing_factor * self.pending_level
        
        # Convert to percentage with better scaling and logarithmic response
        raw_percentage = self.smoothed_level * 300  # Scale up more
        # Apply logarithmic scaling for more natural response
        if raw_percentage > 0:
            percentage = min(100, max(0, int(20 * np.log10(raw_percentage * 10 + 1))))
        else:
            percentage = 0
        
        # Update level bar
        self.level_bar.setValue(percentage)
        
        # Update peak
        if self.pending_level > self.peak_level:
            self.peak_level = self.pending_level
            self.peak_timer.start(3000)  # Reset peak after 3 seconds
        
        # Update label with more stable display
        self.level_label.setText(f"Level: {percentage}%")
        
        # Update color based on level with better thresholds
        if percentage > 75:
            self.level_bar.setStyleSheet("QProgressBar::chunk { background-color: #ff4444; }")
        elif percentage > 45:
            self.level_bar.setStyleSheet("QProgressBar::chunk { background-color: #ffaa00; }")
        else:
            self.level_bar.setStyleSheet("QProgressBar::chunk { background-color: #44ff44; }")
    
    def reset_peak(self):
        """Reset peak level."""
        self.peak_level = 0.0


class ExerciseStep(WizardStep):
    """
    Base class for voice exercise steps.
    
    Provides common functionality:
    - Audio recording controls
    - Live level meter
    - Analysis summary
    - Clinician rating sliders
    - Exercise data management
    """
    
    # Signals
    exerciseCompleted = pyqtSignal(str, dict)  # exercise_type, exercise_data
    
    def __init__(self, step_title: str, step_subtitle: str, exercise_type: str, parent=None):
        super().__init__(step_title, step_subtitle, parent)
        
        # Set size policy to expand and fill available space
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        
        self.exercise_type = exercise_type
        self.audio_data = None
        self.analysis_results = {}
        self.clinician_ratings = {}
        
        # Recording state
        self.is_recording = False
        self.recorder = None
        
        # Initialize exercise-specific UI
        self.create_exercise_content()
        
        # Emit initial completeChanged to ensure buttons work
        self.completeChanged.emit()
    
    def create_content(self):
        """Create the exercise content."""
        # Exercise header
        self.create_exercise_header()
        
        # Recording controls
        self.create_recording_controls()
        
        # Analysis summary
        self.create_analysis_summary()
        
        # Clinician ratings
        self.create_clinician_ratings()
        
        # Add spacer
        self.add_spacer()
    
    def create_exercise_header(self):
        """Create exercise-specific header. Override in subclasses."""
        pass
    
    def create_exercise_content(self):
        """Create exercise-specific content. Override in subclasses."""
        pass
    
    def create_recording_controls(self):
        """Create recording controls panel."""
        # Recording panel
        recording_panel = Panel("Audio Recording")
        recording_layout = QVBoxLayout()
        
        # Instructions
        instructions_label = QLabel("Click Record to start recording, Stop to end, Play to review")
        instructions_label.setObjectName("InstructionsLabel")
        recording_layout.addWidget(instructions_label)
        
        # Control buttons
        controls_layout = QHBoxLayout()
        
        self.record_button = PrimaryButton("Record")
        self.record_button.clicked.connect(self.start_recording)
        self.record_button.setObjectName("recordButton")
        controls_layout.addWidget(self.record_button)
        
        self.stop_button = SecondaryButton("Stop")
        self.stop_button.clicked.connect(self.stop_recording)
        self.stop_button.setEnabled(False)
        self.stop_button.setObjectName("stopButton")
        controls_layout.addWidget(self.stop_button)
        
        self.play_button = SecondaryButton("Play")
        self.play_button.clicked.connect(self.play_recording)
        self.play_button.setEnabled(False)
        self.play_button.setObjectName("playButton")
        controls_layout.addWidget(self.play_button)
        
        # Microphone settings button
        self.mic_settings_button = MicrophoneSettingsButton()
        self.mic_settings_button.settings_changed.connect(self._on_mic_settings_changed)
        controls_layout.addWidget(self.mic_settings_button)
        
        recording_layout.addLayout(controls_layout)
        
        # Level meter
        self.level_meter = LevelMeter()
        recording_layout.addWidget(self.level_meter)
        
        # Recording status
        self.recording_status = QLabel("Ready to record")
        self.recording_status.setAlignment(Qt.AlignCenter)
        self.recording_status.setObjectName("RecordingStatus")
        recording_layout.addWidget(self.recording_status)
        
        recording_panel.add_layout(recording_layout)
        self.content_layout.addWidget(recording_panel)
    
    def create_analysis_summary(self):
        """Create collapsible analysis summary panel."""
        # Create content widget for the analysis
        analysis_content = QWidget()
        analysis_content.setObjectName("analysisContent")
        analysis_content.setStyleSheet("background-color: transparent;")
        
        content_layout = QVBoxLayout(analysis_content)
        content_layout.setContentsMargins(8, 8, 8, 8)
        content_layout.setSpacing(12)
        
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
            start_open=True  # Start expanded to show all analysis results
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
        content_layout.setContentsMargins(8, 8, 8, 8)
        content_layout.setSpacing(12)
        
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
            start_open=True  # Start expanded to show all rating sliders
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
        if self.is_recording:
            return
        
        self.is_recording = True
        self.recorder = AudioRecorder()
        
        # Connect recorder signals
        self.recorder.levelChanged.connect(self.level_meter.update_level)
        self.recorder.recordingFinished.connect(self.on_recording_finished)
        
        # Update UI
        self.record_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.play_button.setEnabled(False)
        self.recording_status.setText("Recording...")
        self.recording_status.setStyleSheet("color: #ff4444; font-weight: bold;")
        
        # Start recording
        self.recorder.start()
    
    def stop_recording(self):
        """Stop audio recording and any ongoing playback."""
        # Stop recording if active
        if self.is_recording and self.recorder:
            self.is_recording = False
            self.recorder.stop_recording()
            self.recorder.wait()
        
        # Stop playback if active
        if hasattr(self, 'is_playing') and self.is_playing:
            self.is_playing = False
            if hasattr(self, 'playback_thread') and self.playback_thread:
                self.playback_thread.stop_playback()
                self.playback_thread.wait()
            self.recording_status.setText("Playback stopped")
            self.recording_status.setStyleSheet("color: #ffaa44; font-weight: bold;")
        
        # Update UI
        self.record_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.play_button.setEnabled(self.audio_data is not None)
        
        if not (hasattr(self, 'is_playing') and self.is_playing):
            self.recording_status.setText("Recording complete")
            self.recording_status.setStyleSheet("color: #44ff44; font-weight: bold;")
        
        # Analyze audio
        self.analyze_audio()
    
    def play_recording(self):
        """Play recorded audio."""
        if self.audio_data is None:
            self.recording_status.setText("No recording to play")
            self.recording_status.setStyleSheet("color: #ffaa44; font-weight: bold;")
            return
        
        # Check if already playing
        if hasattr(self, 'is_playing') and self.is_playing:
            self.recording_status.setText("Already playing...")
            self.recording_status.setStyleSheet("color: #ffaa44; font-weight: bold;")
            return
        
        try:
            # Start real audio playback
            self.recording_status.setText("Playing recording...")
            self.recording_status.setStyleSheet("color: #4488ff; font-weight: bold;")
            
            # Update button states for playback
            self.record_button.setEnabled(False)
            self.stop_button.setEnabled(True)
            self.play_button.setEnabled(False)
            
            # Start playback in a separate thread
            self.is_playing = True
            self.playback_thread = AudioPlaybackThread(self.audio_data)
            self.playback_thread.playback_finished.connect(self.on_playback_finished)
            self.playback_thread.playback_error.connect(self.on_playback_error)
            self.playback_thread.start()
            
        except Exception as e:
            self.recording_status.setText(f"Playback error: {e}")
            self.recording_status.setStyleSheet("color: #ff4444; font-weight: bold;")
            print(f"Playback error: {e}")
            self.is_playing = False
    
    def on_recording_finished(self, audio_data: np.ndarray):
        """Handle recording finished."""
        self.audio_data = audio_data
        self.analyze_audio()
    
    def on_playback_finished(self):
        """Handle playback finished."""
        self.is_playing = False
        self.recording_status.setText("Playback complete")
        self.recording_status.setStyleSheet("color: #44ff44; font-weight: bold;")
        
        # Update button states after playback
        self.record_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.play_button.setEnabled(True)
    
    def on_playback_error(self, error_message):
        """Handle playback error."""
        self.is_playing = False
        self.recording_status.setText(f"Playback error: {error_message}")
        self.recording_status.setStyleSheet("color: #ff4444; font-weight: bold;")
        print(f"Playback error: {error_message}")
        
        # Update button states after error
        self.record_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.play_button.setEnabled(True)
    
    def analyze_audio(self):
        """Analyze recorded audio."""
        if self.audio_data is None:
            return
        
        # Simulate analysis
        self.analysis_status.setText("Analyzing audio...")
        
        # Perform analysis (simulated)
        QTimer.singleShot(1000, self.complete_analysis)
    
    def complete_analysis(self):
        """Complete audio analysis."""
        if self.audio_data is None:
            return
        
        # Simulate analysis results
        duration = len(self.audio_data) / 44100  # Assuming 44.1kHz sample rate
        rms_level = np.sqrt(np.mean(self.audio_data**2))
        peak_level = np.max(np.abs(self.audio_data))
        
        # Calculate basic metrics
        self.analysis_results = {
            'duration': duration,
            'rms_level': rms_level,
            'peak_level': peak_level,
            'sample_rate': 44100,
            'samples': len(self.audio_data)
        }
        
        # Update analysis display
        analysis_text = f"""Analysis Results:
Duration: {duration:.2f} seconds
RMS Level: {rms_level:.3f}
Peak Level: {peak_level:.3f}
Sample Rate: 44.1 kHz
Samples: {len(self.audio_data):,}"""
        
        self.analysis_display.setPlainText(analysis_text)
        self.analysis_status.setText("Analysis complete")
        self.analysis_status.setStyleSheet("color: #44ff44; font-weight: bold;")
        
        # Update step data
        self.update_step_data()
    
    def update_rating(self, key: str, value: int):
        """Update clinician rating."""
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
    
    def load_step_data(self):
        """Load step data from session."""
        if 'exercises' in self.session_data and self.exercise_type in self.session_data['exercises']:
            data = self.session_data['exercises'][self.exercise_type]
            
            # Load analysis results
            if 'analysis_results' in data:
                self.analysis_results = data['analysis_results']
                self.update_analysis_display()
            
            # Load clinician ratings
            if 'clinician_ratings' in data:
                self.clinician_ratings = data['clinician_ratings']
                self.update_rating_sliders()
    
    def update_analysis_display(self):
        """Update analysis display with loaded data."""
        if not self.analysis_results:
            return
        
        analysis_text = f"""Analysis Results:
Duration: {self.analysis_results.get('duration', 0):.2f} seconds
RMS Level: {self.analysis_results.get('rms_level', 0):.3f}
Peak Level: {self.analysis_results.get('peak_level', 0):.3f}
Sample Rate: {self.analysis_results.get('sample_rate', 44100)} Hz
Samples: {self.analysis_results.get('samples', 0):,}"""
        
        self.analysis_display.setPlainText(analysis_text)
        self.analysis_status.setText("Analysis loaded")
        self.analysis_status.setStyleSheet("color: #44ff44; font-weight: bold;")
    
    def update_rating_sliders(self):
        """Update rating sliders with loaded data."""
        for key, slider in self.rating_sliders.items():
            if key in self.clinician_ratings:
                slider.setValue(self.clinician_ratings[key])
    
    def validate_step(self) -> bool:
        """Validate step completion."""
        return (hasattr(self, 'audio_data') and self.audio_data is not None and 
                hasattr(self, 'clinician_ratings') and len(self.clinician_ratings) > 0)
    
    def _on_mic_settings_changed(self, settings):
        """Handle microphone settings changes."""
        print(f"Exercise step: Microphone settings changed - {settings}")
        # The global manager already handles the changes, so we just need to
        # update our audio monitoring to reflect the new settings
        if hasattr(self, 'mic_settings_button'):
            self.mic_settings_button.update_button_status()
    
    def cleanup(self):
        """Cleanup exercise resources."""
        if self.recorder and self.recorder.isRunning():
            self.recorder.stop_recording()
            self.recorder.wait()
        if hasattr(self, 'mic_settings_button'):
            self.mic_settings_button.cleanup()
