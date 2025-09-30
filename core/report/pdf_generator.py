"""
PDF Report Generator

This module generates comprehensive PDF reports with analysis results,
charts, and visualizations suitable for sharing with interdisciplinary teams.
"""

import os
import io
from datetime import datetime
from typing import Dict, List, Optional
import matplotlib.pyplot as plt
import matplotlib.backends.backend_pdf
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.platypus import PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import numpy as np


class PDFReportGenerator:
    """Generates PDF reports for voice analysis sessions."""
    
    def __init__(self):
        """Initialize the PDF generator."""
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
        
    def setup_custom_styles(self):
        """Setup custom paragraph styles."""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=18,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        ))
        
        # Heading style
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading1'],
            fontSize=14,
            spaceAfter=12,
            spaceBefore=12,
            textColor=colors.darkblue
        ))
        
        # Subheading style
        self.styles.add(ParagraphStyle(
            name='CustomSubHeading',
            parent=self.styles['Heading2'],
            fontSize=12,
            spaceAfter=8,
            spaceBefore=8,
            textColor=colors.darkgreen
        ))
        
        # Normal text style
        self.styles.add(ParagraphStyle(
            name='CustomNormal',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6
        ))
        
    def generate_report(self, session, output_path: str) -> str:
        """
        Generate a comprehensive PDF report for a session.
        
        Args:
            session: Session object containing recordings and analysis
            output_path: Path where to save the PDF file
            
        Returns:
            str: Path to the generated PDF file
        """
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Build the report content
        story = []
        
        # Title page
        story.extend(self._create_title_page(session))
        story.append(PageBreak())
        
        # Executive summary
        story.extend(self._create_executive_summary(session))
        story.append(PageBreak())
        
        # Detailed analysis for each recording
        for recording in session.recordings:
            if recording.analysis_results:
                story.extend(self._create_recording_analysis(recording))
                story.append(PageBreak())
                
        # Session comparison
        if len(session.recordings) > 1:
            story.extend(self._create_session_comparison(session))
            story.append(PageBreak())
            
        # Appendices
        story.extend(self._create_appendices(session))
        
        # Build PDF
        doc.build(story)
        
        return output_path
        
    def _create_title_page(self, session) -> List:
        """Create the title page."""
        elements = []
        
        # Title
        elements.append(Paragraph("Voice Analysis Report", self.styles['CustomTitle']))
        elements.append(Spacer(1, 20))
        
        # Session information
        session_info = [
            ["Session Name:", session.name],
            ["Patient ID:", session.patient_id or "N/A"],
            ["Date:", session.created_at.strftime("%Y-%m-%d %H:%M")],
            ["Description:", session.description or "N/A"],
            ["Number of Recordings:", str(len(session.recordings))],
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
        summary_text = f"""
        This report presents a comprehensive analysis of {len(session.recordings)} voice recordings 
        from session "{session.name}". The analysis includes fundamental frequency (pitch) measurements, 
        formant analysis, voice quality assessment, and spectral characteristics.
        
        Key findings:
        • Average recording duration: {stats['avg_duration']:.2f} seconds
        • Mean fundamental frequency: {stats['avg_f0']:.1f} Hz
        • Voice quality score: {stats['avg_quality']:.2f}/1.0
        • Analysis completed: {datetime.now().strftime('%Y-%m-%d %H:%M')}
        """
        
        elements.append(Paragraph(summary_text, self.styles['CustomNormal']))
        elements.append(Spacer(1, 20))
        
        # Summary table
        summary_data = [
            ["Metric", "Value", "Range"],
            ["Recordings", str(len(session.recordings)), "N/A"],
            ["Avg Duration (s)", f"{stats['avg_duration']:.2f}", f"{stats['min_duration']:.2f} - {stats['max_duration']:.2f}"],
            ["Avg F0 (Hz)", f"{stats['avg_f0']:.1f}", f"{stats['min_f0']:.1f} - {stats['max_f0']:.1f}"],
            ["Avg Quality", f"{stats['avg_quality']:.2f}", f"{stats['min_quality']:.2f} - {stats['max_quality']:.2f}"],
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
        
    def _create_recording_analysis(self, recording) -> List:
        """Create detailed analysis for a single recording."""
        elements = []
        
        # Recording header
        elements.append(Paragraph(f"Recording Analysis: {recording.name}", self.styles['CustomHeading']))
        elements.append(Spacer(1, 12))
        
        # Recording info
        info_text = f"""
        <b>Recording Information:</b><br/>
        Duration: {recording.duration:.2f} seconds<br/>
        Sample Rate: {recording.sample_rate} Hz<br/>
        Timestamp: {recording.timestamp.strftime('%Y-%m-%d %H:%M:%S')}<br/>
        Notes: {recording.notes or 'None'}
        """
        elements.append(Paragraph(info_text, self.styles['CustomNormal']))
        elements.append(Spacer(1, 12))
        
        # Analysis results
        if recording.analysis_results:
            elements.extend(self._create_analysis_tables(recording.analysis_results))
            
        return elements
        
    def _create_analysis_tables(self, results: Dict) -> List:
        """Create tables for analysis results."""
        elements = []
        
        # Pitch analysis
        if 'pitch' in results and 'error' not in results['pitch']:
            elements.append(Paragraph("Pitch Analysis", self.styles['CustomSubHeading']))
            pitch_data = self._format_pitch_data(results['pitch'])
            pitch_table = Table(pitch_data, colWidths=[2*inch, 1.5*inch])
            pitch_table.setStyle(self._get_table_style())
            elements.append(pitch_table)
            elements.append(Spacer(1, 12))
            
        # Formant analysis
        if 'formants' in results and 'error' not in results['formants']:
            elements.append(Paragraph("Formant Analysis", self.styles['CustomSubHeading']))
            formant_data = self._format_formant_data(results['formants'])
            formant_table = Table(formant_data, colWidths=[2*inch, 1.5*inch])
            formant_table.setStyle(self._get_table_style())
            elements.append(formant_table)
            elements.append(Spacer(1, 12))
            
        # Voice quality
        if 'voice_quality' in results and 'error' not in results['voice_quality']:
            elements.append(Paragraph("Voice Quality", self.styles['CustomSubHeading']))
            quality_data = self._format_quality_data(results['voice_quality'])
            quality_table = Table(quality_data, colWidths=[2*inch, 1.5*inch])
            quality_table.setStyle(self._get_table_style())
            elements.append(quality_table)
            elements.append(Spacer(1, 12))
            
        return elements
        
    def _create_session_comparison(self, session) -> List:
        """Create session comparison section."""
        elements = []
        
        elements.append(Paragraph("Session Comparison", self.styles['CustomHeading']))
        elements.append(Spacer(1, 12))
        
        # Compare recordings
        if len(session.recordings) >= 2:
            comparison_data = self._compare_recordings(session.recordings)
            comparison_table = Table(comparison_data, colWidths=[1.5*inch, 1*inch, 1*inch, 1*inch])
            comparison_table.setStyle(self._get_table_style())
            elements.append(comparison_table)
            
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
        """
        elements.append(Paragraph(tech_text, self.styles['CustomNormal']))
        
        return elements
        
    def _calculate_session_statistics(self, session) -> Dict:
        """Calculate statistics for the entire session."""
        stats = {
            'avg_duration': 0,
            'min_duration': 0,
            'max_duration': 0,
            'avg_f0': 0,
            'min_f0': 0,
            'max_f0': 0,
            'avg_quality': 0,
            'min_quality': 0,
            'max_quality': 0
        }
        
        durations = []
        f0_values = []
        quality_values = []
        
        for recording in session.recordings:
            durations.append(recording.duration)
            
            if recording.analysis_results:
                # Extract F0 values
                if 'pitch' in recording.analysis_results and 'error' not in recording.analysis_results['pitch']:
                    f0_values.append(recording.analysis_results['pitch'].get('mean_f0', 0))
                    
                # Extract quality values
                if 'voice_quality' in recording.analysis_results and 'error' not in recording.analysis_results['voice_quality']:
                    quality_values.append(recording.analysis_results['voice_quality'].get('voice_quality_score', 0))
                    
        if durations:
            stats['avg_duration'] = np.mean(durations)
            stats['min_duration'] = np.min(durations)
            stats['max_duration'] = np.max(durations)
            
        if f0_values:
            stats['avg_f0'] = np.mean(f0_values)
            stats['min_f0'] = np.min(f0_values)
            stats['max_f0'] = np.max(f0_values)
            
        if quality_values:
            stats['avg_quality'] = np.mean(quality_values)
            stats['min_quality'] = np.min(quality_values)
            stats['max_quality'] = np.max(quality_values)
            
        return stats
        
    def _format_pitch_data(self, pitch_data: Dict) -> List:
        """Format pitch data for table display."""
        data = [["Metric", "Value"]]
        
        metrics = [
            ("Mean F0 (Hz)", "mean_f0"),
            ("F0 Std (Hz)", "std_f0"),
            ("Min F0 (Hz)", "min_f0"),
            ("Max F0 (Hz)", "max_f0"),
            ("F0 Range (Hz)", "f0_range"),
            ("Voicing Ratio", "voicing_ratio")
        ]
        
        for label, key in metrics:
            if key in pitch_data:
                value = pitch_data[key]
                if isinstance(value, float):
                    data.append([label, f"{value:.2f}"])
                else:
                    data.append([label, str(value)])
                    
        return data
        
    def _format_formant_data(self, formant_data: Dict) -> List:
        """Format formant data for table display."""
        data = [["Formant", "Frequency (Hz)"]]
        
        for key, value in formant_data.items():
            if key.startswith('F') and isinstance(value, (int, float)):
                data.append([key, f"{value:.1f}"])
                
        return data
        
    def _format_quality_data(self, quality_data: Dict) -> List:
        """Format voice quality data for table display."""
        data = [["Metric", "Value"]]
        
        metrics = [
            ("Jitter", "jitter"),
            ("Shimmer", "shimmer"),
            ("Quality Score", "voice_quality_score")
        ]
        
        for label, key in metrics:
            if key in quality_data:
                value = quality_data[key]
                if isinstance(value, float):
                    data.append([label, f"{value:.4f}"])
                else:
                    data.append([label, str(value)])
                    
        return data
        
    def _compare_recordings(self, recordings: List) -> List:
        """Compare recordings and return comparison data."""
        data = [["Recording", "Duration (s)", "Mean F0 (Hz)", "Quality Score"]]
        
        for recording in recordings:
            duration = f"{recording.duration:.2f}"
            f0 = "N/A"
            quality = "N/A"
            
            if recording.analysis_results:
                if 'pitch' in recording.analysis_results and 'error' not in recording.analysis_results['pitch']:
                    f0 = f"{recording.analysis_results['pitch'].get('mean_f0', 0):.1f}"
                    
                if 'voice_quality' in recording.analysis_results and 'error' not in recording.analysis_results['voice_quality']:
                    quality = f"{recording.analysis_results['voice_quality'].get('voice_quality_score', 0):.2f}"
                    
            data.append([recording.name, duration, f0, quality])
            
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
