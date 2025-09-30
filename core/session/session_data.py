"""
Session Data Model

This module provides data structures and utilities for managing voice analysis sessions,
including patient information, exercise data, analysis results, and clinician ratings.
"""

import json
import os
from datetime import datetime
from typing import Dict, Optional, Any, List
import uuid


class ExerciseData:
    """Data structure for a single exercise within a session."""
    
    def __init__(self, exercise_name: str):
        self.exercise_name = exercise_name
        self.audio_file_path = None
        self.recording_timestamp = None
        self.analysis_results = {}
        self.clinician_ratings = {}
        self.notes = ""
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert exercise data to dictionary."""
        return {
            'exercise_name': self.exercise_name,
            'audio_file_path': self.audio_file_path,
            'recording_timestamp': self.recording_timestamp,
            'analysis_results': self.analysis_results,
            'clinician_ratings': self.clinician_ratings,
            'notes': self.notes
        }
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ExerciseData':
        """Create ExerciseData from dictionary."""
        exercise = cls(data['exercise_name'])
        exercise.audio_file_path = data.get('audio_file_path')
        exercise.recording_timestamp = data.get('recording_timestamp')
        exercise.analysis_results = data.get('analysis_results', {})
        exercise.clinician_ratings = data.get('clinician_ratings', {})
        exercise.notes = data.get('notes', "")
        return exercise


class Session:
    """Main session data structure for voice analysis sessions."""
    
    def __init__(self, patient_name: str = "", patient_id: str = ""):
        self.session_id = str(uuid.uuid4())
        self.patient_name = patient_name
        self.patient_id = patient_id
        self.session_date = datetime.now()
        self.session_notes = ""
        self.exercises = {}
        self.created_timestamp = datetime.now()
        self.modified_timestamp = datetime.now()
        
        # Initialize exercise data structures
        self.exercises = {
            'glissando': ExerciseData('glissando'),
            'core_tone': ExerciseData('core_tone'),
            'song': ExerciseData('song'),
            'improvisation': ExerciseData('improvisation')
        }
        
    def set_patient_info(self, name: str, patient_id: str = ""):
        """Set patient information."""
        self.patient_name = name
        self.patient_id = patient_id
        self.modified_timestamp = datetime.now()
        
    def set_exercise_audio(self, exercise_name: str, audio_file_path: str):
        """Set audio file path for an exercise."""
        if exercise_name in self.exercises:
            self.exercises[exercise_name].audio_file_path = audio_file_path
            self.exercises[exercise_name].recording_timestamp = datetime.now()
            self.modified_timestamp = datetime.now()
            
    def set_exercise_analysis(self, exercise_name: str, analysis_results: Dict[str, Any]):
        """Set analysis results for an exercise."""
        if exercise_name in self.exercises:
            self.exercises[exercise_name].analysis_results = analysis_results.copy()
            self.modified_timestamp = datetime.now()
            
    def set_exercise_ratings(self, exercise_name: str, ratings: Dict[str, Any]):
        """Set clinician ratings for an exercise."""
        if exercise_name in self.exercises:
            self.exercises[exercise_name].clinician_ratings = ratings.copy()
            self.modified_timestamp = datetime.now()
            
    def set_exercise_notes(self, exercise_name: str, notes: str):
        """Set notes for an exercise."""
        if exercise_name in self.exercises:
            self.exercises[exercise_name].notes = notes
            self.modified_timestamp = datetime.now()
            
    def set_session_notes(self, notes: str):
        """Set general session notes."""
        self.session_notes = notes
        self.modified_timestamp = datetime.now()
        
    def get_exercise_data(self, exercise_name: str) -> Optional[ExerciseData]:
        """Get exercise data for a specific exercise."""
        return self.exercises.get(exercise_name)
        
    def has_exercise_data(self, exercise_name: str) -> bool:
        """Check if exercise has any data (audio, analysis, or ratings)."""
        if exercise_name not in self.exercises:
            return False
            
        exercise = self.exercises[exercise_name]
        return (exercise.audio_file_path is not None or 
                bool(exercise.analysis_results) or 
                bool(exercise.clinician_ratings))
        
    def get_completed_exercises(self) -> List[str]:
        """Get list of exercises that have data."""
        return [name for name, exercise in self.exercises.items() 
                if self.has_exercise_data(name)]
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert session to dictionary for JSON serialization."""
        return {
            'session_id': self.session_id,
            'patient_name': self.patient_name,
            'patient_id': self.patient_id,
            'session_date': self.session_date.isoformat(),
            'session_notes': self.session_notes,
            'created_timestamp': self.created_timestamp.isoformat(),
            'modified_timestamp': self.modified_timestamp.isoformat(),
            'exercises': {
                name: exercise.to_dict() 
                for name, exercise in self.exercises.items()
            }
        }
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Session':
        """Create Session from dictionary."""
        session = cls(
            patient_name=data.get('patient_name', ''),
            patient_id=data.get('patient_id', '')
        )
        session.session_id = data.get('session_id', str(uuid.uuid4()))
        session.session_notes = data.get('session_notes', '')
        
        # Parse timestamps
        if 'session_date' in data:
            session.session_date = datetime.fromisoformat(data['session_date'])
        if 'created_timestamp' in data:
            session.created_timestamp = datetime.fromisoformat(data['created_timestamp'])
        if 'modified_timestamp' in data:
            session.modified_timestamp = datetime.fromisoformat(data['modified_timestamp'])
            
        # Parse exercises
        exercises_data = data.get('exercises', {})
        for name, exercise_data in exercises_data.items():
            if name in session.exercises:
                session.exercises[name] = ExerciseData.from_dict(exercise_data)
                
        return session
        
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of the session for quick overview."""
        completed_exercises = self.get_completed_exercises()
        
        summary = {
            'session_id': self.session_id,
            'patient_name': self.patient_name,
            'patient_id': self.patient_id,
            'session_date': self.session_date.isoformat(),
            'completed_exercises': completed_exercises,
            'exercise_count': len(completed_exercises),
            'has_analysis': any(
                bool(exercise.analysis_results) 
                for exercise in self.exercises.values()
            ),
            'has_ratings': any(
                bool(exercise.clinician_ratings) 
                for exercise in self.exercises.values()
            )
        }
        
        return summary
        
    def export_to_csv(self) -> str:
        """Export session data to CSV format for external analysis."""
        import csv
        import io
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        header = [
            'Session ID', 'Patient Name', 'Patient ID', 'Session Date',
            'Exercise', 'Audio File', 'Recording Time',
            'Mean F0', 'F0 Range', 'F0 Semitones', 'Voicing Ratio',
            'Mean Intensity', 'Max Intensity', 'Intensity Range',
            'Jitter', 'Shimmer', 'Quality Score',
            'Spectral Centroid', 'Spectral Rolloff', 'Zero Crossing Rate',
            'F1', 'F2', 'F3', 'F4',
            'Pitch Category', 'Voice Quality', 'Brightness',
            'Loudness Rating', 'Richness Rating', 'Breathiness Rating', 'Stability Rating',
            'Resonance Placement', 'Notes'
        ]
        writer.writerow(header)
        
        # Write data for each exercise
        for exercise_name, exercise in self.exercises.items():
            if not self.has_exercise_data(exercise_name):
                continue
                
            analysis = exercise.analysis_results
            ratings = exercise.clinician_ratings
            classification = analysis.get('classification', {})
            
            row = [
                self.session_id,
                self.patient_name,
                self.patient_id,
                self.session_date.isoformat(),
                exercise_name,
                exercise.audio_file_path or '',
                exercise.recording_timestamp.isoformat() if exercise.recording_timestamp else '',
                
                # Analysis results
                analysis.get('mean_f0', ''),
                analysis.get('f0_range', ''),
                analysis.get('f0_semitones', ''),
                analysis.get('voicing_ratio', ''),
                analysis.get('mean_intensity', ''),
                analysis.get('max_intensity', ''),
                analysis.get('intensity_range', ''),
                analysis.get('jitter_local', ''),
                analysis.get('shimmer_local', ''),
                analysis.get('quality_score', ''),
                analysis.get('spectral_centroid', ''),
                analysis.get('spectral_rolloff', ''),
                analysis.get('zero_crossing_rate', ''),
                analysis.get('F1', ''),
                analysis.get('F2', ''),
                analysis.get('F3', ''),
                analysis.get('F4', ''),
                classification.get('pitch_category', ''),
                classification.get('quality', ''),
                classification.get('brightness', ''),
                
                # Clinician ratings
                ratings.get('loudness', ''),
                ratings.get('richness', ''),
                ratings.get('breathiness_tension', ''),
                ratings.get('stability', ''),
                ratings.get('resonance', ''),
                exercise.notes
            ]
            writer.writerow(row)
            
        return output.getvalue()


def save_session(session: Session, filename: str) -> bool:
    """
    Save session data to JSON file.
    
    Args:
        session: Session object to save
        filename: Path to save the session file
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        # Convert session to dictionary
        session_data = session.to_dict()
        
        # Write to JSON file with custom JSON encoder for datetime objects
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2, ensure_ascii=False, default=str)
            
        return True
        
    except Exception as e:
        print(f"Error saving session: {e}")
        return False


