"""
Review & Export Step

Final step of the session wizard for reviewing all exercises and exporting results.
Provides comprehensive analysis summary and export options.
"""

import sys
import os
from typing import Dict, Any, Optional
from datetime import datetime

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QTextEdit, QPushButton, QGroupBox, QTableWidget,
                             QTableWidgetItem, QHeaderView, QCheckBox, QComboBox,
                             QFileDialog, QMessageBox, QProgressBar, QSplitter,
                             QLineEdit, QSizePolicy)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QFont

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Import primitive components
from ..primitives import (Header, Panel, Card, PrimaryButton, SecondaryButton, 
                         SimpleFormGroup)
from .wizard_step import WizardStep


class ReviewStep(WizardStep):
    """
    Review and export step.
    
    Provides:
    - Comprehensive analysis summary
    - Exercise comparison table
    - Export options (PDF, CSV, JSON)
    - Session completion confirmation
    """
    
    # Signals
    exportRequested = pyqtSignal(dict)  # export_data
    
    def __init__(self, parent=None):
        super().__init__(
            "Review & Export",
            "Review all exercises and export session results",
            parent
        )
        
        # Set size policy to expand and fill available space
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
    
    def create_content(self):
        """Create the review and export content."""
        # Session summary header
        self.create_session_summary()
        
        # Exercise comparison table
        self.create_exercise_comparison()
        
        # Analysis summary
        self.create_analysis_summary()
        
        # Export options
        self.create_export_options()
        
        # Add spacer
        self.add_spacer()
    
    def create_session_summary(self):
        """Create session summary panel."""
        # Summary panel
        summary_panel = Panel("Session Summary")
        summary_layout = QVBoxLayout()
        
        # Session info
        self.session_info_text = QTextEdit()
        self.session_info_text.setReadOnly(True)
        self.session_info_text.setObjectName("SessionInfoText")
        summary_layout.addWidget(self.session_info_text)
        
        # Overall assessment
        assessment_group = QGroupBox("Overall Assessment")
        assessment_layout = QVBoxLayout(assessment_group)
        
        self.overall_score_label = QLabel("Overall Score: --")
        self.overall_score_label.setAlignment(Qt.AlignCenter)
        self.overall_score_label.setObjectName("OverallScoreLabel")
        assessment_layout.addWidget(self.overall_score_label)
        
        self.overall_quality_label = QLabel("Overall Quality: --")
        self.overall_quality_label.setAlignment(Qt.AlignCenter)
        self.overall_quality_label.setObjectName("OverallQualityLabel")
        assessment_layout.addWidget(self.overall_quality_label)
        
        summary_layout.addWidget(assessment_group)
        summary_panel.add_layout(summary_layout)
        self.content_layout.addWidget(summary_panel)
    
    def create_exercise_comparison(self):
        """Create exercise comparison table."""
        # Comparison panel
        comparison_panel = Panel("Exercise Comparison")
        comparison_layout = QVBoxLayout()
        
        # Create table
        self.comparison_table = QTableWidget()
        self.comparison_table.setObjectName("ComparisonTable")
        
        # Set up table columns
        columns = ["Exercise", "Duration", "Quality", "Key Metrics", "Recommendations"]
        self.comparison_table.setColumnCount(len(columns))
        self.comparison_table.setHorizontalHeaderLabels(columns)
        
        # Set up table rows
        exercises = ["Glissando", "Core Tone", "Song", "Improvisation"]
        self.comparison_table.setRowCount(len(exercises))
        
        # Populate table
        for i, exercise in enumerate(exercises):
            self.comparison_table.setItem(i, 0, QTableWidgetItem(exercise))
            self.comparison_table.setItem(i, 1, QTableWidgetItem("--"))
            self.comparison_table.setItem(i, 2, QTableWidgetItem("--"))
            self.comparison_table.setItem(i, 3, QTableWidgetItem("--"))
            self.comparison_table.setItem(i, 4, QTableWidgetItem("--"))
        
        # Configure table
        self.comparison_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.comparison_table.setAlternatingRowColors(True)
        self.comparison_table.setSelectionBehavior(QTableWidget.SelectRows)
        
        comparison_layout.addWidget(self.comparison_table)
        comparison_panel.add_layout(comparison_layout)
        self.content_layout.addWidget(comparison_panel)
    
    def create_analysis_summary(self):
        """Create detailed analysis summary."""
        # Analysis panel
        analysis_panel = Panel("Detailed Analysis")
        analysis_layout = QVBoxLayout()
        
        # Analysis text
        self.analysis_text = QTextEdit()
        self.analysis_text.setReadOnly(True)
        self.analysis_text.setPlaceholderText("Detailed analysis will appear here...")
        self.analysis_text.setObjectName("AnalysisText")
        analysis_layout.addWidget(self.analysis_text)
        
        # Recommendations
        recommendations_group = QGroupBox("Recommendations")
        recommendations_layout = QVBoxLayout(recommendations_group)
        
        self.recommendations_text = QTextEdit()
        self.recommendations_text.setReadOnly(True)
        self.recommendations_text.setPlaceholderText("Recommendations will appear here...")
        self.recommendations_text.setObjectName("RecommendationsText")
        recommendations_layout.addWidget(self.recommendations_text)
        
        analysis_layout.addWidget(recommendations_group)
        analysis_panel.add_layout(analysis_layout)
        self.content_layout.addWidget(analysis_panel)
    
    def create_export_options(self):
        """Create export options panel."""
        # Export panel
        export_panel = Panel("Export Options")
        export_layout = QVBoxLayout()
        
        # Export format selection
        format_group = QGroupBox("Export Format")
        format_layout = QVBoxLayout(format_group)
        
        self.export_formats = {
            'PDF': QCheckBox("PDF Report"),
            'CSV': QCheckBox("CSV Data"),
            'JSON': QCheckBox("JSON Data"),
            'Audio': QCheckBox("Audio Files")
        }
        
        # Set default selections
        self.export_formats['PDF'].setChecked(True)
        self.export_formats['CSV'].setChecked(True)
        
        for checkbox in self.export_formats.values():
            format_layout.addWidget(checkbox)
        
        export_layout.addWidget(format_group)
        
        # Export location
        location_group = QGroupBox("Export Location")
        location_layout = QVBoxLayout(location_group)
        
        location_input_layout = QHBoxLayout()
        self.export_path_input = QLineEdit()
        self.export_path_input.setPlaceholderText("Choose export location...")
        self.export_path_input.setObjectName("ExportPathInput")
        location_input_layout.addWidget(self.export_path_input)
        
        self.browse_button = SecondaryButton("Browse")
        self.browse_button.clicked.connect(self.browse_export_location)
        location_input_layout.addWidget(self.browse_button)
        
        location_layout.addLayout(location_input_layout)
        export_layout.addWidget(location_group)
        
        # Export buttons
        button_layout = QHBoxLayout()
        
        self.export_button = PrimaryButton("Export Session")
        self.export_button.clicked.connect(self.export_session)
        self.export_button.setObjectName("ExportButton")
        button_layout.addWidget(self.export_button)
        
        self.preview_button = SecondaryButton("Preview Report")
        self.preview_button.clicked.connect(self.preview_report)
        button_layout.addWidget(self.preview_button)
        
        export_layout.addLayout(button_layout)
        
        # Export progress
        self.export_progress = QProgressBar()
        self.export_progress.setVisible(False)
        self.export_progress.setObjectName("ExportProgress")
        export_layout.addWidget(self.export_progress)
        
        export_panel.add_layout(export_layout)
        self.content_layout.addWidget(export_panel)
    
    def setup_connections(self):
        """Setup review step connections."""
        # Connect export format changes
        for checkbox in self.export_formats.values():
            checkbox.toggled.connect(self.update_export_options)
    
    def update_export_options(self):
        """Update export options based on selections."""
        selected_formats = [name for name, checkbox in self.export_formats.items() if checkbox.isChecked()]
        
        # Enable/disable export button based on selections
        self.export_button.setEnabled(len(selected_formats) > 0 and bool(self.export_path_input.text()))
    
    def browse_export_location(self):
        """Browse for export location."""
        directory = QFileDialog.getExistingDirectory(
            self,
            "Select Export Location",
            self.export_path_input.text() or os.path.expanduser("~/Desktop")
        )
        
        if directory:
            self.export_path_input.setText(directory)
            self.update_export_options()
    
    def export_session(self):
        """Export session data."""
        if not self.export_path_input.text():
            QMessageBox.warning(self, "Export Error", "Please select an export location.")
            return
        
        selected_formats = [name for name, checkbox in self.export_formats.items() if checkbox.isChecked()]
        if not selected_formats:
            QMessageBox.warning(self, "Export Error", "Please select at least one export format.")
            return
        
        # Show progress
        self.export_progress.setVisible(True)
        self.export_progress.setRange(0, len(selected_formats))
        self.export_progress.setValue(0)
        
        # Simulate export process
        self.export_progress.setValue(len(selected_formats))
        self.export_progress.setVisible(False)
        
        # Show success message
        QMessageBox.information(
            self,
            "Export Complete",
            f"Session exported successfully to:\n{self.export_path_input.text()}\n\nFormats: {', '.join(selected_formats)}"
        )
        
        # Emit export signal
        export_data = {
            'export_path': self.export_path_input.text(),
            'export_formats': selected_formats,
            'exported_at': datetime.now().isoformat()
        }
        self.exportRequested.emit(export_data)
    
    def preview_report(self):
        """Preview the session report."""
        QMessageBox.information(
            self,
            "Report Preview",
            "This would show a preview of the session report.\n\n"
            "The preview would include:\n"
            "- Patient information\n"
            "- Exercise summaries\n"
            "- Analysis results\n"
            "- Recommendations\n"
            "- Charts and graphs"
        )
    
    def load_step_data(self):
        """Load review step data from session."""
        if not self.session_data:
            return
        
        # Update session info
        self.update_session_info()
        
        # Update exercise comparison
        self.update_exercise_comparison()
        
        # Update analysis summary
        self.update_analysis_summary()
        
        # Update export options
        self.update_export_options()
    
    def update_session_info(self):
        """Update session information display."""
        if 'patient_info' in self.session_data:
            patient = self.session_data['patient_info']
            session_info = f"""Patient: {patient.get('patient_demographics', {}).get('name', 'Unknown')}
Session Date: {patient.get('session_info', {}).get('date', 'Unknown')}
Clinician: {patient.get('session_info', {}).get('clinician', 'Unknown')}
Session Type: {patient.get('session_info', {}).get('type', 'Unknown')}"""
            
            self.session_info_text.setPlainText(session_info)
        
        # Calculate overall score
        overall_score = self.calculate_overall_score()
        self.overall_score_label.setText(f"Overall Score: {overall_score:.1f}%")
        
        # Determine overall quality
        if overall_score >= 85:
            quality = "Excellent"
            color = "#44ff44"
        elif overall_score >= 75:
            quality = "Good"
            color = "#88ff88"
        elif overall_score >= 65:
            quality = "Fair"
            color = "#ffaa44"
        else:
            quality = "Needs Improvement"
            color = "#ff4444"
        
        self.overall_quality_label.setText(f"Overall Quality: {quality}")
        self.overall_quality_label.setStyleSheet(f"color: {color}; font-weight: bold;")
    
    def update_exercise_comparison(self):
        """Update exercise comparison table."""
        if 'exercises' not in self.session_data:
            return
        
        exercises = ['glissando', 'core_tone', 'song', 'improvisation']
        exercise_names = ['Glissando', 'Core Tone', 'Song', 'Improvisation']
        
        for i, (exercise_key, exercise_name) in enumerate(zip(exercises, exercise_names)):
            if exercise_key in self.session_data['exercises']:
                exercise_data = self.session_data['exercises'][exercise_key]
                
                # Duration
                duration = exercise_data.get('analysis_results', {}).get('duration', 0)
                self.comparison_table.setItem(i, 1, QTableWidgetItem(f"{duration:.1f}s"))
                
                # Quality
                quality_key = f"{exercise_key}_quality"
                quality = exercise_data.get('analysis_results', {}).get(quality_key, 'Unknown')
                self.comparison_table.setItem(i, 2, QTableWidgetItem(quality))
                
                # Key metrics
                key_metrics = self.get_key_metrics(exercise_key, exercise_data)
                self.comparison_table.setItem(i, 3, QTableWidgetItem(key_metrics))
                
                # Recommendations
                recommendations = self.get_recommendations(exercise_key, exercise_data)
                self.comparison_table.setItem(i, 4, QTableWidgetItem(recommendations))
    
    def get_key_metrics(self, exercise_key: str, exercise_data: dict) -> str:
        """Get key metrics for an exercise."""
        analysis = exercise_data.get('analysis_results', {})
        
        if exercise_key == 'glissando':
            pitch_range = analysis.get('pitch_range_semitones', 0)
            smoothness = analysis.get('smoothness_score', 0)
            return f"Range: {pitch_range:.1f}st, Smooth: {smoothness:.0f}%"
        
        elif exercise_key == 'core_tone':
            stability = analysis.get('pitch_stability_score', 0)
            breath = analysis.get('breath_control_score', 0)
            return f"Stability: {stability:.0f}%, Breath: {breath:.0f}%"
        
        elif exercise_key == 'song':
            expression = analysis.get('musical_expression_score', 0)
            diction = analysis.get('diction_clarity_score', 0)
            return f"Expression: {expression:.0f}%, Diction: {diction:.0f}%"
        
        elif exercise_key == 'improvisation':
            creativity = analysis.get('creativity_score', 0)
            flexibility = analysis.get('vocal_flexibility_score', 0)
            return f"Creativity: {creativity:.0f}%, Flexibility: {flexibility:.0f}%"
        
        return "No data"
    
    def get_recommendations(self, exercise_key: str, exercise_data: dict) -> str:
        """Get recommendations for an exercise."""
        analysis = exercise_data.get('analysis_results', {})
        
        if exercise_key == 'glissando':
            smoothness = analysis.get('smoothness_score', 0)
            if smoothness < 75:
                return "Focus on smooth transitions"
            return "Good glissando technique"
        
        elif exercise_key == 'core_tone':
            stability = analysis.get('pitch_stability_score', 0)
            if stability < 80:
                return "Work on pitch stability"
            return "Strong core tone"
        
        elif exercise_key == 'song':
            expression = analysis.get('musical_expression_score', 0)
            if expression < 75:
                return "Enhance musical expression"
            return "Expressive performance"
        
        elif exercise_key == 'improvisation':
            creativity = analysis.get('creativity_score', 0)
            if creativity < 75:
                return "Explore more creative sounds"
            return "Creative improvisation"
        
        return "Continue practicing"
    
    def update_analysis_summary(self):
        """Update detailed analysis summary."""
        analysis_text = self.generate_analysis_summary()
        self.analysis_text.setPlainText(analysis_text)
        
        recommendations_text = self.generate_recommendations()
        self.recommendations_text.setPlainText(recommendations_text)
    
    def generate_analysis_summary(self) -> str:
        """Generate detailed analysis summary."""
        if 'exercises' not in self.session_data:
            return "No analysis data available."
        
        summary = "DETAILED ANALYSIS SUMMARY\n"
        summary += "=" * 50 + "\n\n"
        
        exercises = ['glissando', 'core_tone', 'song', 'improvisation']
        exercise_names = ['Glissando', 'Core Tone', 'Song', 'Improvisation']
        
        for exercise_key, exercise_name in zip(exercises, exercise_names):
            if exercise_key in self.session_data['exercises']:
                exercise_data = self.session_data['exercises'][exercise_key]
                analysis = exercise_data.get('analysis_results', {})
                
                summary += f"{exercise_name.upper()} EXERCISE:\n"
                summary += "-" * 20 + "\n"
                
                if exercise_key == 'glissando':
                    summary += f"Pitch Range: {analysis.get('pitch_range_semitones', 0):.1f} semitones\n"
                    summary += f"Smoothness: {analysis.get('smoothness_score', 0):.1f}%\n"
                    summary += f"Accuracy: {analysis.get('accuracy_score', 0):.1f}%\n"
                
                elif exercise_key == 'core_tone':
                    summary += f"Pitch Stability: {analysis.get('pitch_stability_score', 0):.1f}%\n"
                    summary += f"Breath Control: {analysis.get('breath_control_score', 0):.1f}%\n"
                    summary += f"Tone Quality: {analysis.get('tone_quality_score', 0):.1f}%\n"
                
                elif exercise_key == 'song':
                    summary += f"Musical Expression: {analysis.get('musical_expression_score', 0):.1f}%\n"
                    summary += f"Diction Clarity: {analysis.get('diction_clarity_score', 0):.1f}%\n"
                    summary += f"Emotional Expression: {analysis.get('emotional_expression_score', 0):.1f}%\n"
                
                elif exercise_key == 'improvisation':
                    summary += f"Creativity: {analysis.get('creativity_score', 0):.1f}%\n"
                    summary += f"Pitch Variety: {analysis.get('pitch_variety_score', 0):.1f}%\n"
                    summary += f"Vocal Flexibility: {analysis.get('vocal_flexibility_score', 0):.1f}%\n"
                
                summary += f"Overall Quality: {analysis.get(f'{exercise_key}_quality', 'Unknown')}\n\n"
        
        return summary
    
    def generate_recommendations(self) -> str:
        """Generate recommendations based on analysis."""
        if 'exercises' not in self.session_data:
            return "No recommendations available."
        
        recommendations = "RECOMMENDATIONS\n"
        recommendations += "=" * 20 + "\n\n"
        
        # Overall recommendations
        overall_score = self.calculate_overall_score()
        
        if overall_score >= 85:
            recommendations += "Excellent session! Continue with current practice routine.\n\n"
        elif overall_score >= 75:
            recommendations += "Good session with room for improvement. Focus on identified areas.\n\n"
        elif overall_score >= 65:
            recommendations += "Fair session. Consider additional practice and targeted exercises.\n\n"
        else:
            recommendations += "Session shows areas needing attention. Consider more frequent practice.\n\n"
        
        # Exercise-specific recommendations
        exercises = ['glissando', 'core_tone', 'song', 'improvisation']
        exercise_names = ['Glissando', 'Core Tone', 'Song', 'Improvisation']
        
        for exercise_key, exercise_name in zip(exercises, exercise_names):
            if exercise_key in self.session_data['exercises']:
                exercise_data = self.session_data['exercises'][exercise_key]
                analysis = exercise_data.get('analysis_results', {})
                
                # Get quality score
                quality_key = f"{exercise_key}_quality"
                quality = analysis.get(quality_key, 'Unknown')
                
                if quality in ['Needs Improvement', 'Fair']:
                    recommendations += f"{exercise_name}: {self.get_recommendations(exercise_key, exercise_data)}\n"
        
        return recommendations
    
    def calculate_overall_score(self) -> float:
        """Calculate overall session score."""
        if 'exercises' not in self.session_data:
            return 0.0
        
        scores = []
        exercises = ['glissando', 'core_tone', 'song', 'improvisation']
        
        for exercise_key in exercises:
            if exercise_key in self.session_data['exercises']:
                exercise_data = self.session_data['exercises'][exercise_key]
                analysis = exercise_data.get('analysis_results', {})
                
                # Get the main quality score for each exercise
                if exercise_key == 'glissando':
                    score = analysis.get('smoothness_score', 0)
                elif exercise_key == 'core_tone':
                    score = analysis.get('pitch_stability_score', 0)
                elif exercise_key == 'song':
                    score = analysis.get('musical_expression_score', 0)
                elif exercise_key == 'improvisation':
                    score = analysis.get('creativity_score', 0)
                else:
                    score = 0
                
                if score > 0:
                    scores.append(score)
        
        return sum(scores) / len(scores) if scores else 0.0
    
    def validate_step(self) -> bool:
        """Validate review step completion."""
        # Review step is always valid once reached
        return True
    
    def isComplete(self) -> bool:
        """Check if the page is complete and ready to proceed."""
        return self.validate_step()
    
    def validatePage(self) -> bool:
        """Validate the page data."""
        return self.validate_step()
    
    def nextId(self) -> int:
        """Get next step ID."""
        return -1  # No next step - this is the final step
