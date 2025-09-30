"""
Clinical Report Generator for Voice Analysis Tool

This module generates clinical reports optimized for therapeutic settings,
focusing on plain language, visual clarity, and interdisciplinary communication.
Based on research showing that visualizing voice data makes effects comprehensible
to non-specialists and interdisciplinary teams.
"""

import os
import io
import tempfile
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
import matplotlib.pyplot as plt
import matplotlib.backends.backend_pdf
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.platypus import PageBreak, KeepTogether, Frame, PageTemplate
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend


class ClinicalReportGenerator:
    """Generates clinical reports optimized for therapeutic settings."""
    
    def __init__(self):
        """Initialize the clinical report generator."""
        self.styles = getSampleStyleSheet()
        self.setup_clinical_styles()
        self.temp_dir = tempfile.mkdtemp()
        
    def setup_clinical_styles(self):
        """Setup clinical-focused paragraph styles."""
        # Clinical title style
        self.styles.add(ParagraphStyle(
            name='ClinicalTitle',
            parent=self.styles['Title'],
            fontSize=24,
            spaceAfter=20,
            alignment=TA_CENTER,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold'
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=10,
            spaceBefore=15,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold',
            borderWidth=1,
            borderColor=colors.lightblue,
            borderPadding=5
        ))
        
        # Clinical interpretation style
        self.styles.add(ParagraphStyle(
            name='ClinicalInterpretation',
            parent=self.styles['Normal'],
            fontSize=12,
            spaceAfter=8,
            spaceBefore=8,
            alignment=TA_JUSTIFY,
            textColor=colors.darkgreen,
            fontName='Helvetica',
            leftIndent=20,
            rightIndent=20,
            backColor=colors.lightgrey
        ))
        
        # Key finding style
        self.styles.add(ParagraphStyle(
            name='KeyFinding',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=6,
            spaceBefore=6,
            alignment=TA_LEFT,
            textColor=colors.darkred,
            fontName='Helvetica-Bold',
            leftIndent=10
        ))
        
        # Metric value style
        self.styles.add(ParagraphStyle(
            name='MetricValue',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=4,
            alignment=TA_LEFT,
            textColor=colors.black,
            fontName='Helvetica-Bold'
        ))
        
        # Plain text style
        self.styles.add(ParagraphStyle(
            name='PlainText',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=6,
            alignment=TA_JUSTIFY,
            textColor=colors.black,
            fontName='Helvetica'
        ))
        
    def generate_clinical_summary(self, session, output_path: str) -> str:
        """
        Generate a one-page clinical summary optimized for interdisciplinary teams.
        
        Args:
            session: Enhanced Session object
            output_path: Path where to save the PDF file
            
        Returns:
            str: Path to the generated PDF file
        """
        doc = SimpleDocTemplate(output_path, pagesize=A4, 
                              rightMargin=72, leftMargin=72,
                              topMargin=72, bottomMargin=18)
        
        story = []
        
        # Header
        story.append(self._create_clinical_header(session))
        story.append(Spacer(1, 20))
        
        # Executive Summary
        story.append(self._create_executive_summary(session))
        story.append(Spacer(1, 15))
        
        # Key Findings
        story.append(self._create_key_findings(session))
        story.append(Spacer(1, 15))
        
        # Visual Summary
        story.append(self._create_visual_summary(session))
        story.append(Spacer(1, 15))
        
        # Clinical Recommendations
        story.append(self._create_clinical_recommendations(session))
        
        # Build PDF
        doc.build(story)
        return output_path
        
    def _create_clinical_header(self, session) -> Paragraph:
        """Create clinical report header."""
        session_date = session.session_date.strftime("%B %d, %Y")
        header_text = f"""
        <b>Voice Analysis Clinical Report</b><br/>
        <i>Patient: {session.patient_name} | Session Date: {session_date}</i><br/>
        <i>Session ID: {session.session_id[:8]}...</i>
        """
        return Paragraph(header_text, self.styles['ClinicalTitle'])
        
    def _create_executive_summary(self, session) -> List:
        """Create executive summary section."""
        elements = []
        
        # Section header
        elements.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        
        # Generate summary text
        summary_text = self._generate_executive_summary_text(session)
        elements.append(Paragraph(summary_text, self.styles['PlainText']))
        
        return elements
        
    def _generate_executive_summary_text(self, session) -> str:
        """Generate plain language executive summary."""
        # Analyze session data
        exercise_data = self._analyze_session_data(session)
        
        # Generate narrative summary
        summary_parts = []
        
        # Overall session assessment
        if exercise_data['total_exercises'] > 0:
            summary_parts.append(f"This session included {exercise_data['total_exercises']} vocal exercises.")
            
            # Voice quality assessment
            if exercise_data['avg_voice_quality']:
                quality_desc = self._describe_voice_quality(exercise_data['avg_voice_quality'])
                summary_parts.append(f"Overall voice quality: {quality_desc}")
            
            # Pitch range assessment
            if exercise_data['pitch_range']:
                pitch_desc = self._describe_pitch_range(exercise_data['pitch_range'])
                summary_parts.append(f"Pitch range: {pitch_desc}")
            
            # Energy and expression
            if exercise_data['vocal_energy']:
                energy_desc = self._describe_vocal_energy(exercise_data['vocal_energy'])
                summary_parts.append(f"Vocal energy: {energy_desc}")
        
        # Clinical observations
        if exercise_data['clinical_observations']:
            summary_parts.append("Key clinical observations:")
            for obs in exercise_data['clinical_observations']:
                summary_parts.append(f"• {obs}")
        
        return " ".join(summary_parts)
        
    def _create_key_findings(self, session) -> List:
        """Create key findings section."""
        elements = []
        
        # Section header
        elements.append(Paragraph("Key Findings", self.styles['SectionHeader']))
        
        # Analyze session data
        exercise_data = self._analyze_session_data(session)
        
        # Create findings table
        findings_data = self._generate_findings_table(exercise_data)
        
        if findings_data:
            table = Table(findings_data, colWidths=[2*inch, 4*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            elements.append(table)
        
        return elements
        
    def _create_visual_summary(self, session) -> List:
        """Create visual summary with charts."""
        elements = []
        
        # Section header
        elements.append(Paragraph("Visual Summary", self.styles['SectionHeader']))
        
        # Generate visualizations
        try:
            # Create pitch contour visualization
            pitch_chart_path = self._create_pitch_contour_chart(session)
            if pitch_chart_path and os.path.exists(pitch_chart_path):
                img = Image(pitch_chart_path, width=6*inch, height=3*inch)
                elements.append(img)
                elements.append(Spacer(1, 10))
            
            # Create formant visualization
            formant_chart_path = self._create_formant_chart(session)
            if formant_chart_path and os.path.exists(formant_chart_path):
                img = Image(formant_chart_path, width=6*inch, height=3*inch)
                elements.append(img)
                
        except Exception as e:
            elements.append(Paragraph(f"Visualization generation error: {str(e)}", 
                                    self.styles['PlainText']))
        
        return elements
        
    def _create_clinical_recommendations(self, session) -> List:
        """Create clinical recommendations section."""
        elements = []
        
        # Section header
        elements.append(Paragraph("Clinical Recommendations", self.styles['SectionHeader']))
        
        # Generate recommendations
        recommendations = self._generate_clinical_recommendations(session)
        
        for rec in recommendations:
            elements.append(Paragraph(f"• {rec}", self.styles['PlainText']))
        
        return elements
        
    def _analyze_session_data(self, session) -> Dict:
        """Analyze session data for clinical interpretation."""
        exercise_data = {
            'total_exercises': 0,
            'avg_voice_quality': None,
            'pitch_range': None,
            'vocal_energy': None,
            'clinical_observations': [],
            'exercises': {}
        }
        
        # Analyze each exercise
        for exercise_name in ['glissando', 'core_tone', 'song', 'improvisation']:
            exercise = session.get_exercise_data(exercise_name)
            if exercise and exercise.analysis_results:
                exercise_data['total_exercises'] += 1
                exercise_data['exercises'][exercise_name] = exercise.analysis_results
                
                # Extract key metrics
                self._extract_exercise_metrics(exercise_name, exercise.analysis_results, exercise_data)
        
        return exercise_data
        
    def _extract_exercise_metrics(self, exercise_name: str, analysis_results: Dict, exercise_data: Dict):
        """Extract and aggregate metrics from exercise analysis."""
        # Voice quality metrics
        if 'jitter_local' in analysis_results and 'shimmer_local' in analysis_results:
            jitter = analysis_results['jitter_local']
            shimmer = analysis_results['shimmer_local']
            
            # Calculate voice quality score (lower is better)
            quality_score = 1.0 - min(1.0, (jitter + shimmer) / 2.0)
            
            if exercise_data['avg_voice_quality'] is None:
                exercise_data['avg_voice_quality'] = quality_score
            else:
                exercise_data['avg_voice_quality'] = (exercise_data['avg_voice_quality'] + quality_score) / 2
        
        # Pitch range metrics
        if 'f0_semitones' in analysis_results:
            pitch_range = analysis_results['f0_semitones']
            
            if exercise_data['pitch_range'] is None:
                exercise_data['pitch_range'] = pitch_range
            else:
                exercise_data['pitch_range'] = max(exercise_data['pitch_range'], pitch_range)
        
        # Vocal energy metrics
        if 'mean_intensity' in analysis_results:
            intensity = analysis_results['mean_intensity']
            
            if exercise_data['vocal_energy'] is None:
                exercise_data['vocal_energy'] = intensity
            else:
                exercise_data['vocal_energy'] = (exercise_data['vocal_energy'] + intensity) / 2
        
        # Generate clinical observations
        self._generate_clinical_observations(exercise_name, analysis_results, exercise_data)
        
    def _generate_clinical_observations(self, exercise_name: str, analysis_results: Dict, exercise_data: Dict):
        """Generate clinical observations from analysis results."""
        observations = []
        
        # Pitch stability
        if 'jitter_local' in analysis_results:
            jitter = analysis_results['jitter_local']
            if jitter > 0.05:
                observations.append(f"Pitch instability noted in {exercise_name} (jitter: {jitter:.3f})")
            elif jitter < 0.02:
                observations.append(f"Excellent pitch stability in {exercise_name}")
        
        # Vocal intensity
        if 'mean_intensity' in analysis_results:
            intensity = analysis_results['mean_intensity']
            if intensity < 50:
                observations.append(f"Soft voice production in {exercise_name}")
            elif intensity > 80:
                observations.append(f"Strong vocal projection in {exercise_name}")
        
        # Pitch range
        if 'f0_semitones' in analysis_results:
            range_semitones = analysis_results['f0_semitones']
            if range_semitones > 12:
                observations.append(f"Wide pitch range demonstrated in {exercise_name} ({range_semitones:.1f} semitones)")
            elif range_semitones < 6:
                observations.append(f"Limited pitch range in {exercise_name} ({range_semitones:.1f} semitones)")
        
        exercise_data['clinical_observations'].extend(observations)
        
    def _describe_voice_quality(self, quality_score: float) -> str:
        """Describe voice quality in plain language."""
        if quality_score > 0.8:
            return "Excellent - clear, stable voice production"
        elif quality_score > 0.6:
            return "Good - generally clear with minor variations"
        elif quality_score > 0.4:
            return "Fair - some voice quality issues present"
        else:
            return "Poor - significant voice quality concerns"
            
    def _describe_pitch_range(self, pitch_range: float) -> str:
        """Describe pitch range in plain language."""
        if pitch_range > 12:
            return f"Wide range ({pitch_range:.1f} semitones) - good vocal flexibility"
        elif pitch_range > 8:
            return f"Moderate range ({pitch_range:.1f} semitones) - adequate flexibility"
        else:
            return f"Limited range ({pitch_range:.1f} semitones) - may benefit from range exercises"
            
    def _describe_vocal_energy(self, energy: float) -> str:
        """Describe vocal energy in plain language."""
        if energy > 70:
            return f"Strong projection ({energy:.1f} dB) - good vocal power"
        elif energy > 50:
            return f"Moderate projection ({energy:.1f} dB) - adequate vocal power"
        else:
            return f"Soft voice ({energy:.1f} dB) - may benefit from projection exercises"
            
    def _generate_findings_table(self, exercise_data: Dict) -> List[List[str]]:
        """Generate key findings table."""
        findings = []
        
        # Voice Quality
        if exercise_data['avg_voice_quality'] is not None:
            quality_desc = self._describe_voice_quality(exercise_data['avg_voice_quality'])
            findings.append(["Voice Quality", quality_desc])
        
        # Pitch Range
        if exercise_data['pitch_range'] is not None:
            pitch_desc = self._describe_pitch_range(exercise_data['pitch_range'])
            findings.append(["Pitch Range", pitch_desc])
        
        # Vocal Energy
        if exercise_data['vocal_energy'] is not None:
            energy_desc = self._describe_vocal_energy(exercise_data['vocal_energy'])
            findings.append(["Vocal Energy", energy_desc])
        
        return findings
        
    def _create_pitch_contour_chart(self, session) -> Optional[str]:
        """Create pitch contour visualization."""
        try:
            # Find exercise with pitch data
            pitch_data = None
            exercise_name = None
            
            for ex_name in ['glissando', 'core_tone', 'song', 'improvisation']:
                exercise = session.get_exercise_data(ex_name)
                if exercise and exercise.analysis_results and 'f0' in exercise.analysis_results:
                    pitch_data = exercise.analysis_results['f0']
                    exercise_name = ex_name
                    break
            
            if pitch_data is None:
                return None
                
            # Create plot
            fig, ax = plt.subplots(figsize=(10, 4))
            
            # Plot pitch contour
            time_axis = np.linspace(0, len(pitch_data) * 0.01, len(pitch_data))  # Assuming 100ms frames
            valid_pitch = pitch_data[pitch_data > 0]  # Remove unvoiced frames
            valid_time = time_axis[pitch_data > 0]
            
            ax.plot(valid_time, valid_pitch, 'b-', linewidth=2, label='Pitch Contour')
            ax.set_xlabel('Time (seconds)')
            ax.set_ylabel('Frequency (Hz)')
            ax.set_title(f'Pitch Contour - {exercise_name.replace("_", " ").title()}')
            ax.grid(True, alpha=0.3)
            ax.legend()
            
            # Save to temporary file
            chart_path = os.path.join(self.temp_dir, f'pitch_contour_{exercise_name}.png')
            plt.savefig(chart_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return chart_path
            
        except Exception as e:
            print(f"Error creating pitch contour chart: {e}")
            return None
            
    def _create_formant_chart(self, session) -> Optional[str]:
        """Create formant visualization."""
        try:
            # Find exercise with formant data
            formant_data = None
            exercise_name = None
            
            for ex_name in ['glissando', 'core_tone', 'song', 'improvisation']:
                exercise = session.get_exercise_data(ex_name)
                if exercise and exercise.analysis_results:
                    # Look for formant data
                    formants = []
                    for i in range(1, 4):
                        if f'F{i}' in exercise.analysis_results:
                            formants.append(exercise.analysis_results[f'F{i}'])
                    
                    if formants:
                        formant_data = formants
                        exercise_name = ex_name
                        break
            
            if formant_data is None:
                return None
                
            # Create plot
            fig, ax = plt.subplots(figsize=(10, 4))
            
            # Plot formants
            formant_labels = [f'F{i+1}' for i in range(len(formant_data))]
            formant_values = formant_data
            
            bars = ax.bar(formant_labels, formant_values, color=['red', 'green', 'blue'][:len(formant_data)])
            ax.set_xlabel('Formant')
            ax.set_ylabel('Frequency (Hz)')
            ax.set_title(f'Formant Analysis - {exercise_name.replace("_", " ").title()}')
            ax.grid(True, alpha=0.3)
            
            # Add value labels on bars
            for bar, value in zip(bars, formant_values):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 50,
                       f'{value:.0f} Hz', ha='center', va='bottom')
            
            # Save to temporary file
            chart_path = os.path.join(self.temp_dir, f'formant_analysis_{exercise_name}.png')
            plt.savefig(chart_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return chart_path
            
        except Exception as e:
            print(f"Error creating formant chart: {e}")
            return None
            
    def _generate_clinical_recommendations(self, session) -> List[str]:
        """Generate clinical recommendations based on session data."""
        recommendations = []
        exercise_data = self._analyze_session_data(session)
        
        # Voice quality recommendations
        if exercise_data['avg_voice_quality'] is not None:
            if exercise_data['avg_voice_quality'] < 0.4:
                recommendations.append("Consider voice therapy focusing on vocal fold coordination and breath support")
            elif exercise_data['avg_voice_quality'] < 0.6:
                recommendations.append("Continue current therapy with emphasis on voice quality exercises")
        
        # Pitch range recommendations
        if exercise_data['pitch_range'] is not None:
            if exercise_data['pitch_range'] < 6:
                recommendations.append("Implement pitch range expansion exercises (glissandos, scales)")
            elif exercise_data['pitch_range'] > 12:
                recommendations.append("Excellent pitch range - consider advanced vocal exercises")
        
        # Vocal energy recommendations
        if exercise_data['vocal_energy'] is not None:
            if exercise_data['vocal_energy'] < 50:
                recommendations.append("Focus on vocal projection and breath support exercises")
            elif exercise_data['vocal_energy'] > 80:
                recommendations.append("Strong vocal projection - monitor for vocal strain")
        
        # General recommendations
        if exercise_data['total_exercises'] > 0:
            recommendations.append("Continue regular voice analysis sessions to track progress")
            recommendations.append("Consider interdisciplinary collaboration with speech-language pathologist")
        
        return recommendations


def generate_clinical_summary(session, output_path: str) -> str:
    """
    Convenience function to generate a clinical summary report.
    
    Args:
        session: Enhanced Session object
        output_path: Path where to save the PDF file
        
    Returns:
        str: Path to the generated PDF file
    """
    generator = ClinicalReportGenerator()
    return generator.generate_clinical_summary(session, output_path)
