"""
Unit Tests for Individual Metric Classes

This module provides comprehensive unit tests for each metric class,
ensuring they work correctly in isolation and can be easily maintained.
"""

import unittest
import numpy as np
import tempfile
import os
import sys
import parselmouth
from unittest.mock import patch, MagicMock

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from analysis.metric_classes import (
    BasicInfoMetric, PitchMetric, IntensityMetric, SpectralMetric,
    FormantMetric, VoiceQualityMetric, TimingMetric, ClassificationMetric,
    create_metric
)


class TestBasicInfoMetric(unittest.TestCase):
    """Test cases for BasicInfoMetric."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sample_rate = 44100
        self.duration = 2.0
        self.audio_data = np.random.randn(int(self.sample_rate * self.duration))
        self.sound = parselmouth.Sound(self.audio_data, self.sample_rate)
    
    def test_duration_metric(self):
        """Test duration calculation."""
        metric = BasicInfoMetric("duration")
        results = metric.compute(self.audio_data, self.sample_rate, self.sound)
        
        self.assertIn("duration", results)
        self.assertAlmostEqual(results["duration"], self.duration, places=2)
        self.assertIn("rms_amplitude", results)
        self.assertIn("zero_crossing_rate", results)
    
    def test_sample_rate_metric(self):
        """Test sample rate metric."""
        metric = BasicInfoMetric("sample_rate")
        results = metric.compute(self.audio_data, self.sample_rate, self.sound)
        
        self.assertIn("sample_rate", results)
        self.assertEqual(results["sample_rate"], self.sample_rate)
    
    def test_invalid_input(self):
        """Test handling of invalid input."""
        metric = BasicInfoMetric("duration")
        
        # Test with None audio data
        results = metric.compute(None, self.sample_rate, self.sound)
        self.assertEqual(results["duration"], None)
        
        # Test with empty audio data
        results = metric.compute(np.array([]), self.sample_rate, self.sound)
        self.assertEqual(results["duration"], None)
        
        # Test with invalid sample rate
        results = metric.compute(self.audio_data, 0, self.sound)
        self.assertEqual(results["duration"], None)


class TestPitchMetric(unittest.TestCase):
    """Test cases for PitchMetric."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sample_rate = 44100
        self.duration = 2.0
        
        # Create a test tone with known frequency
        t = np.linspace(0, self.duration, int(self.sample_rate * self.duration))
        self.f0 = 220.0  # A3 note
        self.audio_data = np.sin(2 * np.pi * self.f0 * t)
        self.sound = parselmouth.Sound(self.audio_data, self.sample_rate)
    
    def test_mean_f0_metric(self):
        """Test mean F0 calculation."""
        metric = PitchMetric("mean_f0", {"pitch_floor": 50.0, "pitch_ceiling": 500.0})
        results = metric.compute(self.audio_data, self.sample_rate, self.sound)
        
        self.assertIn("mean_f0", results)
        self.assertIsNotNone(results["mean_f0"])
        self.assertGreater(results["mean_f0"], 0)
        # Should be close to our test frequency
        self.assertAlmostEqual(results["mean_f0"], self.f0, delta=10.0)
    
    def test_f0_range_metric(self):
        """Test F0 range calculation."""
        metric = PitchMetric("f0_range", {"pitch_floor": 50.0, "pitch_ceiling": 500.0})
        results = metric.compute(self.audio_data, self.sample_rate, self.sound)
        
        self.assertIn("f0_range", results)
        self.assertIsNotNone(results["f0_range"])
        self.assertGreaterEqual(results["f0_range"], 0)
    
    def test_voicing_ratio_metric(self):
        """Test voicing ratio calculation."""
        metric = PitchMetric("voicing_ratio", {"pitch_floor": 50.0, "pitch_ceiling": 500.0})
        results = metric.compute(self.audio_data, self.sample_rate, self.sound)
        
        self.assertIn("voicing_ratio", results)
        self.assertIsNotNone(results["voicing_ratio"])
        self.assertGreaterEqual(results["voicing_ratio"], 0)
        self.assertLessEqual(results["voicing_ratio"], 1)
    
    def test_no_sound_object(self):
        """Test handling when sound object is None."""
        metric = PitchMetric("mean_f0")
        results = metric.compute(self.audio_data, self.sample_rate, None)
        
        self.assertEqual(results["mean_f0"], None)


