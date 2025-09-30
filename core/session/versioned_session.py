"""
Versioned Session Data Structure System

This module provides a flexible, versioned session data structure that can
evolve over time while maintaining backward compatibility with older session files.
"""

import json
import os
from typing import Dict, List, Any, Optional, Union, Callable
from dataclasses import dataclass, asdict, field
from datetime import datetime
from enum import Enum
import uuid
import copy


class SessionVersion(Enum):
    """Supported session data versions."""
    V1_0 = "1.0"  # Initial version
    V1_1 = "1.1"  # Added exercise metadata
    V1_2 = "1.2"  # Added analysis configuration
    V1_3 = "1.3"  # Added VOIAS integration
    V2_0 = "2.0"  # Major restructure with modular exercises
    CURRENT = V2_0


@dataclass
class ExerciseMetadata:
    """Metadata for a specific exercise within a session."""
    exercise_type: str
    display_name: str
    description: str
    version: str = "1.0"
    template_name: Optional[str] = None
    custom_settings: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    modified_at: datetime = field(default_factory=datetime.now)


@dataclass
class RecordingData:
    """Data for a single recording."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    file_path: str = ""
    duration: float = 0.0
    sample_rate: int = 44100
    channels: int = 1
    created_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AnalysisData:
    """Analysis results for a recording."""
    recording_id: str
    analysis_type: str = "standard"
    metrics: Dict[str, Any] = field(default_factory=dict)
    configuration: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    processing_time: float = 0.0
    version: str = "1.0"


@dataclass
class ExerciseSession:
    """Data for a single exercise session."""
    exercise_metadata: ExerciseMetadata
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    recordings: List[RecordingData] = field(default_factory=list)
    analyses: List[AnalysisData] = field(default_factory=list)
    notes: str = ""
    rating: Optional[float] = None
    created_at: datetime = field(default_factory=datetime.now)
    modified_at: datetime = field(default_factory=datetime.now)
    custom_data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PatientInfo:
    """Patient information."""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    age: Optional[int] = None
    gender: Optional[str] = None
    diagnosis: Optional[str] = None
    notes: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    custom_fields: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SessionData:
    """Complete session data structure."""
    version: str = SessionVersion.CURRENT.value
    session_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    patient_info: PatientInfo = field(default_factory=PatientInfo)
    exercises: List[ExerciseSession] = field(default_factory=list)
    global_settings: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    modified_at: datetime = field(default_factory=datetime.now)
    tags: List[str] = field(default_factory=list)
    custom_data: Dict[str, Any] = field(default_factory=dict)


class SessionMigrator:
    """Handles migration between different session versions."""
    
    def __init__(self):
        self.migrators: Dict[str, Callable] = {
            "1.0->1.1": self._migrate_1_0_to_1_1,
            "1.1->1.2": self._migrate_1_1_to_1_2,
            "1.2->1.3": self._migrate_1_2_to_1_3,
            "1.3->2.0": self._migrate_1_3_to_2_0,
        }
    
    def migrate_session(self, session_data: Dict[str, Any], 
                       target_version: str = SessionVersion.CURRENT.value) -> SessionData:
        """
        Migrate session data to target version.
        
        Args:
            session_data: Raw session data dictionary
            target_version: Target version to migrate to
            
        Returns:
            Migrated SessionData object
        """
        current_version = session_data.get('version', '1.0')
        
        if current_version == target_version:
            return self._deserialize_session(session_data)
        
        # Apply migrations in sequence
        migrated_data = copy.deepcopy(session_data)
        
        while current_version != target_version:
            migration_key = f"{current_version}->{self._get_next_version(current_version)}"
            
            if migration_key in self.migrators:
                migrated_data = self.migrators[migration_key](migrated_data)
                current_version = self._get_next_version(current_version)
            else:
                raise ValueError(f"No migration path from {current_version} to {target_version}")
        
        return self._deserialize_session(migrated_data)
    
    def _get_next_version(self, current_version: str) -> str:
        """Get the next version in the migration chain."""
        version_chain = ["1.0", "1.1", "1.2", "1.3", "2.0"]
        try:
            current_index = version_chain.index(current_version)
            if current_index < len(version_chain) - 1:
                return version_chain[current_index + 1]
        except ValueError:
            pass
        return current_version
    
    def _migrate_1_0_to_1_1(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Migrate from version 1.0 to 1.1 - Add exercise metadata."""
        data['version'] = '1.1'
        
        # Add exercise metadata if not present
        if 'exercises' in data:
            for exercise in data['exercises']:
                if 'exercise_metadata' not in exercise:
                    exercise['exercise_metadata'] = {
                        'exercise_type': exercise.get('type', 'unknown'),
                        'display_name': exercise.get('name', 'Exercise'),
                        'description': exercise.get('description', ''),
                        'version': '1.0'
                    }
        
        return data
    
    def _migrate_1_1_to_1_2(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Migrate from version 1.1 to 1.2 - Add analysis configuration."""
        data['version'] = '1.2'
        
        # Add analysis configuration to exercises
        if 'exercises' in data:
            for exercise in data['exercises']:
                if 'analysis_configuration' not in exercise:
                    exercise['analysis_configuration'] = {
                        'enabled_metrics': ['duration', 'mean_f0', 'spectral_centroid'],
                        'analysis_type': 'standard'
                    }
        
        return data
    
    def _migrate_1_2_to_1_3(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Migrate from version 1.2 to 1.3 - Add VOIAS integration."""
        data['version'] = '1.3'
        
        # Add VOIAS configuration
        if 'global_settings' not in data:
            data['global_settings'] = {}
        
        data['global_settings']['voias_configuration'] = {
            'enabled': False,
            'version': '1.0',
            'parameters': {}
        }
        
        return data
    
    def _migrate_1_3_to_2_0(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Migrate from version 1.3 to 2.0 - Major restructure."""
        data['version'] = '2.0'
        
        # Restructure exercises to use new format
        if 'exercises' in data:
            new_exercises = []
            for exercise in data['exercises']:
                # Create new exercise session structure
                new_exercise = {
                    'id': exercise.get('id', str(uuid.uuid4())),
                    'exercise_metadata': exercise.get('exercise_metadata', {
                        'exercise_type': exercise.get('type', 'unknown'),
                        'display_name': exercise.get('name', 'Exercise'),
                        'description': exercise.get('description', ''),
                        'version': '1.0'
                    }),
                    'recordings': exercise.get('recordings', []),
                    'analyses': exercise.get('analyses', []),
                    'notes': exercise.get('notes', ''),
                    'rating': exercise.get('rating'),
                    'created_at': exercise.get('created_at', datetime.now().isoformat()),
                    'modified_at': exercise.get('modified_at', datetime.now().isoformat()),
                    'custom_data': exercise.get('custom_data', {})
                }
                new_exercises.append(new_exercise)
            
            data['exercises'] = new_exercises
        
        # Ensure patient info structure
        if 'patient_info' not in data:
            data['patient_info'] = {
                'id': str(uuid.uuid4()),
                'name': data.get('patient_name', ''),
                'age': data.get('patient_age'),
                'gender': data.get('patient_gender'),
                'diagnosis': data.get('patient_diagnosis'),
                'notes': data.get('patient_notes', ''),
                'created_at': datetime.now().isoformat(),
                'custom_fields': {}
            }
        
        return data
    
    def _deserialize_session(self, data: Dict[str, Any]) -> SessionData:
        """Deserialize session data to SessionData object."""
        # Convert datetime strings back to datetime objects
        def convert_datetime(obj):
            if isinstance(obj, dict):
                for key, value in obj.items():
                    if key.endswith('_at') and isinstance(value, str):
                        try:
                            obj[key] = datetime.fromisoformat(value)
                        except ValueError:
                            pass
                    elif isinstance(value, (dict, list)):
                        convert_datetime(value)
            elif isinstance(obj, list):
                for item in obj:
                    convert_datetime(item)
        
        convert_datetime(data)
        
        # Create SessionData object
        return SessionData(**data)


class VersionedSessionManager:
    """Manages versioned session data with migration support."""
    
    def __init__(self, data_directory: str = "sessions"):
        self.data_directory = data_directory
        self.migrator = SessionMigrator()
        self.current_version = SessionVersion.CURRENT.value
        
        # Ensure data directory exists
        os.makedirs(data_directory, exist_ok=True)
    
    def create_session(self, patient_name: str = "", **kwargs) -> SessionData:
        """Create a new session."""
        session = SessionData()
        session.patient_info.name = patient_name
        
        # Set any additional fields
        for key, value in kwargs.items():
            if hasattr(session, key):
                setattr(session, key, value)
        
        return session
    
    def save_session(self, session: SessionData, filename: str = None) -> str:
        """Save session to file."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"session_{timestamp}.json"
        
        file_path = os.path.join(self.data_directory, filename)
        
        # Convert to dictionary
        session_dict = asdict(session)
        
        # Convert datetime objects to strings
        def convert_datetime(obj):
            if isinstance(obj, datetime):
                return obj.isoformat()
            elif isinstance(obj, dict):
                return {k: convert_datetime(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_datetime(item) for item in obj]
            return obj
        
        session_dict = convert_datetime(session_dict)
        
        # Save to file
        with open(file_path, 'w') as f:
            json.dump(session_dict, f, indent=2)
        
        return file_path
    
    def load_session(self, file_path: str) -> SessionData:
        """Load session from file with automatic migration."""
        with open(file_path, 'r') as f:
            raw_data = json.load(f)
        
        # Migrate to current version
        session = self.migrator.migrate_session(raw_data, self.current_version)
        
        return session
    
    def load_session_by_id(self, session_id: str) -> Optional[SessionData]:
        """Load session by ID from data directory."""
        for filename in os.listdir(self.data_directory):
            if filename.endswith('.json'):
                file_path = os.path.join(self.data_directory, filename)
                try:
                    session = self.load_session(file_path)
                    if session.session_id == session_id:
                        return session
                except Exception as e:
                    print(f"Error loading session {filename}: {e}")
        return None
    
    def list_sessions(self) -> List[Dict[str, Any]]:
        """List all available sessions."""
        sessions = []
        
        for filename in os.listdir(self.data_directory):
            if filename.endswith('.json'):
                file_path = os.path.join(self.data_directory, filename)
                try:
                    session = self.load_session(file_path)
                    sessions.append({
                        'session_id': session.session_id,
                        'patient_name': session.patient_info.name,
                        'created_at': session.created_at,
                        'modified_at': session.modified_at,
                        'exercise_count': len(session.exercises),
                        'filename': filename
                    })
                except Exception as e:
                    print(f"Error loading session {filename}: {e}")
        
        return sorted(sessions, key=lambda x: x['modified_at'], reverse=True)
    
    def add_exercise(self, session: SessionData, exercise_metadata: ExerciseMetadata) -> ExerciseSession:
        """Add a new exercise to a session."""
        exercise_session = ExerciseSession(exercise_metadata=exercise_metadata)
        session.exercises.append(exercise_session)
        session.modified_at = datetime.now()
        return exercise_session
    
    def add_recording(self, exercise_session: ExerciseSession, 
                     file_path: str, duration: float, **kwargs) -> RecordingData:
        """Add a recording to an exercise session."""
        recording = RecordingData(
            file_path=file_path,
            duration=duration,
            **kwargs
        )
        exercise_session.recordings.append(recording)
        exercise_session.modified_at = datetime.now()
        return recording
    
    def add_analysis(self, exercise_session: ExerciseSession, 
                    recording_id: str, metrics: Dict[str, Any], **kwargs) -> AnalysisData:
        """Add analysis results to an exercise session."""
        analysis = AnalysisData(
            recording_id=recording_id,
            metrics=metrics,
            **kwargs
        )
        exercise_session.analyses.append(analysis)
        exercise_session.modified_at = datetime.now()
        return analysis
    
    def get_session_summary(self, session: SessionData) -> Dict[str, Any]:
        """Get a summary of session data."""
        # Handle both dict and object exercises
        total_recordings = 0
        total_analyses = 0
        
        for ex in session.exercises:
            if isinstance(ex, dict):
                total_recordings += len(ex.get('recordings', []))
                total_analyses += len(ex.get('analyses', []))
            else:
                total_recordings += len(getattr(ex, 'recordings', []))
                total_analyses += len(getattr(ex, 'analyses', []))
        
        # Handle patient_info access
        patient_name = "Unknown"
        if hasattr(session, 'patient_info'):
            if isinstance(session.patient_info, dict):
                patient_name = session.patient_info.get('name', 'Unknown')
            else:
                patient_name = getattr(session.patient_info, 'name', 'Unknown')
        elif hasattr(session, 'patient_name'):
            patient_name = session.patient_name
        
        return {
            'session_id': session.session_id,
            'patient_name': patient_name,
            'version': session.version,
            'created_at': session.created_at,
            'modified_at': session.modified_at,
            'exercise_count': len(session.exercises),
            'total_recordings': total_recordings,
            'total_analyses': total_analyses,
            'tags': session.tags
        }
    
    def export_session(self, session: SessionData, export_format: str = "json") -> str:
        """Export session in specified format."""
        if export_format == "json":
            return self.save_session(session)
        elif export_format == "csv":
            return self._export_to_csv(session)
        else:
            raise ValueError(f"Unsupported export format: {export_format}")
    
    def _export_to_csv(self, session: SessionData) -> str:
        """Export session data to CSV format."""
        import csv
        
        filename = f"session_{session.session_id}_export.csv"
        file_path = os.path.join(self.data_directory, filename)
        
        with open(file_path, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            
            # Write header
            writer.writerow(['Exercise', 'Recording', 'Analysis Type', 'Metrics', 'Created At'])
            
            # Write data
            for exercise in session.exercises:
                for analysis in exercise.analyses:
                    writer.writerow([
                        exercise.exercise_metadata.display_name,
                        analysis.recording_id,
                        analysis.analysis_type,
                        json.dumps(analysis.metrics),
                        analysis.created_at.isoformat()
                    ])
        
        return file_path


# Example usage and testing
if __name__ == "__main__":
    # Create session manager
    manager = VersionedSessionManager()
    
    # Create a new session
    session = manager.create_session(patient_name="John Doe", age=45)
    
    # Add exercise metadata
    exercise_meta = ExerciseMetadata(
        exercise_type="glissando",
        display_name="Glissando Exercise",
        description="Smooth pitch transitions"
    )
    
    exercise = manager.add_exercise(session, exercise_meta)
    
    # Add recording
    recording = manager.add_recording(
        exercise, 
        file_path="recordings/glissando_001.wav",
        duration=5.2,
        sample_rate=44100
    )
    
    # Add analysis
    analysis = manager.add_analysis(
        exercise,
        recording.id,
        metrics={"mean_f0": 220.5, "f0_range": 150.0, "duration": 5.2}
    )
    
    # Save session
    file_path = manager.save_session(session)
    print(f"Session saved to: {file_path}")
    
    # Load session back
    loaded_session = manager.load_session(file_path)
    print(f"Loaded session: {loaded_session.patient_info.name}")
    
    # Get summary
    summary = manager.get_session_summary(loaded_session)
    print(f"Session summary: {summary}")
