#!/usr/bin/env python3
"""
Core API for Voice Analysis Tool

This module provides a clean, UI-agnostic API for all voice analysis functionality.
It serves as the single entry point for all business logic operations.
"""

import os
import sys
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
import json
import uuid

# Add core directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Core imports
from .audio.recorder import AudioRecorder
from .audio.player import AudioPlayer
from .audio.recording_utils import SimpleRecorder, generate_filename
from .audio.playback_utils import SimplePlayback
from .analysis.voice_analyzer import VoiceAnalyzer
from .analysis.psychoacoustic_analyzer import analyze_audio
from .analysis.fast_analysis_engine import FastAnalysisEngine
from .analysis.voice_validation import VoiceValidator, VoiceDetectionPrompt
from .session.session_manager import SessionManager
from .session.session_data import Session, ExerciseData
from .report.clinical_report_generator import generate_clinical_summary
from .clinical.workflow_integration import ClinicalWorkflowManager
from .security.privacy_manager import PrivacyManager, SecurityConfig


class VoiceAnalysisAPI:
    """
    Main API class for Voice Analysis Tool.
    
    This class provides a clean interface to all core functionality,
    making it easy to use from both GUI and CLI applications.
    """
    
    def __init__(self, data_dir: str = "data"):
        """Initialize the API with optional data directory."""
        self.data_dir = data_dir
        self.ensure_data_directory()
        
        # Initialize core components
        self.recorder = AudioRecorder()
        self.player = AudioPlayer()
        self.playback = SimplePlayback()
        self.analyzer = VoiceAnalyzer()
        self.session_manager = SessionManager()
        self.fast_analyzer = FastAnalysisEngine()
        self.validator = VoiceValidator()
        self.clinical_manager = ClinicalWorkflowManager()
        self.privacy_manager = PrivacyManager()
        
        # Current session state
        self.current_session: Optional[Session] = None
        self.is_recording = False
        self.recording_exercise: Optional[str] = None
        
    def ensure_data_directory(self):
        """Ensure data directory exists."""
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(os.path.join(self.data_dir, "sessions"), exist_ok=True)
        os.makedirs(os.path.join(self.data_dir, "recordings"), exist_ok=True)
        os.makedirs(os.path.join(self.data_dir, "reports"), exist_ok=True)
    
    # Session Management
    def create_session(self, patient_name: str = "", patient_id: str = "") -> str:
        """Create a new voice analysis session."""
        self.current_session = Session(patient_name, patient_id)
        return self.current_session.session_id
    
    def get_current_session(self) -> Optional[Session]:
        """Get the current active session."""
        return self.current_session
    
    def save_session(self, session_id: Optional[str] = None) -> bool:
        """Save the current session to disk."""
        if not self.current_session:
            return False
        
        if session_id:
            self.current_session.session_id = session_id
            
        return self.session_manager.save_session(self.current_session)
    
    def load_session(self, session_id: str) -> bool:
        """Load a session by ID."""
        session = self.session_manager.load_session(session_id)
        if session:
            self.current_session = session
            return True
        return False
    
    def list_sessions(self) -> List[Dict[str, Any]]:
        """List all available sessions."""
        return self.session_manager.list_sessions()
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a session."""
        return self.session_manager.delete_session(session_id)
    
    # Audio Recording
    def start_recording(self, exercise_name: str) -> bool:
        """Start recording audio for an exercise."""
        if self.is_recording:
            return False
        
        if not self.current_session:
            return False
        
        try:
            # Generate filename
            filename = generate_filename(exercise_name)
            filepath = os.path.join(self.data_dir, "recordings", filename)
            
            # Start recording
            self.recorder.start_recording(filepath)
            self.is_recording = True
            self.recording_exercise = exercise_name
            
            return True
        except Exception as e:
            print(f"Error starting recording: {e}")
            return False
    
    def stop_recording(self) -> Optional[str]:
        """Stop recording and return the file path."""
        if not self.is_recording:
            return None
        
        try:
            filepath = self.recorder.stop_recording()
            self.is_recording = False
            
            if self.current_session and self.recording_exercise:
                # Update session with audio file
                self.current_session.set_exercise_audio(self.recording_exercise, filepath)
            
            exercise = self.recording_exercise
            self.recording_exercise = None
            
            return filepath
        except Exception as e:
            print(f"Error stopping recording: {e}")
            return None
    
    def is_recording_active(self) -> bool:
        """Check if recording is currently active."""
        return self.is_recording
    
    # Audio Playback
    def play_audio(self, filepath: str) -> bool:
        """Play an audio file."""
        try:
            if os.path.exists(filepath):
                self.player.play_file(filepath)
                return True
            return False
        except Exception as e:
            print(f"Error playing audio: {e}")
            return False
    
    def stop_playback(self):
        """Stop audio playback."""
        self.player.stop()
    
    def is_playing(self) -> bool:
        """Check if audio is currently playing."""
        return self.player.is_playing()
    
    # Voice Analysis
    def analyze_audio(self, filepath: str, exercise_name: str, analysis_type: str = "standard") -> Dict[str, Any]:
        """Analyze an audio file."""
        if not os.path.exists(filepath):
            return {"error": "Audio file not found"}
        
        try:
            # Validate recording quality
            validation_result = self.validator.validate_recording_from_file(filepath)
            if not validation_result.is_valid:
                return {
                    "error": "Recording quality issues",
                    "issues": validation_result.issues,
                    "analysis": None
                }
            
            # Perform analysis based on type
            if analysis_type == "standard":
                results = self.analyzer.analyze_file(filepath)
            elif analysis_type == "fast":
                results = self.fast_analyzer.analyze_file(filepath)
            elif analysis_type == "psychoacoustic":
                results = analyze_audio(filepath)
            else:
                results = self.analyzer.analyze_file(filepath)
            
            # Update session with results
            if self.current_session:
                self.current_session.set_exercise_analysis(exercise_name, results)
            
            return {
                "success": True,
                "analysis": results,
                "validation": validation_result
            }
            
        except Exception as e:
            return {"error": f"Analysis failed: {str(e)}"}
    
    def get_exercise_analysis(self, exercise_name: str) -> Optional[Dict[str, Any]]:
        """Get analysis results for an exercise."""
        if not self.current_session or exercise_name not in self.current_session.exercises:
            return None
        
        return self.current_session.exercises[exercise_name].analysis_results
    
    def set_exercise_ratings(self, exercise_name: str, ratings: Dict[str, Any]) -> bool:
        """Set clinician ratings for an exercise."""
        if not self.current_session or exercise_name not in self.current_session.exercises:
            return False
        
        self.current_session.set_exercise_ratings(exercise_name, ratings)
        return True
    
    def get_exercise_ratings(self, exercise_name: str) -> Optional[Dict[str, Any]]:
        """Get clinician ratings for an exercise."""
        if not self.current_session or exercise_name not in self.current_session.exercises:
            return None
        
        return self.current_session.exercises[exercise_name].clinician_ratings
    
    # Report Generation
    def generate_report(self, session_id: Optional[str] = None, format: str = "pdf") -> Optional[str]:
        """Generate a report for a session."""
        session = self.current_session
        if session_id:
            session = self.session_manager.load_session(session_id)
        
        if not session:
            return None
        
        try:
            if format == "pdf":
                return generate_clinical_summary(session, output_dir=self.data_dir)
            elif format == "json":
                return self._export_session_json(session)
            elif format == "csv":
                return self._export_session_csv(session)
            else:
                return None
        except Exception as e:
            print(f"Error generating report: {e}")
            return None
    
    def _export_session_json(self, session: Session) -> str:
        """Export session as JSON."""
        filepath = os.path.join(self.data_dir, "reports", f"session_{session.session_id}.json")
        with open(filepath, 'w') as f:
            json.dump(session.to_dict(), f, indent=2, default=str)
        return filepath
    
    def _export_session_csv(self, session: Session) -> str:
        """Export session as CSV."""
        filepath = os.path.join(self.data_dir, "reports", f"session_{session.session_id}.csv")
        # Implementation would convert session data to CSV format
        return filepath
    
    # Clinical Workflow
    def get_clinical_workflow_status(self) -> Dict[str, Any]:
        """Get current clinical workflow status."""
        return self.clinical_manager.get_workflow_status()
    
    def update_clinical_workflow(self, step: str, data: Dict[str, Any]) -> bool:
        """Update clinical workflow step."""
        return self.clinical_manager.update_workflow_step(step, data)
    
    # Privacy and Security
    def get_privacy_status(self) -> Dict[str, Any]:
        """Get privacy and security status."""
        return self.privacy_manager.get_status()
    
    def configure_privacy(self, config: Dict[str, Any]) -> bool:
        """Configure privacy settings."""
        return self.privacy_manager.configure(config)
    
    # Utility Methods
    def get_supported_exercises(self) -> List[str]:
        """Get list of supported exercise types."""
        return ['glissando', 'core_tone', 'song', 'improvisation']
    
    def get_analysis_types(self) -> List[str]:
        """Get list of supported analysis types."""
        return ['standard', 'fast', 'psychoacoustic']
    
    def get_export_formats(self) -> List[str]:
        """Get list of supported export formats."""
        return ['pdf', 'json', 'csv']
    
    def cleanup(self):
        """Clean up resources."""
        if self.is_recording:
            self.stop_recording()
        self.stop_playback()
        # Add any other cleanup needed


# Convenience functions for easy access
def create_api(data_dir: str = "data") -> VoiceAnalysisAPI:
    """Create a new VoiceAnalysisAPI instance."""
    return VoiceAnalysisAPI(data_dir)


def get_version() -> str:
    """Get the current version of the Voice Analysis Tool."""
    return "1.0.0"


def get_system_info() -> Dict[str, Any]:
    """Get system information and capabilities."""
    return {
        "version": get_version(),
        "supported_exercises": ['glissando', 'core_tone', 'song', 'improvisation'],
        "analysis_types": ['standard', 'fast', 'psychoacoustic'],
        "export_formats": ['pdf', 'json', 'csv'],
        "platform": sys.platform,
        "python_version": sys.version
    }
