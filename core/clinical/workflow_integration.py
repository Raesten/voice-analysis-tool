"""
Clinical Workflow Integration Module

This module provides tools for integrating the Voice Analysis Tool into
clinical workflows, focusing on efficiency, reliability, and seamless
integration with existing therapeutic practices.
"""

import os
import json
import csv
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
import uuid
from pathlib import Path


@dataclass
class ClinicalSession:
    """Represents a clinical therapy session."""
    session_id: str
    patient_id: str
    patient_name: str
    therapist_id: str
    session_date: datetime
    session_type: str  # e.g., "individual", "group", "assessment"
    duration_minutes: int
    goals: List[str]
    exercises_completed: List[str]
    notes: str
    voice_analysis_data: Optional[Dict] = None
    follow_up_required: bool = False
    next_session_date: Optional[datetime] = None


@dataclass
class PatientProfile:
    """Profile of a patient in the clinical system."""
    patient_id: str
    name: str
    date_of_birth: datetime
    diagnosis: str
    therapy_goals: List[str]
    voice_analysis_history: List[str]  # Session IDs
    current_therapist: str
    treatment_plan: str
    emergency_contact: str
    medical_notes: str


class ClinicalWorkflowManager:
    """Manages clinical workflow integration for the Voice Analysis Tool."""
    
    def __init__(self, data_dir: str = "clinical/workflow_data"):
        """Initialize the clinical workflow manager."""
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        
        # Initialize data files
        self.patients_file = os.path.join(data_dir, "patients.json")
        self.sessions_file = os.path.join(data_dir, "sessions.json")
        self.workflow_config_file = os.path.join(data_dir, "workflow_config.json")
        
        # Load existing data
        self.patients = self._load_patients()
        self.sessions = self._load_sessions()
        self.workflow_config = self._load_workflow_config()
        
    def register_patient(self, patient: PatientProfile) -> str:
        """Register a new patient in the clinical system."""
        self.patients[patient.patient_id] = asdict(patient)
        self._save_patients()
        return patient.patient_id
        
    def start_clinical_session(self, patient_id: str, therapist_id: str, 
                             session_type: str, goals: List[str]) -> str:
        """Start a new clinical therapy session."""
        if patient_id not in self.patients:
            raise ValueError(f"Patient {patient_id} not found")
            
        session_id = str(uuid.uuid4())
        
        session = ClinicalSession(
            session_id=session_id,
            patient_id=patient_id,
            patient_name=self.patients[patient_id]['name'],
            therapist_id=therapist_id,
            session_date=datetime.now(),
            session_type=session_type,
            duration_minutes=0,
            goals=goals,
            exercises_completed=[],
            notes="",
            voice_analysis_data=None,
            follow_up_required=False,
            next_session_date=None
        )
        
        self.sessions[session_id] = asdict(session)
        self._save_sessions()
        
        return session_id
        
    def add_voice_analysis_to_session(self, session_id: str, 
                                    voice_analysis_data: Dict) -> None:
        """Add voice analysis data to a clinical session."""
        if session_id not in self.sessions:
            raise ValueError(f"Session {session_id} not found")
            
        self.sessions[session_id]['voice_analysis_data'] = voice_analysis_data
        self._save_sessions()
        
    def complete_session(self, session_id: str, duration_minutes: int,
                        notes: str, follow_up_required: bool = False,
                        next_session_date: Optional[datetime] = None) -> None:
        """Complete a clinical session."""
        if session_id not in self.sessions:
            raise ValueError(f"Session {session_id} not found")
            
        session = self.sessions[session_id]
        session['duration_minutes'] = duration_minutes
        session['notes'] = notes
        session['follow_up_required'] = follow_up_required
        session['next_session_date'] = next_session_date.isoformat() if next_session_date else None
        session['completed'] = True
        session['completion_time'] = datetime.now().isoformat()
        
        self._save_sessions()
        
    def generate_session_report(self, session_id: str, 
                              report_type: str = "clinical") -> str:
        """Generate a clinical session report."""
        if session_id not in self.sessions:
            raise ValueError(f"Session {session_id} not found")
            
        session = self.sessions[session_id]
        patient_id = session['patient_id']
        
        if patient_id not in self.patients:
            raise ValueError(f"Patient {patient_id} not found")
            
        patient = self.patients[patient_id]
        
        # Generate report based on type
        if report_type == "clinical":
            return self._generate_clinical_report(session, patient)
        elif report_type == "progress":
            return self._generate_progress_report(session, patient)
        elif report_type == "summary":
            return self._generate_summary_report(session, patient)
        else:
            raise ValueError(f"Unknown report type: {report_type}")
            
    def get_patient_progress(self, patient_id: str, 
                           days_back: int = 30) -> Dict:
        """Get patient progress over time."""
        if patient_id not in self.patients:
            raise ValueError(f"Patient {patient_id} not found")
            
        # Filter sessions for this patient within the time range
        cutoff_date = datetime.now() - timedelta(days=days_back)
        
        patient_sessions = []
        for session in self.sessions.values():
            if (session['patient_id'] == patient_id and 
                session.get('completed', False) and
                datetime.fromisoformat(session['session_date']) >= cutoff_date):
                patient_sessions.append(session)
                
        # Sort by date
        patient_sessions.sort(key=lambda x: x['session_date'])
        
        # Analyze progress
        progress_data = {
            'patient_id': patient_id,
            'patient_name': self.patients[patient_id]['name'],
            'analysis_period': f"Last {days_back} days",
            'total_sessions': len(patient_sessions),
            'sessions': patient_sessions,
            'progress_metrics': self._calculate_progress_metrics(patient_sessions)
        }
        
        return progress_data
        
    def get_therapist_schedule(self, therapist_id: str, 
                             start_date: datetime, 
                             end_date: datetime) -> List[Dict]:
        """Get therapist's schedule for a date range."""
        scheduled_sessions = []
        
        for session in self.sessions.values():
            session_date = datetime.fromisoformat(session['session_date'])
            if (session['therapist_id'] == therapist_id and
                start_date <= session_date <= end_date):
                scheduled_sessions.append(session)
                
        return sorted(scheduled_sessions, key=lambda x: x['session_date'])
        
    def export_clinical_data(self, output_path: str, 
                           data_type: str = "all") -> str:
        """Export clinical data for external systems."""
        if data_type == "all":
            export_data = {
                'patients': self.patients,
                'sessions': self.sessions,
                'export_date': datetime.now().isoformat()
            }
        elif data_type == "sessions":
            export_data = {
                'sessions': self.sessions,
                'export_date': datetime.now().isoformat()
            }
        elif data_type == "patients":
            export_data = {
                'patients': self.patients,
                'export_date': datetime.now().isoformat()
            }
        else:
            raise ValueError(f"Unknown data type: {data_type}")
            
        with open(output_path, 'w') as f:
            json.dump(export_data, f, indent=2, default=str)
            
        return output_path
        
    def _generate_clinical_report(self, session: Dict, patient: Dict) -> str:
        """Generate a detailed clinical report."""
        report = f"""
        CLINICAL SESSION REPORT
        ========================
        
        Patient: {patient['name']} (ID: {patient['patient_id']})
        Session Date: {session['session_date']}
        Therapist: {session['therapist_id']}
        Session Type: {session['session_type']}
        Duration: {session['duration_minutes']} minutes
        
        Goals:
        {chr(10).join(f"• {goal}" for goal in session['goals'])}
        
        Exercises Completed:
        {chr(10).join(f"• {exercise}" for exercise in session['exercises_completed'])}
        
        Session Notes:
        {session['notes']}
        
        Voice Analysis Results:
        {self._format_voice_analysis(session.get('voice_analysis_data', {}))}
        
        Follow-up Required: {'Yes' if session['follow_up_required'] else 'No'}
        Next Session: {session.get('next_session_date', 'Not scheduled')}
        """
        
        return report
        
    def _generate_progress_report(self, session: Dict, patient: Dict) -> str:
        """Generate a progress report."""
        # Get previous sessions for comparison
        patient_sessions = [s for s in self.sessions.values() 
                          if s['patient_id'] == patient['patient_id'] and s.get('completed', False)]
        patient_sessions.sort(key=lambda x: x['session_date'])
        
        report = f"""
        PROGRESS REPORT
        ===============
        
        Patient: {patient['name']}
        Report Date: {datetime.now().strftime('%Y-%m-%d')}
        
        Total Sessions: {len(patient_sessions)}
        Current Session: {session['session_date']}
        
        Recent Progress:
        {self._analyze_recent_progress(patient_sessions)}
        
        Voice Analysis Trends:
        {self._analyze_voice_trends(patient_sessions)}
        
        Recommendations:
        {self._generate_progress_recommendations(patient_sessions)}
        """
        
        return report
        
    def _generate_summary_report(self, session: Dict, patient: Dict) -> str:
        """Generate a summary report."""
        report = f"""
        SESSION SUMMARY
        ===============
        
        Patient: {patient['name']}
        Date: {session['session_date']}
        Duration: {session['duration_minutes']} minutes
        
        Key Achievements:
        {chr(10).join(f"• {exercise}" for exercise in session['exercises_completed'])}
        
        Clinical Notes:
        {session['notes']}
        
        Next Steps:
        {'Follow-up session scheduled' if session['follow_up_required'] else 'Continue current treatment plan'}
        """
        
        return report
        
    def _format_voice_analysis(self, analysis_data: Dict) -> str:
        """Format voice analysis data for clinical reports."""
        if not analysis_data:
            return "No voice analysis data available."
            
        formatted = []
        
        # Basic metrics
        if 'duration' in analysis_data:
            formatted.append(f"Duration: {analysis_data['duration']:.2f} seconds")
            
        if 'mean_f0' in analysis_data:
            formatted.append(f"Mean Pitch: {analysis_data['mean_f0']:.1f} Hz")
            
        if 'f0_semitones' in analysis_data:
            formatted.append(f"Pitch Range: {analysis_data['f0_semitones']:.1f} semitones")
            
        if 'mean_intensity' in analysis_data:
            formatted.append(f"Vocal Intensity: {analysis_data['mean_intensity']:.1f} dB")
            
        # Voice quality
        if 'jitter_local' in analysis_data:
            formatted.append(f"Jitter: {analysis_data['jitter_local']:.4f}")
            
        if 'shimmer_local' in analysis_data:
            formatted.append(f"Shimmer: {analysis_data['shimmer_local']:.4f}")
            
        return chr(10).join(formatted) if formatted else "Analysis data available but no key metrics extracted."
        
    def _analyze_recent_progress(self, sessions: List[Dict]) -> str:
        """Analyze recent progress from session history."""
        if len(sessions) < 2:
            return "Insufficient data for progress analysis."
            
        # Simple progress analysis
        recent_sessions = sessions[-3:]  # Last 3 sessions
        
        progress_notes = []
        
        # Exercise completion trends
        exercise_counts = {}
        for session in recent_sessions:
            for exercise in session['exercises_completed']:
                exercise_counts[exercise] = exercise_counts.get(exercise, 0) + 1
                
        if exercise_counts:
            most_common = max(exercise_counts.items(), key=lambda x: x[1])
            progress_notes.append(f"Most frequently practiced exercise: {most_common[0]}")
            
        # Session frequency
        if len(recent_sessions) >= 2:
            dates = [datetime.fromisoformat(s['session_date']) for s in recent_sessions]
            avg_interval = (dates[-1] - dates[0]).days / (len(dates) - 1)
            progress_notes.append(f"Average session interval: {avg_interval:.1f} days")
            
        return chr(10).join(f"• {note}" for note in progress_notes)
        
    def _analyze_voice_trends(self, sessions: List[Dict]) -> str:
        """Analyze voice analysis trends over time."""
        voice_sessions = [s for s in sessions if s.get('voice_analysis_data')]
        
        if len(voice_sessions) < 2:
            return "Insufficient voice analysis data for trend analysis."
            
        trends = []
        
        # Analyze pitch trends
        pitch_data = []
        for session in voice_sessions:
            analysis = session['voice_analysis_data']
            if 'mean_f0' in analysis:
                pitch_data.append(analysis['mean_f0'])
                
        if len(pitch_data) >= 2:
            if pitch_data[-1] > pitch_data[0]:
                trends.append("Pitch range appears to be expanding")
            elif pitch_data[-1] < pitch_data[0]:
                trends.append("Pitch range appears to be contracting")
            else:
                trends.append("Pitch range remains stable")
                
        # Analyze intensity trends
        intensity_data = []
        for session in voice_sessions:
            analysis = session['voice_analysis_data']
            if 'mean_intensity' in analysis:
                intensity_data.append(analysis['mean_intensity'])
                
        if len(intensity_data) >= 2:
            if intensity_data[-1] > intensity_data[0]:
                trends.append("Vocal intensity appears to be increasing")
            elif intensity_data[-1] < intensity_data[0]:
                trends.append("Vocal intensity appears to be decreasing")
            else:
                trends.append("Vocal intensity remains stable")
                
        return chr(10).join(f"• {trend}" for trend in trends) if trends else "No clear trends identified."
        
    def _generate_progress_recommendations(self, sessions: List[Dict]) -> str:
        """Generate recommendations based on progress analysis."""
        recommendations = []
        
        # Exercise variety
        all_exercises = set()
        for session in sessions:
            all_exercises.update(session['exercises_completed'])
            
        if len(all_exercises) < 3:
            recommendations.append("Consider introducing more exercise variety")
            
        # Session frequency
        if len(sessions) >= 2:
            dates = [datetime.fromisoformat(s['session_date']) for s in sessions]
            avg_interval = (dates[-1] - dates[0]).days / (len(dates) - 1)
            
            if avg_interval > 14:
                recommendations.append("Consider increasing session frequency")
            elif avg_interval < 3:
                recommendations.append("Current session frequency appears appropriate")
                
        # Voice analysis trends
        voice_sessions = [s for s in sessions if s.get('voice_analysis_data')]
        if len(voice_sessions) >= 2:
            recommendations.append("Continue regular voice analysis to track progress")
            
        return chr(10).join(f"• {rec}" for rec in recommendations) if recommendations else "Continue current treatment plan."
        
    def _calculate_progress_metrics(self, sessions: List[Dict]) -> Dict:
        """Calculate progress metrics from session data."""
        metrics = {
            'total_sessions': len(sessions),
            'total_duration_minutes': sum(s.get('duration_minutes', 0) for s in sessions),
            'exercises_completed': len(set(ex for s in sessions for ex in s['exercises_completed'])),
            'voice_analysis_sessions': len([s for s in sessions if s.get('voice_analysis_data')]),
            'follow_up_sessions': len([s for s in sessions if s.get('follow_up_required', False)])
        }
        
        return metrics
        
    def _load_patients(self) -> Dict:
        """Load patient data from file."""
        if os.path.exists(self.patients_file):
            with open(self.patients_file, 'r') as f:
                return json.load(f)
        return {}
        
    def _save_patients(self) -> None:
        """Save patient data to file."""
        with open(self.patients_file, 'w') as f:
            json.dump(self.patients, f, indent=2, default=str)
            
    def _load_sessions(self) -> Dict:
        """Load session data from file."""
        if os.path.exists(self.sessions_file):
            with open(self.sessions_file, 'r') as f:
                return json.load(f)
        return {}
        
    def _save_sessions(self) -> None:
        """Save session data to file."""
        with open(self.sessions_file, 'w') as f:
            json.dump(self.sessions, f, indent=2, default=str)
            
    def _load_workflow_config(self) -> Dict:
        """Load workflow configuration from file."""
        if os.path.exists(self.workflow_config_file):
            with open(self.workflow_config_file, 'r') as f:
                return json.load(f)
        return {
            'default_session_duration': 45,
            'voice_analysis_enabled': True,
            'auto_generate_reports': True,
            'follow_up_reminder_days': 7
        }
        
    def _save_workflow_config(self) -> None:
        """Save workflow configuration to file."""
        with open(self.workflow_config_file, 'w') as f:
            json.dump(self.workflow_config, f, indent=2, default=str)


