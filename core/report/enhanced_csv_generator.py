"""
Enhanced CSV Export Generator

This module provides comprehensive CSV export functionality for the enhanced session data structure,
including detailed metrics, clinician ratings, and exercise comparisons.
"""

import os
import csv
import io
from datetime import datetime
from typing import Dict, List, Optional, Any
import numpy as np


class EnhancedCSVGenerator:
    """Generates comprehensive CSV exports for enhanced voice analysis sessions."""
    
    def __init__(self):
        """Initialize the CSV generator."""
        pass
        
    def export_session_to_csv(self, session, output_path: str, format_type: str = 'detailed') -> str:
        """
        Export session data to CSV format.
        
        Args:
            session: Enhanced Session object
            output_path: Path where to save the CSV file
            format_type: Type of export ('detailed', 'summary', 'comparison')
            
        Returns:
            str: Path to the generated CSV file
        """
        if format_type == 'detailed':
            return self._export_detailed_csv(session, output_path)
        elif format_type == 'summary':
            return self._export_summary_csv(session, output_path)
        elif format_type == 'comparison':
            return self._export_comparison_csv(session, output_path)
        else:
            raise ValueError(f"Unknown format type: {format_type}")
            
    def _export_detailed_csv(self, session, output_path: str) -> str:
        """Export detailed session data with all metrics and ratings."""
        # Ensure directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Write header
            header = self._get_detailed_header()
            writer.writerow(header)
            
            # Write data for each exercise
            for exercise_name, exercise in session.exercises.items():
                if not session.has_exercise_data(exercise_name):
                    continue
                    
                row = self._create_detailed_row(session, exercise_name, exercise)
                writer.writerow(row)
                
        return output_path
        
    def _export_summary_csv(self, session, output_path: str) -> str:
        """Export summary session data with key metrics only."""
        # Ensure directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Write header
            header = self._get_summary_header()
            writer.writerow(header)
            
            # Write data for each exercise
            for exercise_name, exercise in session.exercises.items():
                if not session.has_exercise_data(exercise_name):
                    continue
                    
                row = self._create_summary_row(session, exercise_name, exercise)
                writer.writerow(row)
                
        return output_path
        
    def _export_comparison_csv(self, session, output_path: str) -> str:
        """Export comparison data across exercises."""
        # Ensure directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Write header
            header = self._get_comparison_header()
            writer.writerow(header)
            
            # Write data for each exercise
            for exercise_name, exercise in session.exercises.items():
                if not session.has_exercise_data(exercise_name):
                    continue
                    
                row = self._create_comparison_row(session, exercise_name, exercise)
                writer.writerow(row)
                
        return output_path
        
    def _get_detailed_header(self) -> List[str]:
        """Get detailed CSV header."""
        return [
            # Session information
            'Session_ID', 'Patient_Name', 'Patient_ID', 'Session_Date', 'Session_Notes',
            
            # Exercise information
            'Exercise_Name', 'Audio_File', 'Recording_Timestamp', 'Exercise_Notes',
            
            # Fundamental frequency analysis
            'Mean_F0_Hz', 'Min_F0_Hz', 'Max_F0_Hz', 'F0_Range_Hz', 'F0_Std_Hz', 
            'F0_Semitones', 'Voicing_Ratio',
            
            # Intensity analysis
            'Mean_Intensity_dB', 'Max_Intensity_dB', 'Intensity_Range_dB', 'Intensity_Std_dB',
            
            # Formant analysis
            'F1_Hz', 'F2_Hz', 'F3_Hz', 'F4_Hz', 'F5_Hz', 'F2_F1_Ratio', 'F3_F2_Ratio',
            
            # Voice quality analysis
            'Jitter_Local', 'Jitter_RAP', 'Jitter_PPQ5', 'Shimmer_Local', 'Shimmer_APQ3', 
            'Shimmer_APQ5', 'Shimmer_APQ11',
            
            # Spectral analysis
            'Spectral_Centroid_Hz', 'Spectral_Rolloff_Hz', 'Spectral_Bandwidth_Hz', 
            'Zero_Crossing_Rate',
            
            # Voice classification
            'Pitch_Category', 'Voice_Quality', 'Brightness', 'Voice_Type', 'Quality_Score',
            
            # Clinician ratings
            'Loudness_Rating', 'Richness_Rating', 'Breathiness_Tension_Rating', 
            'Stability_Rating', 'Resonance_Placement_Rating',
            
            # Timing analysis
            'Duration_Seconds', 'Voice_Ratio', 'Mean_Segment_Length', 'Max_Segment_Length', 
            'Segment_Count'
        ]
        
    def _get_summary_header(self) -> List[str]:
        """Get summary CSV header."""
        return [
            'Session_ID', 'Patient_Name', 'Session_Date', 'Exercise_Name',
            'Mean_F0_Hz', 'F0_Range_Hz', 'Mean_Intensity_dB', 'Quality_Score',
            'Loudness_Rating', 'Richness_Rating', 'Duration_Seconds'
        ]
        
    def _get_comparison_header(self) -> List[str]:
        """Get comparison CSV header."""
        return [
            'Session_ID', 'Patient_Name', 'Session_Date', 'Exercise_Name',
            'Mean_F0_Hz', 'Quality_Score', 'Loudness_Rating', 'Richness_Rating',
            'Stability_Rating', 'Duration_Seconds', 'Voice_Quality_Classification'
        ]
        
    def _create_detailed_row(self, session, exercise_name: str, exercise) -> List[str]:
        """Create detailed row for CSV export."""
        analysis = exercise.analysis_results
        ratings = exercise.clinician_ratings
        classification = analysis.get('classification', {})
        
        return [
            # Session information
            session.session_id,
            session.patient_name or '',
            session.patient_id or '',
            session.session_date.isoformat(),
            session.session_notes or '',
            
            # Exercise information
            exercise_name,
            os.path.basename(exercise.audio_file_path) if exercise.audio_file_path else '',
            exercise.recording_timestamp.isoformat() if exercise.recording_timestamp else '',
            exercise.notes or '',
            
            # Fundamental frequency analysis
            self._format_value(analysis.get('mean_f0')),
            self._format_value(analysis.get('min_f0')),
            self._format_value(analysis.get('max_f0')),
            self._format_value(analysis.get('f0_range')),
            self._format_value(analysis.get('f0_std')),
            self._format_value(analysis.get('f0_semitones')),
            self._format_value(analysis.get('voicing_ratio')),
            
            # Intensity analysis
            self._format_value(analysis.get('mean_intensity')),
            self._format_value(analysis.get('max_intensity')),
            self._format_value(analysis.get('intensity_range')),
            self._format_value(analysis.get('intensity_std')),
            
            # Formant analysis
            self._format_value(analysis.get('F1')),
            self._format_value(analysis.get('F2')),
            self._format_value(analysis.get('F3')),
            self._format_value(analysis.get('F4')),
            self._format_value(analysis.get('F5')),
            self._format_value(analysis.get('F2_F1_ratio')),
            self._format_value(analysis.get('F3_F2_ratio')),
            
            # Voice quality analysis
            self._format_value(analysis.get('jitter_local')),
            self._format_value(analysis.get('jitter_rap')),
            self._format_value(analysis.get('jitter_ppq5')),
            self._format_value(analysis.get('shimmer_local')),
            self._format_value(analysis.get('shimmer_apq3')),
            self._format_value(analysis.get('shimmer_apq5')),
            self._format_value(analysis.get('shimmer_apq11')),
            
            # Spectral analysis
            self._format_value(analysis.get('spectral_centroid')),
            self._format_value(analysis.get('spectral_rolloff')),
            self._format_value(analysis.get('spectral_bandwidth')),
            self._format_value(analysis.get('zero_crossing_rate')),
            
            # Voice classification
            classification.get('pitch_category', ''),
            classification.get('quality', ''),
            classification.get('brightness', ''),
            classification.get('voice_type', ''),
            self._format_value(classification.get('quality_score')),
            
            # Clinician ratings
            self._format_value(ratings.get('loudness')),
            self._format_value(ratings.get('richness')),
            self._format_value(ratings.get('breathiness_tension')),
            self._format_value(ratings.get('stability')),
            self._format_value(ratings.get('resonance')),
            
            # Timing analysis
            self._format_value(analysis.get('duration')),
            self._format_value(analysis.get('voice_ratio')),
            self._format_value(analysis.get('mean_segment_length')),
            self._format_value(analysis.get('max_segment_length')),
            self._format_value(analysis.get('segment_count'))
        ]
        
    def _create_summary_row(self, session, exercise_name: str, exercise) -> List[str]:
        """Create summary row for CSV export."""
        analysis = exercise.analysis_results
        ratings = exercise.clinician_ratings
        classification = analysis.get('classification', {})
        
        return [
            session.session_id,
            session.patient_name or '',
            session.session_date.isoformat(),
            exercise_name,
            self._format_value(analysis.get('mean_f0')),
            self._format_value(analysis.get('f0_range')),
            self._format_value(analysis.get('mean_intensity')),
            self._format_value(classification.get('quality_score')),
            self._format_value(ratings.get('loudness')),
            self._format_value(ratings.get('richness')),
            self._format_value(analysis.get('duration'))
        ]
        
    def _create_comparison_row(self, session, exercise_name: str, exercise) -> List[str]:
        """Create comparison row for CSV export."""
        analysis = exercise.analysis_results
        ratings = exercise.clinician_ratings
        classification = analysis.get('classification', {})
        
        return [
            session.session_id,
            session.patient_name or '',
            session.session_date.isoformat(),
            exercise_name,
            self._format_value(analysis.get('mean_f0')),
            self._format_value(classification.get('quality_score')),
            self._format_value(ratings.get('loudness')),
            self._format_value(ratings.get('richness')),
            self._format_value(ratings.get('stability')),
            self._format_value(analysis.get('duration')),
            classification.get('quality', '')
        ]
        
    def _format_value(self, value) -> str:
        """Format a value for CSV export."""
        if value is None:
            return ''
        elif isinstance(value, (int, float)):
            if isinstance(value, float):
                return f"{value:.4f}"
            else:
                return str(value)
        else:
            return str(value)
            
    def export_multiple_sessions(self, sessions: List, output_path: str, format_type: str = 'summary') -> str:
        """
        Export multiple sessions to a single CSV file.
        
        Args:
            sessions: List of Session objects
            output_path: Path where to save the CSV file
            format_type: Type of export ('detailed', 'summary', 'comparison')
            
        Returns:
            str: Path to the generated CSV file
        """
        # Ensure directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Write header
            if format_type == 'detailed':
                header = self._get_detailed_header()
            elif format_type == 'summary':
                header = self._get_summary_header()
            elif format_type == 'comparison':
                header = self._get_comparison_header()
            else:
                raise ValueError(f"Unknown format type: {format_type}")
                
            writer.writerow(header)
            
            # Write data for each session and exercise
            for session in sessions:
                for exercise_name, exercise in session.exercises.items():
                    if not session.has_exercise_data(exercise_name):
                        continue
                        
                    if format_type == 'detailed':
                        row = self._create_detailed_row(session, exercise_name, exercise)
                    elif format_type == 'summary':
                        row = self._create_summary_row(session, exercise_name, exercise)
                    elif format_type == 'comparison':
                        row = self._create_comparison_row(session, exercise_name, exercise)
                        
                    writer.writerow(row)
                    
        return output_path
        
    def export_session_statistics(self, session, output_path: str) -> str:
        """
        Export session statistics to CSV.
        
        Args:
            session: Session object
            output_path: Path where to save the CSV file
            
        Returns:
            str: Path to the generated CSV file
        """
        # Ensure directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Calculate statistics
        stats = self._calculate_session_statistics(session)
        
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Write header
            writer.writerow(['Metric', 'Value'])
            
            # Write statistics
            for metric, value in stats.items():
                writer.writerow([metric, value])
                
        return output_path
        
    def _calculate_session_statistics(self, session) -> Dict[str, Any]:
        """Calculate comprehensive session statistics."""
        completed_exercises = session.get_completed_exercises()
        
        # Initialize statistics
        stats = {
            'Session_ID': session.session_id,
            'Patient_Name': session.patient_name or 'Unknown',
            'Session_Date': session.session_date.isoformat(),
            'Total_Exercises': len(completed_exercises),
            'Completed_Exercises': ', '.join(completed_exercises),
        }
        
        # Collect data from all exercises
        f0_values = []
        intensity_values = []
        quality_scores = []
        durations = []
        loudness_ratings = []
        richness_ratings = []
        
        for exercise_name in completed_exercises:
            exercise = session.get_exercise_data(exercise_name)
            if not exercise:
                continue
                
            analysis = exercise.analysis_results
            ratings = exercise.clinician_ratings
            
            # Collect F0 data
            if 'mean_f0' in analysis and analysis['mean_f0'] > 0:
                f0_values.append(analysis['mean_f0'])
                
            # Collect intensity data
            if 'mean_intensity' in analysis:
                intensity_values.append(analysis['mean_intensity'])
                
            # Collect quality scores
            if 'classification' in analysis and 'quality_score' in analysis['classification']:
                quality_scores.append(analysis['classification']['quality_score'])
                
            # Collect duration data
            if 'duration' in analysis:
                durations.append(analysis['duration'])
                
            # Collect rating data
            if 'loudness' in ratings and ratings['loudness'] is not None:
                loudness_ratings.append(ratings['loudness'])
                
            if 'richness' in ratings and ratings['richness'] is not None:
                richness_ratings.append(ratings['richness'])
        
        # Calculate statistics
        if f0_values:
            stats['Mean_F0_Hz'] = f"{np.mean(f0_values):.2f}"
            stats['Min_F0_Hz'] = f"{np.min(f0_values):.2f}"
            stats['Max_F0_Hz'] = f"{np.max(f0_values):.2f}"
            stats['F0_Range_Hz'] = f"{np.max(f0_values) - np.min(f0_values):.2f}"
        else:
            stats['Mean_F0_Hz'] = 'N/A'
            stats['Min_F0_Hz'] = 'N/A'
            stats['Max_F0_Hz'] = 'N/A'
            stats['F0_Range_Hz'] = 'N/A'
            
        if intensity_values:
            stats['Mean_Intensity_dB'] = f"{np.mean(intensity_values):.2f}"
            stats['Min_Intensity_dB'] = f"{np.min(intensity_values):.2f}"
            stats['Max_Intensity_dB'] = f"{np.max(intensity_values):.2f}"
        else:
            stats['Mean_Intensity_dB'] = 'N/A'
            stats['Min_Intensity_dB'] = 'N/A'
            stats['Max_Intensity_dB'] = 'N/A'
            
        if quality_scores:
            stats['Mean_Quality_Score'] = f"{np.mean(quality_scores):.3f}"
            stats['Min_Quality_Score'] = f"{np.min(quality_scores):.3f}"
            stats['Max_Quality_Score'] = f"{np.max(quality_scores):.3f}"
        else:
            stats['Mean_Quality_Score'] = 'N/A'
            stats['Min_Quality_Score'] = 'N/A'
            stats['Max_Quality_Score'] = 'N/A'
            
        if durations:
            stats['Total_Duration_Seconds'] = f"{np.sum(durations):.2f}"
            stats['Mean_Duration_Seconds'] = f"{np.mean(durations):.2f}"
        else:
            stats['Total_Duration_Seconds'] = 'N/A'
            stats['Mean_Duration_Seconds'] = 'N/A'
            
        if loudness_ratings:
            stats['Mean_Loudness_Rating'] = f"{np.mean(loudness_ratings):.2f}"
        else:
            stats['Mean_Loudness_Rating'] = 'N/A'
            
        if richness_ratings:
            stats['Mean_Richness_Rating'] = f"{np.mean(richness_ratings):.2f}"
        else:
            stats['Mean_Richness_Rating'] = 'N/A'
            
        return stats


def export_session_to_csv(session, output_path: str, format_type: str = 'detailed') -> str:
    """
    Convenience function to export session to CSV.
    
    Args:
        session: Session object
        output_path: Path where to save the CSV file
        format_type: Type of export ('detailed', 'summary', 'comparison')
        
    Returns:
        str: Path to the generated CSV file
    """
    generator = EnhancedCSVGenerator()
    return generator.export_session_to_csv(session, output_path, format_type)


def export_multiple_sessions_to_csv(sessions: List, output_path: str, format_type: str = 'summary') -> str:
    """
    Convenience function to export multiple sessions to CSV.
    
    Args:
        sessions: List of Session objects
        output_path: Path where to save the CSV file
        format_type: Type of export ('detailed', 'summary', 'comparison')
        
    Returns:
        str: Path to the generated CSV file
    """
    generator = EnhancedCSVGenerator()
    return generator.export_multiple_sessions(sessions, output_path, format_type)
