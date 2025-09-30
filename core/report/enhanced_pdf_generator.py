"""
Enhanced PDF Report Generator

This module generates comprehensive PDF reports for the enhanced session data structure,
including patient information, exercise results, analysis metrics, clinician ratings,
and visualizations.
"""

import os
import io
import tempfile
from datetime import datetime
from typing import Dict, List, Optional, Any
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


class EnhancedPDFReportGenerator:
    """Generates comprehensive PDF reports for enhanced voice analysis sessions."""
    
    def __init__(self):
        """Initialize the PDF generator."""
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
        self.temp_dir = tempfile.mkdtemp()
        
    def setup_custom_styles(self):
        """Setup custom paragraph styles."""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=20,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold'
        ))
        
        # Heading style
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=12,
            spaceBefore=12,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold'
        ))
        
        # Subheading style
        self.styles.add(ParagraphStyle(
            name='CustomSubHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=8,
            spaceBefore=8,
            textColor=colors.darkgreen,
            fontName='Helvetica-Bold'
        ))
        
        # Normal text style
        self.styles.add(ParagraphStyle(
            name='CustomNormal',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=6,
            alignment=TA_JUSTIFY
        ))
        
        # Small text style
        self.styles.add(ParagraphStyle(
            name='CustomSmall',
            parent=self.styles['Normal'],
            fontSize=9,
            spaceAfter=4,
            textColor=colors.grey
        ))
        
    def generate_report(self, session, output_path: str, include_charts: bool = True) -> str:
        """
        Generate a comprehensive PDF report for an enhanced session.
        
        Args:
            session: Enhanced Session object containing exercise data
            output_path: Path where to save the PDF file
            include_charts: Whether to include visualizations in the report
            
        Returns:
            str: Path to the generated PDF file
        """
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        # Build the report content
        story = []
        
        # Title page
        story.extend(self._create_title_page(session))
        story.append(PageBreak())
        
        # Executive summary
        story.extend(self._create_executive_summary(session))
        story.append(PageBreak())
        
        # Patient information
        story.extend(self._create_patient_info(session))
        story.append(Spacer(1, 20))
        
        # Exercise analysis for each completed exercise
        completed_exercises = session.get_completed_exercises()
        for exercise_name in completed_exercises:
            exercise_data = session.get_exercise_data(exercise_name)
            if exercise_data:
                story.extend(self._create_exercise_analysis(exercise_name, exercise_data, include_charts))
                story.append(PageBreak())
        
        # Session comparison (if multiple exercises completed)
        if len(completed_exercises) > 1:
            story.extend(self._create_session_comparison(session, completed_exercises))
            story.append(PageBreak())
            
        # Appendices
        story.extend(self._create_appendices(session))
        
        # Build PDF
        doc.build(story)
        
        # Clean up temporary files
        self._cleanup_temp_files()
        
        return output_path
        
    def _create_title_page(self, session) -> List:
        """Create the title page."""
        elements = []
        
        # Title
        elements.append(Paragraph("Voice Analysis Report", self.styles['CustomTitle']))
        elements.append(Spacer(1, 20))
        
        # Session information
        session_info = [
            ["Patient Name:", session.patient_name or "Not specified"],
            ["Patient ID:", session.patient_id or "Not specified"],
            ["Session Date:", session.session_date.strftime("%Y-%m-%d %H:%M")],
            ["Session ID:", session.session_id[:8] + "..."],
            ["Completed Exercises:", str(len(session.get_completed_exercises()))],
        ]
        
        session_table = Table(session_info, colWidths=[2*inch, 4*inch])
        session_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('BACKGROUND', (0, 0), (-1, -1), colors.lightgrey),
        ]))
        
        elements.append(session_table)
        elements.append(Spacer(1, 30))
        
        # Report metadata
        elements.append(Paragraph(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", 
                                 self.styles['CustomNormal']))
        elements.append(Paragraph("Voice Analysis Tool v1.0", self.styles['CustomNormal']))
        
        return elements
        
    def _create_executive_summary(self, session) -> List:
        """Create the executive summary section."""
        elements = []
        
        elements.append(Paragraph("Executive Summary", self.styles['CustomHeading']))
        elements.append(Spacer(1, 12))
        
        # Calculate session statistics
        stats = self._calculate_session_statistics(session)
        
        # Summary text
        completed_exercises = session.get_completed_exercises()
        summary_text = f"""
        This report presents a comprehensive analysis of {len(completed_exercises)} vocal exercises 
        from a session conducted on {session.session_date.strftime('%Y-%m-%d')} for patient 
        {session.patient_name or 'Unknown'}. The analysis includes fundamental frequency (pitch) 
        measurements, formant analysis, voice quality assessment, and spectral characteristics.
        
        <b>Key Findings:</b><br/>
        • Number of completed exercises: {len(completed_exercises)}<br/>
        • Average analysis quality score: {stats['avg_quality']:.2f}/1.0<br/>
        • Mean fundamental frequency: {stats['avg_f0']:.1f} Hz<br/>
        • Voice quality classification: {stats['quality_classification']}<br/>
        • Analysis completed: {datetime.now().strftime('%Y-%m-%d %H:%M')}
        """
        
        elements.append(Paragraph(summary_text, self.styles['CustomNormal']))
        elements.append(Spacer(1, 20))
        
        # Summary table
        summary_data = [
            ["Metric", "Value", "Range"],
            ["Exercises Completed", str(len(completed_exercises)), "N/A"],
            ["Avg Quality Score", f"{stats['avg_quality']:.2f}", f"{stats['min_quality']:.2f} - {stats['max_quality']:.2f}"],
            ["Avg F0 (Hz)", f"{stats['avg_f0']:.1f}", f"{stats['min_f0']:.1f} - {stats['max_f0']:.1f}"],
            ["Avg Intensity (dB)", f"{stats['avg_intensity']:.1f}", f"{stats['min_intensity']:.1f} - {stats['max_intensity']:.1f}"],
        ]
        
        summary_table = Table(summary_data, colWidths=[2*inch, 1.5*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(summary_table)
        
        return elements
        
    def _create_patient_info(self, session) -> List:
        """Create patient information section."""
        elements = []
        
        elements.append(Paragraph("Patient Information", self.styles['CustomHeading']))
        elements.append(Spacer(1, 12))
        
        # Patient details
        patient_info = [
            ["Patient Name:", session.patient_name or "Not specified"],
            ["Patient ID:", session.patient_id or "Not specified"],
            ["Session Date:", session.session_date.strftime("%Y-%m-%d %H:%M")],
            ["Session ID:", session.session_id],
        ]
        
        patient_table = Table(patient_info, colWidths=[2*inch, 4*inch])
        patient_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        
        elements.append(patient_table)
        
        # Session notes
        if session.session_notes:
            elements.append(Spacer(1, 12))
            elements.append(Paragraph("Session Notes", self.styles['CustomSubHeading']))
            elements.append(Paragraph(session.session_notes, self.styles['CustomNormal']))
        
        return elements
        
    def _create_exercise_analysis(self, exercise_name: str, exercise_data, include_charts: bool = True) -> List:
        """Create detailed analysis for a single exercise."""
        elements = []
        
        # Exercise header
        exercise_display_name = exercise_name.replace('_', ' ').title()
        elements.append(Paragraph(f"Exercise Analysis: {exercise_display_name}", self.styles['CustomHeading']))
        elements.append(Spacer(1, 12))
        
        # Exercise info
        info_text = f"""
        <b>Exercise Information:</b><br/>
        Exercise Type: {exercise_display_name}<br/>
        Audio File: {os.path.basename(exercise_data.audio_file_path) if exercise_data.audio_file_path else 'Not available'}<br/>
        Recording Time: {exercise_data.recording_timestamp.strftime('%Y-%m-%d %H:%M:%S') if exercise_data.recording_timestamp else 'Not available'}<br/>
        Notes: {exercise_data.notes or 'None'}
        """
        elements.append(Paragraph(info_text, self.styles['CustomNormal']))
        elements.append(Spacer(1, 12))
        
        # Analysis results
        if exercise_data.analysis_results:
            elements.extend(self._create_analysis_tables(exercise_data.analysis_results))
            
        # Clinician ratings
        if exercise_data.clinician_ratings:
            elements.append(Spacer(1, 12))
            elements.extend(self._create_ratings_section(exercise_data.clinician_ratings))
            
        # Charts (if requested and available)
        if include_charts and exercise_data.audio_file_path and os.path.exists(exercise_data.audio_file_path):
            elements.append(Spacer(1, 12))
            elements.extend(self._create_exercise_charts(exercise_name, exercise_data))
            
        return elements
        
    def _create_analysis_tables(self, results: Dict) -> List:
        """Create tables for analysis results."""
        elements = []
        
        # Fundamental frequency analysis
        if 'mean_f0' in results and results['mean_f0'] > 0:
            elements.append(Paragraph("Fundamental Frequency Analysis", self.styles['CustomSubHeading']))
            f0_data = self._format_f0_data(results)
            f0_table = Table(f0_data, colWidths=[2*inch, 1.5*inch])
            f0_table.setStyle(self._get_table_style())
            elements.append(f0_table)
            elements.append(Spacer(1, 12))
            
        # Intensity analysis
        if 'mean_intensity' in results:
            elements.append(Paragraph("Intensity Analysis", self.styles['CustomSubHeading']))
            intensity_data = self._format_intensity_data(results)
            intensity_table = Table(intensity_data, colWidths=[2*inch, 1.5*inch])
            intensity_table.setStyle(self._get_table_style())
            elements.append(intensity_table)
            elements.append(Spacer(1, 12))
            
        # Formant analysis
        formant_data = self._format_formant_data(results)
        if len(formant_data) > 1:  # More than just header
            elements.append(Paragraph("Formant Analysis", self.styles['CustomSubHeading']))
            formant_table = Table(formant_data, colWidths=[2*inch, 1.5*inch])
            formant_table.setStyle(self._get_table_style())
            elements.append(formant_table)
            elements.append(Spacer(1, 12))
            
        # Voice quality analysis
        quality_data = self._format_quality_data(results)
        if len(quality_data) > 1:  # More than just header
            elements.append(Paragraph("Voice Quality Analysis", self.styles['CustomSubHeading']))
            quality_table = Table(quality_data, colWidths=[2*inch, 1.5*inch])
            quality_table.setStyle(self._get_table_style())
            elements.append(quality_table)
            elements.append(Spacer(1, 12))
            
        # Spectral analysis
        spectral_data = self._format_spectral_data(results)
        if len(spectral_data) > 1:  # More than just header
            elements.append(Paragraph("Spectral Analysis", self.styles['CustomSubHeading']))
            spectral_table = Table(spectral_data, colWidths=[2*inch, 1.5*inch])
            spectral_table.setStyle(self._get_table_style())
            elements.append(spectral_table)
            elements.append(Spacer(1, 12))
            
        # Classification results
        if 'classification' in results:
            elements.append(Paragraph("Voice Classification", self.styles['CustomSubHeading']))
            classification_data = self._format_classification_data(results['classification'])
            classification_table = Table(classification_data, colWidths=[2*inch, 1.5*inch])
            classification_table.setStyle(self._get_table_style())
            elements.append(classification_table)
            
        return elements
        
    def _create_ratings_section(self, ratings: Dict) -> List:
        """Create clinician ratings section."""
        elements = []
        
        elements.append(Paragraph("Clinician Ratings", self.styles['CustomSubHeading']))
        
        # Format ratings data
        ratings_data = [["Rating Category", "Score (1-5)"]]
        
        rating_categories = {
            'loudness': 'Loudness',
            'richness': 'Richness',
            'breathiness_tension': 'Breathiness/Tension',
            'stability': 'Stability',
            'resonance': 'Resonance Placement'
        }
        
        for key, label in rating_categories.items():
            if key in ratings and ratings[key] is not None:
                score = ratings[key]
                if isinstance(score, (int, float)):
                    ratings_data.append([label, f"{score}/5"])
                else:
                    ratings_data.append([label, str(score)])
        
        if len(ratings_data) > 1:  # More than just header
            ratings_table = Table(ratings_data, colWidths=[2*inch, 1.5*inch])
            ratings_table.setStyle(self._get_table_style())
            elements.append(ratings_table)
        else:
            elements.append(Paragraph("No clinician ratings available.", self.styles['CustomNormal']))
            
        return elements
        
    def _create_exercise_charts(self, exercise_name: str, exercise_data) -> List:
        """Create charts for the exercise."""
        elements = []
        
        try:
            # Create waveform chart
            waveform_path = self._create_waveform_chart(exercise_data.audio_file_path, exercise_name)
            if waveform_path and os.path.exists(waveform_path):
                elements.append(Paragraph("Waveform Visualization", self.styles['CustomSubHeading']))
                elements.append(Image(waveform_path, width=6*inch, height=3*inch))
                elements.append(Spacer(1, 12))
            
            # Create spectrogram chart
            spectrogram_path = self._create_spectrogram_chart(exercise_data.audio_file_path, exercise_name)
            if spectrogram_path and os.path.exists(spectrogram_path):
                elements.append(Paragraph("Spectrogram Visualization", self.styles['CustomSubHeading']))
                elements.append(Image(spectrogram_path, width=6*inch, height=3*inch))
                elements.append(Spacer(1, 12))
                
        except Exception as e:
            elements.append(Paragraph(f"Chart generation failed: {str(e)}", self.styles['CustomSmall']))
            
        return elements
        
    def _create_waveform_chart(self, audio_file_path: str, exercise_name: str) -> Optional[str]:
        """Create a waveform chart."""
        try:
            import librosa
            import matplotlib.pyplot as plt
            
            # Load audio
            y, sr = librosa.load(audio_file_path, sr=None)
            
            # Create figure
            plt.figure(figsize=(10, 4))
            plt.plot(np.linspace(0, len(y)/sr, len(y)), y)
            plt.title(f'Waveform - {exercise_name.replace("_", " ").title()}')
            plt.xlabel('Time (seconds)')
            plt.ylabel('Amplitude')
            plt.grid(True, alpha=0.3)
            
            # Save to temporary file
            temp_path = os.path.join(self.temp_dir, f'waveform_{exercise_name}.png')
            plt.savefig(temp_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return temp_path
            
        except Exception as e:
            print(f"Error creating waveform chart: {e}")
            return None
            
    def _create_spectrogram_chart(self, audio_file_path: str, exercise_name: str) -> Optional[str]:
        """Create a spectrogram chart."""
        try:
            import librosa
            import matplotlib.pyplot as plt
            
            # Load audio
            y, sr = librosa.load(audio_file_path, sr=None)
            
            # Create spectrogram
            D = librosa.amplitude_to_db(np.abs(librosa.stft(y)), ref=np.max)
            
            # Create figure
            plt.figure(figsize=(10, 4))
            librosa.display.specshow(D, y_axis='hz', x_axis='time', sr=sr)
            plt.colorbar(format='%+2.0f dB')
            plt.title(f'Spectrogram - {exercise_name.replace("_", " ").title()}')
            plt.xlabel('Time (seconds)')
            plt.ylabel('Frequency (Hz)')
            
            # Save to temporary file
            temp_path = os.path.join(self.temp_dir, f'spectrogram_{exercise_name}.png')
            plt.savefig(temp_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return temp_path
            
        except Exception as e:
            print(f"Error creating spectrogram chart: {e}")
            return None
        
    def _create_session_comparison(self, session, completed_exercises: List[str]) -> List:
        """Create session comparison section."""
        elements = []
        
        elements.append(Paragraph("Exercise Comparison", self.styles['CustomHeading']))
        elements.append(Spacer(1, 12))
        
        # Compare exercises
        comparison_data = [["Exercise", "Mean F0 (Hz)", "Quality Score", "Loudness Rating", "Richness Rating"]]
        
        for exercise_name in completed_exercises:
            exercise_data = session.get_exercise_data(exercise_name)
            if exercise_data and exercise_data.analysis_results:
                analysis = exercise_data.analysis_results
                ratings = exercise_data.clinician_ratings
                
                # Get values
                f0 = f"{analysis.get('mean_f0', 0):.1f}" if analysis.get('mean_f0', 0) > 0 else "N/A"
                quality = f"{analysis.get('classification', {}).get('quality_score', 0):.2f}" if 'classification' in analysis else "N/A"
                loudness = f"{ratings.get('loudness', 'N/A')}/5" if ratings.get('loudness') is not None else "N/A"
                richness = f"{ratings.get('richness', 'N/A')}/5" if ratings.get('richness') is not None else "N/A"
                
                comparison_data.append([
                    exercise_name.replace('_', ' ').title(),
                    f0,
                    quality,
                    loudness,
                    richness
                ])
        
        if len(comparison_data) > 1:  # More than just header
            comparison_table = Table(comparison_data, colWidths=[1.5*inch, 1*inch, 1*inch, 1*inch, 1*inch])
            comparison_table.setStyle(self._get_table_style())
            elements.append(comparison_table)
        else:
            elements.append(Paragraph("Insufficient data for comparison.", self.styles['CustomNormal']))
            
        return elements
        
    def _create_appendices(self, session) -> List:
        """Create appendices section."""
        elements = []
        
        elements.append(Paragraph("Appendices", self.styles['CustomHeading']))
        elements.append(Spacer(1, 12))
        
        # Technical details
        elements.append(Paragraph("Technical Details", self.styles['CustomSubHeading']))
        tech_text = """
        <b>Analysis Methods:</b><br/>
        • Fundamental frequency extraction using Praat's autocorrelation method<br/>
        • Formant analysis using Burg's method<br/>
        • Voice quality measures (jitter, shimmer) calculated using Praat algorithms<br/>
        • Spectral features computed using librosa library<br/>
        • All analyses performed on mono audio at 44.1 kHz sample rate<br/><br/>
        
        <b>Quality Metrics:</b><br/>
        • Jitter: Measure of pitch period variability (lower is better)<br/>
        • Shimmer: Measure of amplitude variability (lower is better)<br/>
        • Voice Quality Score: Composite score (0-1, higher is better)<br/>
        • Clinician Ratings: 1-5 scale for subjective assessment<br/><br/>
        
        <b>Report Generation:</b><br/>
        • Generated by Voice Analysis Tool v1.0<br/>
        • Report timestamp: {timestamp}<br/>
        • Session ID: {session_id}
        """.format(
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            session_id=session.session_id
        )
        elements.append(Paragraph(tech_text, self.styles['CustomNormal']))
        
        return elements
        
    def _calculate_session_statistics(self, session) -> Dict:
        """Calculate statistics for the entire session."""
        stats = {
            'avg_quality': 0.0,
            'min_quality': 0.0,
            'max_quality': 0.0,
            'avg_f0': 0.0,
            'min_f0': 0.0,
            'max_f0': 0.0,
            'avg_intensity': 0.0,
            'min_intensity': 0.0,
            'max_intensity': 0.0,
            'quality_classification': 'Unknown'
        }
        
        f0_values = []
        intensity_values = []
        quality_values = []
        
        for exercise_name, exercise in session.exercises.items():
            if not session.has_exercise_data(exercise_name):
                continue
                
            analysis = exercise.analysis_results
            
            # Extract F0 values
            if 'mean_f0' in analysis and analysis['mean_f0'] > 0:
                f0_values.append(analysis['mean_f0'])
                
            # Extract intensity values
            if 'mean_intensity' in analysis:
                intensity_values.append(analysis['mean_intensity'])
                
            # Extract quality values
            if 'classification' in analysis and 'quality_score' in analysis['classification']:
                quality_values.append(analysis['classification']['quality_score'])
        
        # Calculate statistics
        if f0_values:
            stats['avg_f0'] = np.mean(f0_values)
            stats['min_f0'] = np.min(f0_values)
            stats['max_f0'] = np.max(f0_values)
            
        if intensity_values:
            stats['avg_intensity'] = np.mean(intensity_values)
            stats['min_intensity'] = np.min(intensity_values)
            stats['max_intensity'] = np.max(intensity_values)
            
        if quality_values:
            stats['avg_quality'] = np.mean(quality_values)
            stats['min_quality'] = np.min(quality_values)
            stats['max_quality'] = np.max(quality_values)
            
            # Determine overall quality classification
            if stats['avg_quality'] > 0.8:
                stats['quality_classification'] = 'Excellent'
            elif stats['avg_quality'] > 0.6:
                stats['quality_classification'] = 'Good'
            elif stats['avg_quality'] > 0.4:
                stats['quality_classification'] = 'Fair'
            else:
                stats['quality_classification'] = 'Poor'
                
        return stats
        
    def _format_f0_data(self, results: Dict) -> List:
        """Format F0 data for table display."""
        data = [["Metric", "Value"]]
        
        metrics = [
            ("Mean F0 (Hz)", "mean_f0"),
            ("Min F0 (Hz)", "min_f0"),
            ("Max F0 (Hz)", "max_f0"),
            ("F0 Range (Hz)", "f0_range"),
            ("F0 Std (Hz)", "f0_std"),
            ("F0 Range (semitones)", "f0_semitones"),
            ("Voicing Ratio", "voicing_ratio")
        ]
        
        for label, key in metrics:
            if key in results and results[key] is not None:
                value = results[key]
                if isinstance(value, (int, float)):
                    data.append([label, f"{value:.2f}"])
                else:
                    data.append([label, str(value)])
                    
        return data
        
    def _format_intensity_data(self, results: Dict) -> List:
        """Format intensity data for table display."""
        data = [["Metric", "Value"]]
        
        metrics = [
            ("Mean Intensity (dB)", "mean_intensity"),
            ("Max Intensity (dB)", "max_intensity"),
            ("Intensity Range (dB)", "intensity_range"),
            ("Intensity Std (dB)", "intensity_std")
        ]
        
        for label, key in metrics:
            if key in results and results[key] is not None:
                value = results[key]
                if isinstance(value, (int, float)):
                    data.append([label, f"{value:.2f}"])
                else:
                    data.append([label, str(value)])
                    
        return data
        
    def _format_formant_data(self, results: Dict) -> List:
        """Format formant data for table display."""
        data = [["Formant", "Frequency (Hz)"]]
        
        for i in range(1, 6):  # F1 to F5
            key = f'F{i}'
            if key in results and results[key] is not None:
                value = results[key]
                if isinstance(value, (int, float)) and value > 0:
                    data.append([key, f"{value:.1f}"])
                    
        return data
        
    def _format_quality_data(self, results: Dict) -> List:
        """Format voice quality data for table display."""
        data = [["Metric", "Value"]]
        
        metrics = [
            ("Jitter (local)", "jitter_local"),
            ("Jitter (rap)", "jitter_rap"),
            ("Jitter (ppq5)", "jitter_ppq5"),
            ("Shimmer (local)", "shimmer_local"),
            ("Shimmer (apq3)", "shimmer_apq3"),
            ("Shimmer (apq5)", "shimmer_apq5"),
            ("Shimmer (apq11)", "shimmer_apq11")
        ]
        
        for label, key in metrics:
            if key in results and results[key] is not None:
                value = results[key]
                if isinstance(value, (int, float)):
                    data.append([label, f"{value:.4f}"])
                else:
                    data.append([label, str(value)])
                    
        return data
        
    def _format_spectral_data(self, results: Dict) -> List:
        """Format spectral data for table display."""
        data = [["Metric", "Value"]]
        
        metrics = [
            ("Spectral Centroid (Hz)", "spectral_centroid"),
            ("Spectral Rolloff (Hz)", "spectral_rolloff"),
            ("Spectral Bandwidth (Hz)", "spectral_bandwidth"),
            ("Zero Crossing Rate", "zero_crossing_rate")
        ]
        
        for label, key in metrics:
            if key in results and results[key] is not None:
                value = results[key]
                if isinstance(value, (int, float)):
                    data.append([label, f"{value:.2f}"])
                else:
                    data.append([label, str(value)])
                    
        return data
        
    def _format_classification_data(self, classification: Dict) -> List:
        """Format classification data for table display."""
        data = [["Category", "Classification"]]
        
        categories = [
            ("Pitch Category", "pitch_category"),
            ("Voice Quality", "quality"),
            ("Brightness", "brightness"),
            ("Voice Type", "voice_type")
        ]
        
        for label, key in categories:
            if key in classification and classification[key]:
                data.append([label, str(classification[key])])
                
        return data
        
    def _get_table_style(self):
        """Get standard table style."""
        return TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ])
        
    def _cleanup_temp_files(self):
        """Clean up temporary files."""
        try:
            import shutil
            shutil.rmtree(self.temp_dir)
        except Exception as e:
            print(f"Error cleaning up temporary files: {e}")


def generate_enhanced_pdf_report(session, output_path: str, include_charts: bool = True) -> str:
    """
    Convenience function to generate an enhanced PDF report.
    
    Args:
        session: Enhanced Session object
        output_path: Path where to save the PDF file
        include_charts: Whether to include visualizations
        
    Returns:
        str: Path to the generated PDF file
    """
    generator = EnhancedPDFReportGenerator()
    return generator.generate_report(session, output_path, include_charts)
