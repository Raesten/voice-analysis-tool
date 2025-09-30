# Research Features Guide - Voice Analysis Tool

## Overview

This guide outlines the advanced research features implemented in the Voice Analysis Tool, designed to support comprehensive voice analysis studies and research applications. The tool now includes VOIAS-2 features, advanced formant analysis, depression-specific markers, and extensive data export capabilities.

## 🔬 Research Mode Features

### Research Mode Toggle
- **Toggle Button**: Easy switch between clinical and research modes
- **Advanced Interface**: Comprehensive research analysis interface
- **Separate Tab**: Dedicated research mode tab with advanced features
- **Mode Indicators**: Clear visual indicators of current mode

### Research Interface Components
- **VOIAS-2 Analysis Tab**: Jitter, shimmer, and HNR analysis
- **Formant Analysis Tab**: F1-F4 frequencies and bandwidths
- **Depression Markers Tab**: Depression-specific voice indicators
- **Spectral Analysis Tab**: Spectral and cepstral features
- **Data Export Tab**: Comprehensive data export options

## 📊 VOIAS-2 Acoustic Features

### Jitter Analysis (Pitch Stability)
- **Local Jitter**: Period-to-period variation in fundamental frequency
- **RAP Jitter**: Relative Average Perturbation (3-point average)
- **PPQ5 Jitter**: 5-point Period Perturbation Quotient
- **Interpretation**: Higher jitter indicates less stable pitch

### Shimmer Analysis (Amplitude Stability)
- **Local Shimmer**: Cycle-to-cycle amplitude variation
- **APQ3 Shimmer**: 3-point Amplitude Perturbation Quotient
- **APQ5 Shimmer**: 5-point Amplitude Perturbation Quotient
- **Interpretation**: Higher shimmer indicates amplitude instability

### Harmonics-to-Noise Ratio (HNR)
- **HNR Mean**: Average harmonics-to-noise ratio in dB
- **HNR Standard Deviation**: Variability in HNR across frames
- **Interpretation**: Higher HNR indicates cleaner voice quality

### Clinical Significance
- **Voice Disorders**: Jitter and shimmer are key indicators of voice pathology
- **Aging**: Natural increase in jitter and shimmer with age
- **Fatigue**: Voice instability increases with vocal fatigue
- **Neurological Conditions**: Abnormal jitter/shimmer patterns in neurological disorders

## 🎵 Advanced Formant Analysis

### Formant Frequencies (F1-F4)
- **F1 Mean/Std**: First formant frequency and variability
- **F2 Mean/Std**: Second formant frequency and variability
- **F3 Mean/Std**: Third formant frequency and variability
- **F4 Mean/Std**: Fourth formant frequency and variability

### Formant Bandwidths
- **F1-F4 Bandwidths**: Frequency spread of each formant
- **Resonance Quality**: Narrower bandwidths indicate clearer resonance
- **Vocal Tract Configuration**: Formants reflect vocal tract shape

### Research Applications
- **Vowel Analysis**: Formant patterns for vowel identification
- **Speaker Characteristics**: Individual vocal tract characteristics
- **Emotional Expression**: Formant changes with emotional state
- **Language Studies**: Cross-linguistic formant comparisons

## 🧠 Depression-Specific Markers

### Depression Risk Assessment
- **Depression Risk Score**: Composite score (0-1) based on multiple markers
- **Voice Stability**: Overall voice stability assessment
- **Energy Score**: Vocal energy and projection assessment

### Individual Markers
- **F0 Depression Indicator**: Lower F0 associated with depression
- **Jitter Depression Indicator**: Higher jitter in depressed voices
- **Shimmer Depression Indicator**: Higher shimmer in depressed voices
- **HNR Depression Indicator**: Lower HNR in depressed voices

### Research Foundation
- **Clinical Studies**: Based on research showing voice changes in depression
- **Objective Measures**: Quantifiable markers for depression assessment
- **Longitudinal Tracking**: Monitor changes over time
- **Treatment Response**: Assess response to therapy

### Interpretation Guidelines
| Risk Score | Interpretation | Clinical Action |
|------------|----------------|-----------------|
| 0.0-0.2 | Low Risk | Continue monitoring |
| 0.2-0.5 | Moderate Risk | Enhanced monitoring |
| 0.5-0.8 | High Risk | Clinical assessment recommended |
| 0.8-1.0 | Very High Risk | Immediate clinical attention |

## 🌊 Spectral and Cepstral Features

### Spectral Features
- **Spectral Centroid**: Brightness of voice (mean and std)
- **Spectral Rolloff**: Frequency rolloff point (mean and std)
- **Spectral Bandwidth**: Spectral spread (mean and std)
- **Spectral Slope**: Spectral tilt and energy distribution

### Cepstral Features
- **Cepstral Peak Prominence (CPP)**: Voice clarity and periodicity
- **MFCC Coefficients**: Mel-frequency cepstral coefficients
- **Spectral Contrast**: Spectral peak prominence

### Research Applications
- **Voice Quality Assessment**: Objective voice quality measures
- **Speaker Recognition**: Individual voice characteristics
- **Emotion Recognition**: Spectral changes with emotional state
- **Pathology Detection**: Abnormal spectral patterns

## 📈 Data Export and Analysis

### Export Formats
- **CSV**: Comma-separated values for statistical analysis
- **Excel**: Spreadsheet format with multiple sheets
- **JSON**: Structured data format for programming
- **MATLAB**: .mat files for MATLAB analysis