class TestIntensityMetric(unittest.TestCase):
    """Test cases for IntensityMetric."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sample_rate = 44100
        self.duration = 2.0
        self.audio_data = np.random.randn(int(self.sample_rate * self.duration))
        self.sound = parselmouth.Sound(self.audio_data, self.sample_rate)
    
    def test_mean_intensity_metric(self):
        """Test mean intensity calculation."""
        metric = IntensityMetric("mean_intensity")
        results = metric.compute(self.audio_data, self.sample_rate, self.sound)
        
        self.assertIn("mean_intensity", results)
        self.assertIsNotNone(results["mean_intensity"])
        self.assertIn("intensity_range", results)
        self.assertIn("intensity_std", results)
    
    def test_intensity_range_metric(self):
        """Test intensity range calculation."""
        metric = IntensityMetric("intensity_range")
        results = metric.compute(self.audio_data, self.sample_rate, self.sound)
        
        self.assertIn("intensity_range", results)
        self.assertIsNotNone(results["intensity_range"])
        self.assertGreaterEqual(results["intensity_range"], 0)


class TestSpectralMetric(unittest.TestCase):
    """Test cases for SpectralMetric."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sample_rate = 44100
        self.duration = 2.0
        self.audio_data = np.random.randn(int(self.sample_rate * self.duration))
    
    def test_spectral_centroid_metric(self):
        """Test spectral centroid calculation."""
        metric = SpectralMetric("spectral_centroid")
        results = metric.compute(self.audio_data, self.sample_rate)
        
        self.assertIn("spectral_centroid", results)
        self.assertIsNotNone(results["spectral_centroid"])
        self.assertGreater(results["spectral_centroid"], 0)
        self.assertIn("spectral_rolloff", results)
        self.assertIn("spectral_bandwidth", results)
        self.assertIn("mfccs", results)
    
    def test_mfcc_metric(self):
        """Test MFCC calculation."""
        metric = SpectralMetric("mfccs", {"n_mfcc": 13})
        results = metric.compute(self.audio_data, self.sample_rate)
        
        self.assertIn("mfccs", results)
        self.assertIsNotNone(results["mfccs"])
        self.assertIn("mean", results["mfccs"])
        self.assertIn("std", results["mfccs"])
        self.assertEqual(len(results["mfccs"]["mean"]), 13)
        self.assertEqual(len(results["mfccs"]["std"]), 13)


class TestFormantMetric(unittest.TestCase):
    """Test cases for FormantMetric."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sample_rate = 44100
        self.duration = 2.0
        
        # Create a vowel-like sound with formants
        t = np.linspace(0, self.duration, int(self.sample_rate * self.duration))
        # Simple formant simulation
        self.audio_data = (np.sin(2 * np.pi * 800 * t) + 
                          0.5 * np.sin(2 * np.pi * 1200 * t) + 
                          0.3 * np.sin(2 * np.pi * 2500 * t))
        self.sound = parselmouth.Sound(self.audio_data, self.sample_rate)
    
    def test_f1_mean_metric(self):
        """Test F1 mean calculation."""
        metric = FormantMetric("f1_mean", {"max_formant": 5500.0})
        results = metric.compute(self.audio_data, self.sample_rate, self.sound)
        
        self.assertIn("f1_mean", results)
        self.assertIn("f2_mean", results)
        self.assertIn("f3_mean", results)
        # Note: Formant detection might fail on synthetic data
        # so we just check that the keys exist
    
    def test_no_sound_object(self):
        """Test handling when sound object is None."""
        metric = FormantMetric("f1_mean")
        results = metric.compute(self.audio_data, self.sample_rate, None)
        
        self.assertEqual(results["f1_mean"], None)


class TestVoiceQualityMetric(unittest.TestCase):
    """Test cases for VoiceQualityMetric."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sample_rate = 44100
        self.duration = 2.0
        self.audio_data = np.random.randn(int(self.sample_rate * self.duration))
        self.sound = parselmouth.Sound(self.audio_data, self.sample_rate)
    
    def test_jitter_metric(self):
        """Test jitter calculation."""
        metric = VoiceQualityMetric("jitter_local")
        results = metric.compute(self.audio_data, self.sample_rate, self.sound)
        
        self.assertIn("jitter_local", results)
        self.assertIn("shimmer_local", results)
        self.assertIn("hnr", results)
        # Note: These might be None if analysis fails on random data
    
    def test_no_sound_object(self):
        """Test handling when sound object is None."""
        metric = VoiceQualityMetric("jitter_local")
        results = metric.compute(self.audio_data, self.sample_rate, None)
        
        self.assertEqual(results["jitter_local"], None)