def load_session(filename: str) -> Optional[Session]:
    """
    Load session data from JSON file.
    
    Args:
        filename: Path to the session file
        
    Returns:
        Session object if successful, None otherwise
    """
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            session_data = json.load(f)
            
        return Session.from_dict(session_data)
        
    except Exception as e:
        print(f"Error loading session: {e}")
        return None


def generate_session_filename(patient_name: str = "", base_dir: str = "sessions") -> str:
    """
    Generate a unique filename for a session.
    
    Args:
        patient_name: Name of the patient
        base_dir: Base directory for sessions
        
    Returns:
        str: Generated filename path
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    if patient_name:
        # Clean patient name for filename
        clean_name = "".join(c for c in patient_name if c.isalnum() or c in (' ', '-', '_')).strip()
        clean_name = clean_name.replace(' ', '_')
        filename = f"session_{clean_name}_{timestamp}.json"
    else:
        filename = f"session_{timestamp}.json"
        
    return os.path.join(base_dir, filename)


def list_sessions(sessions_dir: str = "sessions") -> List[Dict[str, Any]]:
    """
    List all available sessions in a directory.
    
    Args:
        sessions_dir: Directory containing session files
        
    Returns:
        List of session summary dictionaries
    """
    sessions = []
    
    if not os.path.exists(sessions_dir):
        return sessions
        
    try:
        for filename in os.listdir(sessions_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(sessions_dir, filename)
                session = load_session(filepath)
                if session:
                    summary = session.get_summary()
                    summary['filename'] = filepath
                    sessions.append(summary)
                    
        # Sort by session date (newest first)
        sessions.sort(key=lambda x: x['session_date'], reverse=True)
        
    except Exception as e:
        print(f"Error listing sessions: {e}")
        
    return sessions
