"""
Session Management Module

This module handles session creation, management, and persistence.
Sessions contain recordings, analysis results, and metadata.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
import uuid

# Import the new session data model
from .session_data import Session as NewSession, ExerciseData, save_session, load_session, generate_session_filename, list_sessions


class Recording:
    """Represents a single audio recording with metadata."""
    
    def __init__(self, audio_data=None, sample_rate=44100, name="", notes=""):
        """
        Initialize a recording.
        
        Args:
            audio_data: Audio data as numpy array
            sample_rate: Sample rate in Hz
            name: Human-readable name for the recording
            notes: Additional notes about the recording
        """
        self.id = str(uuid.uuid4())
        self.timestamp = datetime.now()
        self.audio_data = audio_data
        self.sample_rate = sample_rate
        self.name = name or f"Recording {self.timestamp.strftime('%H:%M:%S')}"
        self.notes = notes
        self.duration = len(audio_data) / sample_rate if audio_data is not None else 0
        self.analysis_results = None
        self.file_path = None
        
    def to_dict(self):
        """Convert recording to dictionary for serialization."""
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'sample_rate': self.sample_rate,
            'name': self.name,
            'notes': self.notes,
            'duration': self.duration,
            'analysis_results': self.analysis_results,
            'file_path': self.file_path
        }
        
    @classmethod
    def from_dict(cls, data):
        """Create recording from dictionary."""
        recording = cls()
        recording.id = data['id']
        recording.timestamp = datetime.fromisoformat(data['timestamp'])
        recording.sample_rate = data['sample_rate']
        recording.name = data['name']
        recording.notes = data['notes']
        recording.duration = data['duration']
        recording.analysis_results = data.get('analysis_results')
        recording.file_path = data.get('file_path')
        return recording


class Session:
    """Represents a voice analysis session with multiple recordings."""
    
    def __init__(self, name="", description="", patient_id=""):
        """
        Initialize a session.
        
        Args:
            name: Session name
            description: Session description
            patient_id: Patient or subject identifier
        """
        self.id = str(uuid.uuid4())
        self.name = name or f"Session {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        self.description = description
        self.patient_id = patient_id
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.recordings = []
        self.session_notes = ""
        self.tags = []
        
    def add_recording(self, recording: Recording):
        """Add a recording to the session."""
        self.recordings.append(recording)
        self.updated_at = datetime.now()
        
    def remove_recording(self, recording_id: str):
        """Remove a recording from the session."""
        self.recordings = [r for r in self.recordings if r.id != recording_id]
        self.updated_at = datetime.now()
        
    def get_recording(self, recording_id: str) -> Optional[Recording]:
        """Get a recording by ID."""
        for recording in self.recordings:
            if recording.id == recording_id:
                return recording
        return None
        
    def get_recordings_by_name(self, name: str) -> List[Recording]:
        """Get recordings by name (partial match)."""
        return [r for r in self.recordings if name.lower() in r.name.lower()]
        
    def to_dict(self):
        """Convert session to dictionary for serialization."""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'patient_id': self.patient_id,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'recordings': [r.to_dict() for r in self.recordings],
            'session_notes': self.session_notes,
            'tags': self.tags
        }
        
    @classmethod
    def from_dict(cls, data):
        """Create session from dictionary."""
        session = cls()
        session.id = data['id']
        session.name = data['name']
        session.description = data['description']
        session.patient_id = data['patient_id']
        session.created_at = datetime.fromisoformat(data['created_at'])
        session.updated_at = datetime.fromisoformat(data['updated_at'])
        session.recordings = [Recording.from_dict(r) for r in data['recordings']]
        session.session_notes = data.get('session_notes', '')
        session.tags = data.get('tags', [])
        return session


class SessionManager:
    """Manages voice analysis sessions."""
    
    def __init__(self, sessions_dir="sessions", recordings_dir="recordings"):
        """
        Initialize the session manager.
        
        Args:
            sessions_dir: Directory to store session files
            recordings_dir: Directory to store audio files
        """
        self.sessions_dir = sessions_dir
        self.recordings_dir = recordings_dir
        
        # Create directories if they don't exist
        os.makedirs(sessions_dir, exist_ok=True)
        os.makedirs(recordings_dir, exist_ok=True)
        
        # Load existing sessions
        self.sessions = {}
        self.load_all_sessions()
        
    def create_session(self, name="", description="", patient_id="") -> Session:
        """Create a new session."""
        session = Session(name, description, patient_id)
        self.sessions[session.id] = session
        return session
        
    def get_session(self, session_id: str) -> Optional[Session]:
        """Get a session by ID."""
        return self.sessions.get(session_id)
        
    def get_all_sessions(self) -> List[Session]:
        """Get all sessions."""
        return list(self.sessions.values())
        
    def get_sessions_by_patient(self, patient_id: str) -> List[Session]:
        """Get sessions for a specific patient."""
        return [s for s in self.sessions.values() if s.patient_id == patient_id]
        
    def get_sessions_by_tag(self, tag: str) -> List[Session]:
        """Get sessions with a specific tag."""
        return [s for s in self.sessions.values() if tag in s.tags]
        
    def save_session(self, session: Session, file_path: Optional[str] = None) -> str:
        """
        Save a session to file.
        
        Args:
            session: Session to save
            file_path: Optional custom file path
            
        Returns:
            str: Path to saved file
        """
        if file_path is None:
            file_path = os.path.join(self.sessions_dir, f"{session.id}.json")
            
        # Ensure directory exists
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # Save session data
        with open(file_path, 'w') as f:
            json.dump(session.to_dict(), f, indent=2)
            
        # Update in-memory sessions
        self.sessions[session.id] = session
        
        return file_path
        
    def load_session(self, file_path: str) -> Session:
        """
        Load a session from file.
        
        Args:
            file_path: Path to session file
            
        Returns:
            Session: Loaded session
        """
        with open(file_path, 'r') as f:
            data = json.load(f)
            
        session = Session.from_dict(data)
        self.sessions[session.id] = session
        
        return session
        
    def load_all_sessions(self):
        """Load all sessions from the sessions directory."""
        if not os.path.exists(self.sessions_dir):
            return
            
        for filename in os.listdir(self.sessions_dir):
            if filename.endswith('.json'):
                file_path = os.path.join(self.sessions_dir, filename)
                try:
                    self.load_session(file_path)
                except Exception as e:
                    print(f"Error loading session {filename}: {e}")
                    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session.
        
        Args:
            session_id: ID of session to delete
            
        Returns:
            bool: True if deleted successfully
        """
        if session_id not in self.sessions:
            return False
            
        session = self.sessions[session_id]
        
        # Delete associated audio files
        for recording in session.recordings:
            if recording.file_path and os.path.exists(recording.file_path):
                try:
                    os.remove(recording.file_path)
                except Exception as e:
                    print(f"Error deleting audio file {recording.file_path}: {e}")
                    
        # Delete session file
        session_file = os.path.join(self.sessions_dir, f"{session_id}.json")
        if os.path.exists(session_file):
            try:
                os.remove(session_file)
            except Exception as e:
                print(f"Error deleting session file {session_file}: {e}")
                
        # Remove from memory
        del self.sessions[session_id]
        
        return True
        
    def export_session_csv(self, session: Session, file_path: str) -> str:
        """
        Export session data to CSV.
        
        Args:
            session: Session to export
            file_path: Output CSV file path
            
        Returns:
            str: Path to exported file
        """
        import csv
        
        with open(file_path, 'w', newline='') as f:
            writer = csv.writer(f)
            
            # Write header
            writer.writerow([
                'Session ID', 'Session Name', 'Patient ID', 'Created At',
                'Recording ID', 'Recording Name', 'Duration', 'Sample Rate',
                'Analysis Timestamp', 'Notes'
            ])
            
            # Write data
            for recording in session.recordings:
                writer.writerow([
                    session.id, session.name, session.patient_id,
                    session.created_at.isoformat(),
                    recording.id, recording.name, recording.duration,
                    recording.sample_rate,
                    recording.timestamp.isoformat(),
                    recording.notes
                ])
                
        return file_path
        
    def export_session_json(self, session: Session, file_path: str) -> str:
        """
        Export session data to JSON.
        
        Args:
            session: Session to export
            file_path: Output JSON file path
            
        Returns:
            str: Path to exported file
        """
        with open(file_path, 'w') as f:
            json.dump(session.to_dict(), f, indent=2)
            
        return file_path
        
    def get_session_statistics(self) -> Dict[str, Any]:
        """Get statistics about all sessions."""
        total_sessions = len(self.sessions)
        total_recordings = sum(len(s.recordings) for s in self.sessions.values())
        
        # Get unique patients
        patients = set(s.patient_id for s in self.sessions.values() if s.patient_id)
        
        # Get date range
        if self.sessions:
            dates = [s.created_at for s in self.sessions.values()]
            earliest = min(dates)
            latest = max(dates)
        else:
            earliest = latest = None
            
        return {
            'total_sessions': total_sessions,
            'total_recordings': total_recordings,
            'unique_patients': len(patients),
            'date_range': {
                'earliest': earliest.isoformat() if earliest else None,
                'latest': latest.isoformat() if latest else None
            },
            'average_recordings_per_session': total_recordings / total_sessions if total_sessions > 0 else 0
        }
        
    def search_sessions(self, query: str) -> List[Session]:
        """
        Search sessions by name, description, or patient ID.
        
        Args:
            query: Search query
            
        Returns:
            List[Session]: Matching sessions
        """
        query = query.lower()
        results = []
        
        for session in self.sessions.values():
            if (query in session.name.lower() or
                query in session.description.lower() or
                query in session.patient_id.lower()):
                results.append(session)
                
        return results
        
    # Enhanced session management methods using the new data model
    
    def create_enhanced_session(self, patient_name: str = "", patient_id: str = "") -> NewSession:
        """Create a new enhanced session with the new data model."""
        return NewSession(patient_name, patient_id)
        
    def save_enhanced_session(self, session: NewSession, filename: str = None) -> str:
        """Save an enhanced session to file."""
        if filename is None:
            filename = generate_session_filename(session.patient_name)
            
        if save_session(session, filename):
            return filename
        else:
            raise Exception(f"Failed to save session to {filename}")
            
    def load_enhanced_session(self, filename: str) -> Optional[NewSession]:
        """Load an enhanced session from file."""
        return load_session(filename)
        
    def list_enhanced_sessions(self) -> List[Dict[str, Any]]:
        """List all available enhanced sessions."""
        return list_sessions(self.sessions_dir)
        
    def get_session_summary(self, session: NewSession) -> Dict[str, Any]:
        """Get a summary of an enhanced session."""
        return session.get_summary()
        
    def export_session_to_csv(self, session: NewSession, filename: str = None) -> str:
        """Export an enhanced session to CSV format."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            patient_name = session.patient_name or "Unknown"
            clean_name = "".join(c for c in patient_name if c.isalnum() or c in (' ', '-', '_')).strip()
            clean_name = clean_name.replace(' ', '_')
            filename = os.path.join(self.sessions_dir, f"export_{clean_name}_{timestamp}.csv")
            
        csv_data = session.export_to_csv()
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(csv_data)
            
        return filename