class TestTimingMetric(unittest.TestCase):
    """Test cases for TimingMetric."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sample_rate = 44100
        self.duration = 2.0
        self.audio_data = np.random.randn(int(self.sample_rate * self.duration))
    
    def test_speaking_rate_metric(self):
        """Test speaking rate calculation."""
        metric = TimingMetric("speaking_rate")
        results = metric.compute(self.audio_data, self.sample_rate)
        
        self.assertIn("speaking_rate", results)
        self.assertIsNotNone(results["speaking_rate"])
        self.assertGreaterEqual(results["speaking_rate"], 0)
        self.assertIn("pause_ratio", results)
        self.assertGreaterEqual(results["pause_ratio"], 0)
        self.assertLessEqual(results["pause_ratio"], 1)
    
    def test_pause_ratio_metric(self):
        """Test pause ratio calculation."""
        metric = TimingMetric("pause_ratio")
        results = metric.compute(self.audio_data, self.sample_rate)
        
        self.assertIn("pause_ratio", results)
        self.assertIsNotNone(results["pause_ratio"])
        self.assertGreaterEqual(results["pause_ratio"], 0)
        self.assertLessEqual(results["pause_ratio"], 1)


class TestClassificationMetric(unittest.TestCase):
    """Test cases for ClassificationMetric."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sample_rate = 44100
        self.duration = 2.0
        self.audio_data = np.random.randn(int(self.sample_rate * self.duration))
    
    def test_voice_type_classification(self):
        """Test voice type classification."""
        metric = ClassificationMetric("voice_type")
        
        # Test with different F0 values
        test_cases = [
            ({"mean_f0": 100, "f0_range": 50}, "bass"),
            ({"mean_f0": 150, "f0_range": 50}, "baritone"),
            ({"mean_f0": 200, "f0_range": 50}, "tenor"),
            ({"mean_f0": 250, "f0_range": 50}, "alto"),
            ({"mean_f0": 300, "f0_range": 50}, "mezzo-soprano"),
            ({"mean_f0": 400, "f0_range": 50}, "soprano")
        ]
        
        for results, expected_type in test_cases:
            classification_results = metric.compute(self.audio_data, self.sample_rate, None, results)
            self.assertIn("voice_type", classification_results)
            self.assertIsNotNone(classification_results["voice_type"])
            self.assertIn(expected_type, classification_results["voice_type"])
    
    def test_overall_quality_classification(self):
        """Test overall quality classification."""
        metric = ClassificationMetric("overall_quality")
        
        # Test with different quality parameters
        test_results = {
            "jitter_local": 0.01,
            "shimmer_local": 0.05,
            "hnr": 20.0
        }
        
        classification_results = metric.compute(self.audio_data, self.sample_rate, None, test_results)
        self.assertIn("overall_quality", classification_results)
        self.assertIsNotNone(classification_results["overall_quality"])
        self.assertGreaterEqual(classification_results["overall_quality"], 0)
        self.assertLessEqual(classification_results["overall_quality"], 100)
    
    def test_no_results(self):
        """Test handling when results is None."""
        metric = ClassificationMetric("voice_type")
        results = metric.compute(self.audio_data, self.sample_rate, None, None)
        
        self.assertEqual(results["voice_type"], None)


class TestMetricFactory(unittest.TestCase):
    """Test cases for metric factory function."""
    
    def test_create_metric(self):
        """Test metric creation."""
        # Test valid metrics
        valid_metrics = [
            "duration", "sample_rate", "mean_f0", "f0_range",
            "mean_intensity", "spectral_centroid", "jitter_local"
        ]
        
        for metric_name in valid_metrics:
            metric = create_metric(metric_name)
            self.assertIsNotNone(metric)
            self.assertEqual(metric.name, metric_name)
    
    def test_create_invalid_metric(self):
        """Test creation of invalid metric."""
        with self.assertRaises(ValueError):
            create_metric("invalid_metric")


class TestMetricIntegration(unittest.TestCase):
    """Integration tests for metrics working together."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sample_rate = 44100
        self.duration = 2.0
        
        # Create a more realistic test signal
        t = np.linspace(0, self.duration, int(self.sample_rate * self.duration))
        # Mix of tones to simulate voice
        self.audio_data = (0.5 * np.sin(2 * np.pi * 220 * t) + 
                          0.3 * np.sin(2 * np.pi * 440 * t) + 
                          0.1 * np.random.randn(len(t)))
        self.sound = parselmouth.Sound(self.audio_data, self.sample_rate)
    
    def test_metric_dependencies(self):
        """Test that metrics can use results from other metrics."""
        # First compute basic metrics
        basic_metric = BasicInfoMetric("duration")
        basic_results = basic_metric.compute(self.audio_data, self.sample_rate, self.sound)
        
        # Then compute pitch metrics
        pitch_metric = PitchMetric("mean_f0")
        pitch_results = pitch_metric.compute(self.audio_data, self.sample_rate, self.sound)
        
        # Then compute classification that depends on pitch
        classification_metric = ClassificationMetric("voice_type")
        all_results = {**basic_results, **pitch_results}
        classification_results = classification_metric.compute(
            self.audio_data, self.sample_rate, self.sound, all_results
        )
        
        # Verify all metrics produced results
        self.assertIn("duration", basic_results)
        self.assertIn("mean_f0", pitch_results)
        self.assertIn("voice_type", classification_results)
    
    def test_error_handling(self):
        """Test error handling across metrics."""
        # Test with invalid data
        invalid_audio = np.array([])
        
        metric = BasicInfoMetric("duration")
        results = metric.compute(invalid_audio, self.sample_rate, self.sound)
        
        self.assertEqual(results["duration"], None)


if __name__ == '__main__':
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add all test classes
    test_classes = [
        TestBasicInfoMetric, TestPitchMetric, TestIntensityMetric,
        TestSpectralMetric, TestFormantMetric, TestVoiceQualityMetric,
        TestTimingMetric, TestClassificationMetric, TestMetricFactory,
        TestMetricIntegration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print(f"\n{'='*50}")
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    if result.failures:
        print("\nFailures:")
        for test, traceback in result.failures:
            print(f"  {test}: {traceback}")
    
    if result.errors:
        print("\nErrors:")
        for test, traceback in result.errors:
            print(f"  {test}: {traceback}")