def create_sample_patient() -> PatientProfile:
    """Create a sample patient profile for testing."""
    return PatientProfile(
        patient_id=str(uuid.uuid4()),
        name="John Smith",
        date_of_birth=datetime(1985, 6, 15),
        diagnosis="Depression with voice-related symptoms",
        therapy_goals=["Improve vocal expression", "Increase pitch range", "Reduce vocal tension"],
        voice_analysis_history=[],
        current_therapist="Dr. Sarah Johnson",
        treatment_plan="Weekly individual music therapy sessions with voice analysis",
        emergency_contact="Jane Smith (555) 123-4567",
        medical_notes="No contraindications for voice therapy"
    )


def create_sample_clinical_session() -> ClinicalSession:
    """Create a sample clinical session for testing."""
    return ClinicalSession(
        session_id=str(uuid.uuid4()),
        patient_id="sample_patient",
        patient_name="John Smith",
        therapist_id="Dr. Sarah Johnson",
        session_date=datetime.now(),
        session_type="individual",
        duration_minutes=45,
        goals=["Improve vocal expression", "Practice pitch range exercises"],
        exercises_completed=["glissando", "core_tone"],
        notes="Patient showed good engagement with voice exercises. Pitch range improved from last session.",
        voice_analysis_data={
            'mean_f0': 150.5,
            'f0_semitones': 8.2,
            'mean_intensity': 65.3,
            'jitter_local': 0.023,
            'shimmer_local': 0.045
        },
        follow_up_required=True,
        next_session_date=datetime.now() + timedelta(days=7)
    )