### Export Options
- **VOIAS-2 Features**: Jitter, shimmer, HNR data
- **Formant Analysis**: F1-F4 frequencies and bandwidths
- **Depression Markers**: Risk scores and indicators
- **Spectral Features**: Spectral and cepstral measures

### Data Structure
```json
{
  "basic_features": {
    "mean_f0": 185.2,
    "f0_std": 12.5,
    "mean_intensity": 65.3
  },
  "voias2_features": {
    "jitter_local": 0.0023,
    "shimmer_local": 0.0456,
    "hnr": 18.7
  },
  "formant_analysis": {
    "f1_mean": 750.2,
    "f2_mean": 1200.5,
    "f1_bandwidth_mean": 85.3
  },
  "depression_markers": {
    "depression_risk_score": 0.34,
    "voice_stability": 0.78
  }
}
```

## 🔬 Research Applications

### Clinical Research
- **Voice Disorder Studies**: Objective assessment of voice pathology
- **Treatment Efficacy**: Measure response to voice therapy
- **Longitudinal Studies**: Track changes over time
- **Comparative Studies**: Compare different populations

### Psychological Research
- **Depression Studies**: Voice markers for depression assessment
- **Emotion Research**: Voice changes with emotional state
- **Personality Studies**: Voice characteristics and personality
- **Stress Research**: Voice changes under stress

### Linguistic Research
- **Phonetic Studies**: Detailed acoustic analysis
- **Language Acquisition**: Voice development studies
- **Cross-linguistic Studies**: Language-specific voice patterns
- **Sociolinguistic Research**: Voice and social factors

### Medical Research
- **Neurological Studies**: Voice changes in neurological conditions
- **Aging Research**: Voice changes with age
- **Rehabilitation Studies**: Voice recovery after injury
- **Drug Studies**: Effects of medications on voice

## 📊 Statistical Analysis Support

### Descriptive Statistics
- **Mean and Standard Deviation**: For all continuous measures
- **Range and Quartiles**: Distribution characteristics
- **Correlation Analysis**: Relationships between measures

### Comparative Analysis
- **Group Comparisons**: Statistical tests between groups
- **Before/After Analysis**: Treatment effect assessment
- **Longitudinal Analysis**: Change over time
- **Cross-sectional Studies**: Population comparisons

### Advanced Analytics
- **Machine Learning**: Feature selection and classification
- **Dimensionality Reduction**: PCA, LDA for feature analysis
- **Clustering**: Group similar voice patterns
- **Regression Analysis**: Predictive modeling

## 🎯 Research Workflow

### Data Collection
1. **Enable Research Mode**: Toggle research mode on
2. **Record Audio**: Use standard recording procedures
3. **Advanced Analysis**: Automatic comprehensive analysis
4. **Review Results**: Examine all analysis tabs
5. **Export Data**: Choose appropriate export format

### Data Analysis
1. **Import Data**: Load exported data into analysis software
2. **Statistical Analysis**: Perform required statistical tests
3. **Visualization**: Create charts and graphs
4. **Interpretation**: Analyze results in research context
5. **Publication**: Use data for research publications

### Quality Control
- **Validation**: Verify analysis accuracy
- **Reproducibility**: Ensure consistent results
- **Documentation**: Record analysis parameters
- **Peer Review**: Validate findings with colleagues

## 🔧 Technical Specifications

### Analysis Parameters
- **Sample Rate**: 44.1 kHz (configurable)
- **Frame Length**: 2048 samples
- **Hop Length**: 512 samples
- **Window Function**: Hamming window
- **Overlap**: 75% for spectral analysis

### Performance Metrics
- **Analysis Time**: 5-10 seconds for comprehensive analysis
- **Memory Usage**: Optimized for large datasets
- **Accuracy**: Validated against reference implementations
- **Reliability**: Robust error handling

### System Requirements
- **Python 3.7+**: Required for advanced features
- **NumPy/SciPy**: Numerical computing
- **Librosa**: Audio analysis
- **Matplotlib**: Visualization
- **Pandas**: Data manipulation

## 📚 Research Documentation

### Method Documentation
- **Analysis Methods**: Detailed description of algorithms
- **Parameter Settings**: All analysis parameters documented
- **Validation Studies**: Accuracy and reliability testing
- **Reference Implementations**: Comparison with standard tools

### Publication Support
- **Data Export**: Multiple formats for different journals
- **Statistical Output**: Ready for statistical analysis
- **Visualization**: High-quality charts and graphs
- **Reproducibility**: Complete analysis documentation

### Collaboration Features
- **Data Sharing**: Secure data export and sharing
- **Version Control**: Track analysis versions
- **Annotation**: Add research notes and comments
- **Collaboration**: Multi-user research support

## 🎉 Conclusion

The Voice Analysis Tool now provides comprehensive research capabilities that support a wide range of voice analysis studies. With VOIAS-2 features, advanced formant analysis, depression-specific markers, and extensive data export options, the tool is well-suited for:

- **Clinical Research**: Voice disorder and treatment studies
- **Psychological Research**: Depression and emotion studies
- **Linguistic Research**: Phonetic and sociolinguistic studies
- **Medical Research**: Neurological and aging studies

The research mode provides a clean separation between clinical and research features, ensuring that advanced analysis capabilities don't overwhelm the clinical interface while providing researchers with the tools they need for comprehensive voice analysis studies.

For additional research support or technical questions, consult the built-in research documentation or contact the development team.
