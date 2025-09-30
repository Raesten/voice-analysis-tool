"""
Pilot Testing Framework for Voice Analysis Tool

This module provides tools for conducting pilot tests with music therapists
to validate the software in therapeutic settings and gather feedback on
usability and accuracy.
"""

import os
import json
import csv
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import uuid


@dataclass
class PilotTestSession:
    """Represents a pilot test session with a music therapist."""
    session_id: str
    therapist_id: str
    therapist_name: str
    test_date: datetime
    patient_type: str  # e.g., "depression", "anxiety", "stroke_recovery"
    session_duration_minutes: int
    exercises_completed: List[str]
    technical_issues: List[str]
    usability_ratings: Dict[str, int]  # 1-5 scale
    accuracy_ratings: Dict[str, int]  # 1-5 scale
    workflow_impact: str  # "positive", "neutral", "negative"
    feedback_notes: str
    recommendations: List[str]
    clinical_insights: List[str]


@dataclass
class TherapistProfile:
    """Profile of a participating music therapist."""
    therapist_id: str
    name: str
    credentials: str
    years_experience: int
    specializations: List[str]
    technology_comfort_level: int  # 1-5 scale
    previous_voice_analysis_experience: bool
    contact_email: str


class PilotTestingFramework:
    """Framework for conducting pilot tests with music therapists."""
    
    def __init__(self, data_dir: str = "clinical/pilot_data"):
        """Initialize the pilot testing framework."""
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        
        # Initialize data files
        self.therapists_file = os.path.join(data_dir, "therapists.json")
        self.sessions_file = os.path.join(data_dir, "test_sessions.json")
        self.feedback_file = os.path.join(data_dir, "feedback_analysis.csv")
        
    def register_therapist(self, therapist: TherapistProfile) -> str:
        """Register a new music therapist for pilot testing."""
        therapists = self._load_therapists()
        therapists[therapist.therapist_id] = asdict(therapist)
        self._save_therapists(therapists)
        return therapist.therapist_id
        
    def start_pilot_session(self, therapist_id: str, patient_type: str) -> str:
        """Start a new pilot test session."""
        session_id = str(uuid.uuid4())
        
        # Get therapist info
        therapists = self._load_therapists()
        if therapist_id not in therapists:
            raise ValueError(f"Therapist {therapist_id} not found")
            
        therapist = therapists[therapist_id]
        
        # Create session
        session = PilotTestSession(
            session_id=session_id,
            therapist_id=therapist_id,
            therapist_name=therapist['name'],
            test_date=datetime.now(),
            patient_type=patient_type,
            session_duration_minutes=0,
            exercises_completed=[],
            technical_issues=[],
            usability_ratings={},
            accuracy_ratings={},
            workflow_impact="neutral",
            feedback_notes="",
            recommendations=[],
            clinical_insights=[]
        )
        
        # Save session
        sessions = self._load_sessions()
        sessions[session_id] = asdict(session)
        self._save_sessions(sessions)
        
        return session_id
        
    def log_exercise_completion(self, session_id: str, exercise_name: str, 
                              usability_rating: int, accuracy_rating: int,
                              notes: str = "") -> None:
        """Log completion of an exercise during pilot testing."""
        sessions = self._load_sessions()
        if session_id not in sessions:
            raise ValueError(f"Session {session_id} not found")
            
        session = sessions[session_id]
        session['exercises_completed'].append(exercise_name)
        session['usability_ratings'][exercise_name] = usability_rating
        session['accuracy_ratings'][exercise_name] = accuracy_rating
        
        if notes:
            if 'exercise_notes' not in session:
                session['exercise_notes'] = {}
            session['exercise_notes'][exercise_name] = notes
            
        self._save_sessions(sessions)
        
    def log_technical_issue(self, session_id: str, issue_description: str, 
                          severity: str = "medium") -> None:
        """Log a technical issue encountered during pilot testing."""
        sessions = self._load_sessions()
        if session_id not in sessions:
            raise ValueError(f"Session {session_id} not found")
            
        session = sessions[session_id]
        issue = {
            'description': issue_description,
            'severity': severity,
            'timestamp': datetime.now().isoformat()
        }
        session['technical_issues'].append(issue)
        self._save_sessions(sessions)
        
    def complete_pilot_session(self, session_id: str, duration_minutes: int,
                             workflow_impact: str, feedback_notes: str,
                             recommendations: List[str], 
                             clinical_insights: List[str]) -> None:
        """Complete a pilot test session with final feedback."""
        sessions = self._load_sessions()
        if session_id not in sessions:
            raise ValueError(f"Session {session_id} not found")
            
        session = sessions[session_id]
        session['session_duration_minutes'] = duration_minutes
        session['workflow_impact'] = workflow_impact
        session['feedback_notes'] = feedback_notes
        session['recommendations'] = recommendations
        session['clinical_insights'] = clinical_insights
        session['completed'] = True
        session['completion_date'] = datetime.now().isoformat()
        
        self._save_sessions(sessions)
        
    def generate_pilot_report(self, output_path: str) -> str:
        """Generate a comprehensive pilot testing report."""
        sessions = self._load_sessions()
        therapists = self._load_therapists()
        
        # Filter completed sessions
        completed_sessions = {k: v for k, v in sessions.items() 
                            if v.get('completed', False)}
        
        if not completed_sessions:
            return "No completed pilot sessions found."
            
        # Generate report
        report_data = self._analyze_pilot_data(completed_sessions, therapists)
        
        # Save report
        with open(output_path, 'w') as f:
            json.dump(report_data, f, indent=2, default=str)
            
        return output_path
        
    def _analyze_pilot_data(self, sessions: Dict, therapists: Dict) -> Dict:
        """Analyze pilot testing data."""
        analysis = {
            'summary': {
                'total_sessions': len(sessions),
                'total_therapists': len(set(s['therapist_id'] for s in sessions.values())),
                'date_range': self._get_date_range(sessions),
                'patient_types': list(set(s['patient_type'] for s in sessions.values()))
            },
            'usability_analysis': self._analyze_usability(sessions),
            'accuracy_analysis': self._analyze_accuracy(sessions),
            'workflow_impact': self._analyze_workflow_impact(sessions),
            'technical_issues': self._analyze_technical_issues(sessions),
            'recommendations': self._compile_recommendations(sessions),
            'clinical_insights': self._compile_clinical_insights(sessions)
        }
        
        return analysis
        
    def _analyze_usability(self, sessions: Dict) -> Dict:
        """Analyze usability ratings across sessions."""
        all_ratings = []
        exercise_ratings = {}
        
        for session in sessions.values():
            for exercise, rating in session.get('usability_ratings', {}).items():
                all_ratings.append(rating)
                if exercise not in exercise_ratings:
                    exercise_ratings[exercise] = []
                exercise_ratings[exercise].append(rating)
        
        if not all_ratings:
            return {'average': 0, 'distribution': {}, 'exercise_breakdown': {}}
            
        # Calculate statistics
        avg_rating = sum(all_ratings) / len(all_ratings)
        
        # Rating distribution
        distribution = {}
        for rating in range(1, 6):
            count = all_ratings.count(rating)
            distribution[f'rating_{rating}'] = count
            
        # Exercise breakdown
        exercise_breakdown = {}
        for exercise, ratings in exercise_ratings.items():
            exercise_breakdown[exercise] = {
                'average': sum(ratings) / len(ratings),
                'count': len(ratings)
            }
            
        return {
            'average': avg_rating,
            'distribution': distribution,
            'exercise_breakdown': exercise_breakdown
        }
        
    def _analyze_accuracy(self, sessions: Dict) -> Dict:
        """Analyze accuracy ratings across sessions."""
        all_ratings = []
        exercise_ratings = {}
        
        for session in sessions.values():
            for exercise, rating in session.get('accuracy_ratings', {}).items():
                all_ratings.append(rating)
                if exercise not in exercise_ratings:
                    exercise_ratings[exercise] = []
                exercise_ratings[exercise].append(rating)
        
        if not all_ratings:
            return {'average': 0, 'distribution': {}, 'exercise_breakdown': {}}
            
        # Calculate statistics
        avg_rating = sum(all_ratings) / len(all_ratings)
        
        # Rating distribution
        distribution = {}
        for rating in range(1, 6):
            count = all_ratings.count(rating)
            distribution[f'rating_{rating}'] = count
            
        # Exercise breakdown
        exercise_breakdown = {}
        for exercise, ratings in exercise_ratings.items():
            exercise_breakdown[exercise] = {
                'average': sum(ratings) / len(ratings),
                'count': len(ratings)
            }
            
        return {
            'average': avg_rating,
            'distribution': distribution,
            'exercise_breakdown': exercise_breakdown
        }
        
    def _analyze_workflow_impact(self, sessions: Dict) -> Dict:
        """Analyze workflow impact across sessions."""
        impact_counts = {'positive': 0, 'neutral': 0, 'negative': 0}
        
        for session in sessions.values():
            impact = session.get('workflow_impact', 'neutral')
            impact_counts[impact] += 1
            
        total = sum(impact_counts.values())
        if total == 0:
            return impact_counts
            
        percentages = {k: (v / total) * 100 for k, v in impact_counts.items()}
        
        return {
            'counts': impact_counts,
            'percentages': percentages
        }
        
    def _analyze_technical_issues(self, sessions: Dict) -> Dict:
        """Analyze technical issues across sessions."""
        all_issues = []
        severity_counts = {'low': 0, 'medium': 0, 'high': 0, 'critical': 0}
        
        for session in sessions.values():
            for issue in session.get('technical_issues', []):
                all_issues.append(issue)
                severity = issue.get('severity', 'medium')
                severity_counts[severity] += 1
                
        # Most common issues
        issue_descriptions = [issue['description'] for issue in all_issues]
        common_issues = {}
        for desc in issue_descriptions:
            common_issues[desc] = common_issues.get(desc, 0) + 1
            
        return {
            'total_issues': len(all_issues),
            'severity_breakdown': severity_counts,
            'common_issues': dict(sorted(common_issues.items(), 
                                       key=lambda x: x[1], reverse=True)[:10])
        }
        
    def _compile_recommendations(self, sessions: Dict) -> List[str]:
        """Compile all recommendations from pilot sessions."""
        all_recommendations = []
        
        for session in sessions.values():
            all_recommendations.extend(session.get('recommendations', []))
            
        # Count frequency of recommendations
        rec_counts = {}
        for rec in all_recommendations:
            rec_counts[rec] = rec_counts.get(rec, 0) + 1
            
        # Sort by frequency
        sorted_recs = sorted(rec_counts.items(), key=lambda x: x[1], reverse=True)
        
        return [f"{rec} (mentioned {count} times)" for rec, count in sorted_recs]
        
    def _compile_clinical_insights(self, sessions: Dict) -> List[str]:
        """Compile all clinical insights from pilot sessions."""
        all_insights = []
        
        for session in sessions.values():
            all_insights.extend(session.get('clinical_insights', []))
            
        return list(set(all_insights))  # Remove duplicates
        
    def _get_date_range(self, sessions: Dict) -> Dict:
        """Get date range of pilot sessions."""
        dates = [datetime.fromisoformat(s['test_date']) for s in sessions.values()]
        if not dates:
            return {'start': None, 'end': None}
            
        return {
            'start': min(dates).isoformat(),
            'end': max(dates).isoformat()
        }
        
    def _load_therapists(self) -> Dict:
        """Load therapist data from file."""
        if os.path.exists(self.therapists_file):
            with open(self.therapists_file, 'r') as f:
                return json.load(f)
        return {}
        
    def _save_therapists(self, therapists: Dict) -> None:
        """Save therapist data to file."""
        with open(self.therapists_file, 'w') as f:
            json.dump(therapists, f, indent=2, default=str)
            
    def _load_sessions(self) -> Dict:
        """Load session data from file."""
        if os.path.exists(self.sessions_file):
            with open(self.sessions_file, 'r') as f:
                return json.load(f)
        return {}
        
    def _save_sessions(self, sessions: Dict) -> None:
        """Save session data to file."""
        with open(self.sessions_file, 'w') as f:
            json.dump(sessions, f, indent=2, default=str)


