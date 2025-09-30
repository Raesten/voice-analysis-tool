#!/usr/bin/env python3
"""
Longitudinal Analysis Module

This module provides advanced statistical analysis for tracking voice metrics
over time, including trend detection, progress scoring, and research-ready
data export capabilities.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime, timedelta
from scipy import stats
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
import json
import os


class LongitudinalAnalyzer:
    """Advanced longitudinal analysis for voice therapy progress tracking."""
    
    def __init__(self):
        self.metric_weights = {
            'pitch_range': 0.25,
            'mean_f0': 0.15,
            'intensity_range': 0.20,
            'mean_intensity': 0.15,
            'jitter_local': -0.10,  # Negative weight (lower is better)
            'shimmer_local': -0.10,  # Negative weight (lower is better)
            'loudness_rating': 0.15,
            'richness_rating': 0.10,
            'stability_rating': 0.10
        }
        
        # Clinical significance thresholds
        self.significance_thresholds = {
            'pitch_range': 0.15,  # 15% change
            'mean_f0': 0.10,      # 10% change
            'intensity_range': 0.20,  # 20% change
            'mean_intensity': 0.15,   # 15% change
            'jitter_local': 0.20,     # 20% change
            'shimmer_local': 0.20,    # 20% change
            'loudness_rating': 1.0,   # 1 point change
            'richness_rating': 1.0,   # 1 point change
            'stability_rating': 1.0   # 1 point change
        }
    
    def analyze_sessions(self, sessions: List[Dict]) -> Dict[str, Any]:
        """
        Perform comprehensive longitudinal analysis on a series of sessions.
        
        Args:
            sessions: List of session dictionaries with analysis data
            
        Returns:
            Dictionary containing all analysis results
        """
        if len(sessions) < 2:
            return {"error": "At least 2 sessions required for longitudinal analysis"}
        
        # Sort sessions by date
        sorted_sessions = sorted(sessions, key=lambda x: x.get('session_date', ''))
        
        analysis_results = {
            'session_count': len(sorted_sessions),
            'analysis_date': datetime.now().isoformat(),
            'time_span_days': self._calculate_time_span(sorted_sessions),
            'trend_analysis': {},
            'progress_metrics': {},
            'composite_scores': {},
            'clinical_insights': [],
            'statistical_tests': {},
            'export_data': {}
        }
        
        # Analyze each exercise type
        exercise_types = self._get_exercise_types(sorted_sessions)
        
        for exercise in exercise_types:
            exercise_data = self._extract_exercise_data(sorted_sessions, exercise)
            if exercise_data:
                analysis_results['trend_analysis'][exercise] = self._analyze_trends(exercise_data)
                analysis_results['progress_metrics'][exercise] = self._calculate_progress_metrics(exercise_data)
                analysis_results['composite_scores'][exercise] = self._calculate_composite_score(exercise_data)
                analysis_results['statistical_tests'][exercise] = self._perform_statistical_tests(exercise_data)
        
        # Generate clinical insights
        analysis_results['clinical_insights'] = self._generate_clinical_insights(analysis_results)
        
        # Prepare export data
        analysis_results['export_data'] = self._prepare_export_data(sorted_sessions, analysis_results)
        
        return analysis_results
    
    def _calculate_time_span(self, sessions: List[Dict]) -> int:
        """Calculate time span between first and last session in days."""
        if len(sessions) < 2:
            return 0
        
        first_date = sessions[0].get('session_date', '')
        last_date = sessions[-1].get('session_date', '')
        
        try:
            if isinstance(first_date, str):
                first_date = datetime.fromisoformat(first_date.replace('Z', '+00:00'))
            if isinstance(last_date, str):
                last_date = datetime.fromisoformat(last_date.replace('Z', '+00:00'))
            
            return (last_date - first_date).days
        except:
            return 0
    
    def _get_exercise_types(self, sessions: List[Dict]) -> List[str]:
        """Extract all exercise types present in the sessions."""
        exercise_types = set()
        for session in sessions:
            exercises = session.get('exercises', {})
            exercise_types.update(exercises.keys())
        return list(exercise_types)
    
    def _extract_exercise_data(self, sessions: List[Dict], exercise_type: str) -> Optional[Dict]:
        """Extract data for a specific exercise type across all sessions."""
        exercise_data = {
            'sessions': [],
            'dates': [],
            'metrics': {}
        }
        
        for session in sessions:
            exercises = session.get('exercises', {})
            if exercise_type in exercises:
                exercise = exercises[exercise_type]
                analysis_results = exercise.get('analysis_results', {})
                clinician_ratings = exercise.get('clinician_ratings', {})
                
                # Extract key metrics
                session_metrics = {
                    'pitch_range': analysis_results.get('f0_range', 0),
                    'mean_f0': analysis_results.get('mean_f0', 0),
                    'intensity_range': analysis_results.get('intensity_range', 0),
                    'mean_intensity': analysis_results.get('mean_intensity', 0),
                    'jitter_local': analysis_results.get('jitter_local', 0),
                    'shimmer_local': analysis_results.get('shimmer_local', 0),
                    'loudness_rating': clinician_ratings.get('loudness', 0),
                    'richness_rating': clinician_ratings.get('richness', 0),
                    'stability_rating': clinician_ratings.get('stability', 0)
                }
                
                exercise_data['sessions'].append(session_metrics)
                exercise_data['dates'].append(session.get('session_date', ''))
                
                # Store individual metrics
                for metric, value in session_metrics.items():
                    if metric not in exercise_data['metrics']:
                        exercise_data['metrics'][metric] = []
                    exercise_data['metrics'][metric].append(value)
        
        return exercise_data if exercise_data['sessions'] else None
    
    def _analyze_trends(self, exercise_data: Dict) -> Dict[str, Any]:
        """Analyze trends for each metric in the exercise data."""
        trends = {}
        
        for metric, values in exercise_data['metrics'].items():
            if len(values) < 2:
                continue
            
            # Calculate percentage change from first to last
            first_value = values[0]
            last_value = values[-1]
            
            if first_value != 0:
                percentage_change = ((last_value - first_value) / abs(first_value)) * 100
            else:
                percentage_change = 0
            
            # Calculate linear trend (slope)
            x = np.arange(len(values))
            slope, intercept, r_value, p_value, std_err = stats.linregress(x, values)
            
            # Determine trend direction
            if abs(slope) < 0.01:  # Very small slope
                trend_direction = "stable"
            elif slope > 0:
                trend_direction = "increasing"
            else:
                trend_direction = "decreasing"
            
            # Check for clinical significance
            threshold = self.significance_thresholds.get(metric, 0.1)
            is_significant = abs(percentage_change) >= (threshold * 100)
            
            trends[metric] = {
                'percentage_change': percentage_change,
                'absolute_change': last_value - first_value,
                'slope': slope,
                'r_squared': r_value ** 2,
                'p_value': p_value,
                'trend_direction': trend_direction,
                'is_significant': is_significant,
                'improvement_direction': self._get_improvement_direction(metric, percentage_change),
                'values': values,
                'first_value': first_value,
                'last_value': last_value
            }
        
        return trends
    
    def _calculate_progress_metrics(self, exercise_data: Dict) -> Dict[str, Any]:
        """Calculate progress metrics for the exercise."""
        if len(exercise_data['sessions']) < 2:
            return {}
        
        progress_metrics = {}
        
        for metric, values in exercise_data['metrics'].items():
            if len(values) < 2:
                continue
            
            # Calculate various progress indicators
            first_value = values[0]
            last_value = values[-1]
            
            # Overall change
            if first_value != 0:
                total_change_percent = ((last_value - first_value) / abs(first_value)) * 100
            else:
                total_change_percent = 0
            
            # Recent change (last 2 sessions)
            if len(values) >= 2:
                recent_change_percent = ((values[-1] - values[-2]) / abs(values[-2])) * 100 if values[-2] != 0 else 0
            else:
                recent_change_percent = 0
            
            # Consistency (coefficient of variation)
            if np.mean(values) != 0:
                consistency = (np.std(values) / np.mean(values)) * 100
            else:
                consistency = 0
            
            # Trend stability (R-squared of linear fit)
            x = np.arange(len(values))
            slope, intercept, r_value, p_value, std_err = stats.linregress(x, values)
            trend_stability = r_value ** 2
            
            progress_metrics[metric] = {
                'total_change_percent': total_change_percent,
                'recent_change_percent': recent_change_percent,
                'consistency': consistency,
                'trend_stability': trend_stability,
                'improvement_direction': self._get_improvement_direction(metric, total_change_percent)
            }
        
        return progress_metrics
    
    def _get_improvement_direction(self, metric: str, change_percent: float) -> str:
        """Determine if a change represents improvement for a given metric."""
        # Metrics where higher values are better
        positive_metrics = ['pitch_range', 'mean_f0', 'intensity_range', 'mean_intensity', 
                          'loudness_rating', 'richness_rating', 'stability_rating']
        
        # Metrics where lower values are better
        negative_metrics = ['jitter_local', 'shimmer_local']
        
        if metric in positive_metrics:
            return "improved" if change_percent > 0 else "declined"
        elif metric in negative_metrics:
            return "improved" if change_percent < 0 else "declined"
        else:
            return "neutral"
    
    def _calculate_composite_score(self, exercise_data: Dict) -> Dict[str, Any]:
        """Calculate composite vocal expressivity score."""
        if len(exercise_data['sessions']) < 2:
            return {}
        
        # Prepare data for PCA
        metrics_matrix = []
        metric_names = []
        
        for metric, values in exercise_data['metrics'].items():
            if len(values) >= 2 and metric in self.metric_weights:
                # Normalize values to 0-1 scale
                min_val = min(values)
                max_val = max(values)
                if max_val != min_val:
                    normalized_values = [(v - min_val) / (max_val - min_val) for v in values]
                else:
                    normalized_values = [0.5] * len(values)
                
                metrics_matrix.append(normalized_values)
                metric_names.append(metric)
        
        if len(metrics_matrix) < 2:
            return {}
        
        # Convert to numpy array
        data_matrix = np.array(metrics_matrix).T
        
        # Calculate weighted composite score
        composite_scores = []
        for i in range(len(data_matrix)):
            score = 0
            total_weight = 0
            
            for j, metric in enumerate(metric_names):
                weight = self.metric_weights.get(metric, 0)
                # For negative metrics (jitter, shimmer), invert the score
                if metric in ['jitter_local', 'shimmer_local']:
                    score += weight * (1 - data_matrix[i][j])
                else:
                    score += weight * data_matrix[i][j]
                total_weight += weight
            
            if total_weight > 0:
                composite_scores.append(score / total_weight)
            else:
                composite_scores.append(0)
        
        # Calculate trend for composite score
        x = np.arange(len(composite_scores))
        slope, intercept, r_value, p_value, std_err = stats.linregress(x, composite_scores)
        
        return {
            'scores': composite_scores,
            'current_score': composite_scores[-1],
            'first_score': composite_scores[0],
            'score_change': composite_scores[-1] - composite_scores[0],
            'score_change_percent': ((composite_scores[-1] - composite_scores[0]) / composite_scores[0] * 100) if composite_scores[0] != 0 else 0,
            'trend_slope': slope,
            'trend_r_squared': r_value ** 2,
            'trend_p_value': p_value
        }
    
    def _perform_statistical_tests(self, exercise_data: Dict) -> Dict[str, Any]:
        """Perform statistical tests on the data."""
        if len(exercise_data['sessions']) < 3:
            return {}
        
        statistical_tests = {}
        
        for metric, values in exercise_data['metrics'].items():
            if len(values) < 3:
                continue
            
            # Mann-Kendall trend test
            try:
                from scipy.stats import kendalltau
                tau, p_value = kendalltau(range(len(values)), values)
                statistical_tests[metric] = {
                    'mann_kendall_tau': tau,
                    'mann_kendall_p_value': p_value,
                    'trend_significant': p_value < 0.05
                }
            except:
                statistical_tests[metric] = {
                    'mann_kendall_tau': 0,
                    'mann_kendall_p_value': 1.0,
                    'trend_significant': False
                }
        
        return statistical_tests
    
    def _generate_clinical_insights(self, analysis_results: Dict) -> List[str]:
        """Generate clinical insights based on the analysis."""
        insights = []
        
        # Overall progress assessment
        total_sessions = analysis_results['session_count']
        time_span = analysis_results['time_span_days']
        
        insights.append(f"Analysis covers {total_sessions} sessions over {time_span} days")
        
        # Exercise-specific insights
        for exercise, trends in analysis_results['trend_analysis'].items():
            significant_improvements = []
            significant_declines = []
            
            for metric, trend_data in trends.items():
                if trend_data['is_significant']:
                    if trend_data['improvement_direction'] == 'improved':
                        significant_improvements.append(f"{metric} (+{trend_data['percentage_change']:.1f}%)")
                    elif trend_data['improvement_direction'] == 'declined':
                        significant_declines.append(f"{metric} ({trend_data['percentage_change']:.1f}%)")
            
            if significant_improvements:
                insights.append(f"{exercise.title()}: Significant improvements in {', '.join(significant_improvements)}")
            
            if significant_declines:
                insights.append(f"{exercise.title()}: Notable declines in {', '.join(significant_declines)}")
        
        # Composite score insights
        for exercise, composite in analysis_results['composite_scores'].items():
            if composite:
                score_change = composite['score_change_percent']
                if abs(score_change) > 10:
                    direction = "improved" if score_change > 0 else "declined"
                    insights.append(f"{exercise.title()} vocal expressivity {direction} by {abs(score_change):.1f}%")
        
        return insights
    
    def _prepare_export_data(self, sessions: List[Dict], analysis_results: Dict) -> Dict[str, Any]:
        """Prepare data for research export."""
        export_data = {
            'session_data': [],
            'trend_data': analysis_results['trend_analysis'],
            'composite_scores': analysis_results['composite_scores'],
            'clinical_insights': analysis_results['clinical_insights']
        }
        
        # Prepare session-level data for CSV export
        for session in sessions:
            session_row = {
                'session_date': session.get('session_date', ''),
                'patient_id': session.get('patient_id', ''),
                'patient_name': session.get('patient_name', '')
            }
            
            # Add exercise data
            exercises = session.get('exercises', {})
            for exercise_name, exercise_data in exercises.items():
                analysis_results = exercise_data.get('analysis_results', {})
                clinician_ratings = exercise_data.get('clinician_ratings', {})
                
                # Add all metrics with exercise prefix
                for metric, value in analysis_results.items():
                    session_row[f"{exercise_name}_{metric}"] = value
                
                for metric, value in clinician_ratings.items():
                    session_row[f"{exercise_name}_{metric}"] = value
            
            export_data['session_data'].append(session_row)
        
        return export_data
    
    def export_to_csv(self, analysis_results: Dict, filename: str) -> bool:
        """Export analysis results to CSV format for research."""
        try:
            session_data = analysis_results['export_data']['session_data']
            
            if not session_data:
                return False
            
            # Create DataFrame
            df = pd.DataFrame(session_data)
            
            # Save to CSV
            df.to_csv(filename, index=False)
            
            # Also save trend analysis as separate CSV
            trend_filename = filename.replace('.csv', '_trends.csv')
            trend_data = []
            
            for exercise, trends in analysis_results['trend_analysis'].items():
                for metric, trend_info in trends.items():
                    trend_data.append({
                        'exercise': exercise,
                        'metric': metric,
                        'percentage_change': trend_info['percentage_change'],
                        'trend_direction': trend_info['trend_direction'],
                        'is_significant': trend_info['is_significant'],
                        'r_squared': trend_info['r_squared'],
                        'p_value': trend_info['p_value']
                    })
            
            if trend_data:
                trend_df = pd.DataFrame(trend_data)
                trend_df.to_csv(trend_filename, index=False)
            
            return True
            
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False
    
    def generate_analytics_panel_text(self, analysis_results: Dict) -> str:
        """Generate text for the analytics panel display."""
        if not analysis_results or 'error' in analysis_results:
            return "Insufficient data for longitudinal analysis"
        
        panel_text = []
        panel_text.append("📊 LONGITUDINAL ANALYSIS")
        panel_text.append("=" * 50)
        
        # Session overview
        session_count = analysis_results['session_count']
        time_span = analysis_results['time_span_days']
        panel_text.append(f"Sessions analyzed: {session_count} over {time_span} days")
        panel_text.append("")
        
        # Key insights
        insights = analysis_results['clinical_insights']
        if insights:
            panel_text.append("🔍 KEY INSIGHTS:")
            for insight in insights[:5]:  # Show top 5 insights
                panel_text.append(f"• {insight}")
            panel_text.append("")
        
        # Composite scores
        panel_text.append("📈 VOCAL EXPRESSIVITY SCORES:")
        for exercise, composite in analysis_results['composite_scores'].items():
            if composite:
                current_score = composite['current_score']
                change_percent = composite['score_change_percent']
                direction = "↗️" if change_percent > 0 else "↘️" if change_percent < 0 else "➡️"
                panel_text.append(f"• {exercise.title()}: {current_score:.2f} {direction} {abs(change_percent):.1f}%")
        panel_text.append("")
        
        # Significant trends
        panel_text.append("📊 SIGNIFICANT TRENDS:")
        trend_count = 0
        for exercise, trends in analysis_results['trend_analysis'].items():
            for metric, trend_data in trends.items():
                if trend_data['is_significant'] and trend_count < 5:
                    direction = "↗️" if trend_data['percentage_change'] > 0 else "↘️"
                    panel_text.append(f"• {exercise.title()} {metric}: {direction} {abs(trend_data['percentage_change']):.1f}%")
                    trend_count += 1
        
        if trend_count == 0:
            panel_text.append("• No significant trends detected")
        
        return "\n".join(panel_text)