def create_sample_therapist_profile() -> TherapistProfile:
    """Create a sample therapist profile for testing."""
    return TherapistProfile(
        therapist_id=str(uuid.uuid4()),
        name="Dr. Sarah Johnson",
        credentials="MT-BC, PhD",
        years_experience=8,
        specializations=["depression", "anxiety", "trauma_recovery"],
        technology_comfort_level=4,
        previous_voice_analysis_experience=True,
        contact_email="sarah.johnson@musictherapy.com"
    )


def create_sample_pilot_session() -> PilotTestSession:
    """Create a sample pilot test session for testing."""
    return PilotTestSession(
        session_id=str(uuid.uuid4()),
        therapist_id="sample_therapist",
        therapist_name="Dr. Sarah Johnson",
        test_date=datetime.now(),
        patient_type="depression",
        session_duration_minutes=45,
        exercises_completed=["glissando", "core_tone", "song"],
        technical_issues=[],
        usability_ratings={"glissando": 4, "core_tone": 5, "song": 4},
        accuracy_ratings={"glissando": 4, "core_tone": 5, "song": 4},
        workflow_impact="positive",
        feedback_notes="The tool integrates well into our therapy sessions. The visualizations help patients understand their progress.",
        recommendations=["Add more customization options", "Improve real-time feedback"],
        clinical_insights=["Patients respond well to visual feedback", "Tool helps track progress over time"]
    )
