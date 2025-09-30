#!/usr/bin/env python3
"""
Core API Tests

Tests for the core VoiceAnalysisAPI functionality.
"""

import pytest
import os
import tempfile
import shutil
from unittest.mock import Mock, patch, MagicMock

# Add core directory to path
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'core'))

from core.api import VoiceAnalysisAPI, get_version, get_system_info


class TestVoiceAnalysisAPI:
    """Test cases for VoiceAnalysisAPI."""
    
    @pytest.fixture
    def temp_data_dir(self):
        """Create a temporary data directory for testing."""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    @pytest.fixture
    def api(self, temp_data_dir):
        """Create an API instance with temporary data directory."""
        with patch('core.api.AudioRecorder'), \
             patch('core.api.AudioPlayer'), \
             patch('core.api.SimplePlayback'), \
             patch('core.api.VoiceAnalyzer'), \
             patch('core.api.SessionManager'), \
             patch('core.api.FastAnalysisEngine'), \
             patch('core.api.VoiceValidator'), \
             patch('core.api.ClinicalWorkflowManager'), \
             patch('core.api.PrivacyManager'):
            return VoiceAnalysisAPI(temp_data_dir)
    
    def test_api_initialization(self, api, temp_data_dir):
        """Test API initialization."""
        assert api.data_dir == temp_data_dir
        assert os.path.exists(temp_data_dir)
        assert os.path.exists(os.path.join(temp_data_dir, "sessions"))
        assert os.path.exists(os.path.join(temp_data_dir, "recordings"))
        assert os.path.exists(os.path.join(temp_data_dir, "reports"))
    
    def test_create_session(self, api):
        """Test session creation."""
        session_id = api.create_session("Test Patient", "12345")
        
        assert session_id is not None
        assert len(session_id) > 0
        assert api.current_session is not None
        assert api.current_session.patient_name == "Test Patient"
        assert api.current_session.patient_id == "12345"
    
    def test_get_current_session(self, api):
        """Test getting current session."""
        # No session initially
        assert api.get_current_session() is None
        
        # Create session
        api.create_session("Test Patient")
        session = api.get_current_session()
        
        assert session is not None
        assert session.patient_name == "Test Patient"
    
    def test_save_session(self, api):
        """Test session saving."""
        # Create and save session
        api.create_session("Test Patient")
        result = api.save_session()
        
        assert result is True
    
    def test_load_session(self, api):
        """Test session loading."""
        # Create and save session
        api.create_session("Test Patient")
        session_id = api.current_session.session_id
        api.save_session()
        
        # Create new API instance and load session
        api2 = VoiceAnalysisAPI(api.data_dir)
        result = api2.load_session(session_id)
        
        assert result is True
        assert api2.current_session is not None
        assert api2.current_session.patient_name == "Test Patient"
    
    def test_list_sessions(self, api):
        """Test listing sessions."""
        # Initially no sessions
        sessions = api.list_sessions()
        assert isinstance(sessions, list)
        
        # Create and save a session
        api.create_session("Test Patient")
        api.save_session()
        
        # Should now have one session
        sessions = api.list_sessions()
        assert len(sessions) >= 1
    
    def test_start_recording(self, api):
        """Test starting recording."""
        api.create_session("Test Patient")
        
        # Mock the recorder
        api.recorder.start_recording = Mock()
        
        result = api.start_recording("glissando")
        assert result is True
        assert api.is_recording is True
        assert api.recording_exercise == "glissando"
        api.recorder.start_recording.assert_called_once()
    
    def test_stop_recording(self, api):
        """Test stopping recording."""
        api.create_session("Test Patient")
        api.is_recording = True
        api.recording_exercise = "glissando"
        
        # Mock the recorder
        api.recorder.stop_recording = Mock(return_value="/path/to/audio.wav")
        
        result = api.stop_recording()
        
        assert result == "/path/to/audio.wav"
        assert api.is_recording is False
        assert api.recording_exercise is None
    
    def test_play_audio(self, api):
        """Test playing audio."""
        # Mock the player
        api.player.play_file = Mock(return_value=True)
        
        result = api.play_audio("/path/to/audio.wav")
        assert result is True
        api.player.play_file.assert_called_once_with("/path/to/audio.wav")
    
    def test_analyze_audio(self, api):
        """Test audio analysis."""
        api.create_session("Test Patient")
        
        # Mock the validator and analyzer
        api.validator.validate_recording_from_file = Mock(return_value=Mock(is_valid=True))
        api.analyzer.analyze_file = Mock(return_value={"pitch": 200, "intensity": 70})
        
        result = api.analyze_audio("/path/to/audio.wav", "glissando")
        
        assert result["success"] is True
        assert "analysis" in result
        assert result["analysis"]["pitch"] == 200
    
    def test_set_exercise_ratings(self, api):
        """Test setting exercise ratings."""
        api.create_session("Test Patient")
        
        ratings = {"loudness": 8, "richness": 7, "breathiness": 6, "stability": 9}
        result = api.set_exercise_ratings("glissando", ratings)
        
        assert result is True
        
        # Check that ratings were set
        saved_ratings = api.get_exercise_ratings("glissando")
        assert saved_ratings == ratings
    
    def test_get_supported_exercises(self, api):
        """Test getting supported exercises."""
        exercises = api.get_supported_exercises()
        expected = ['glissando', 'core_tone', 'song', 'improvisation']
        
        assert exercises == expected
    
    def test_get_analysis_types(self, api):
        """Test getting analysis types."""
        analysis_types = api.get_analysis_types()
        expected = ['standard', 'fast', 'psychoacoustic']
        
        assert analysis_types == expected
    
    def test_get_export_formats(self, api):
        """Test getting export formats."""
        formats = api.get_export_formats()
        expected = ['pdf', 'json', 'csv']
        
        assert formats == expected
    
    def test_cleanup(self, api):
        """Test cleanup method."""
        api.is_recording = True
        api.stop_recording = Mock()
        api.stop_playback = Mock()
        
        api.cleanup()
        
        api.stop_recording.assert_called_once()
        api.stop_playback.assert_called_once()


class TestUtilityFunctions:
    """Test utility functions."""
    
    def test_get_version(self):
        """Test get_version function."""
        version = get_version()
        assert isinstance(version, str)
        assert len(version) > 0
    
    def test_get_system_info(self):
        """Test get_system_info function."""
        info = get_system_info()
        
        assert isinstance(info, dict)
        assert "version" in info
        assert "supported_exercises" in info
        assert "analysis_types" in info
        assert "export_formats" in info
        assert "platform" in info
        assert "python_version" in info
        
        assert isinstance(info["supported_exercises"], list)
        assert isinstance(info["analysis_types"], list)
        assert isinstance(info["export_formats"], list)


class TestErrorHandling:
    """Test error handling scenarios."""
    
    def test_analyze_nonexistent_file(self, temp_data_dir):
        """Test analyzing a non-existent file."""
        with patch('core.api.AudioRecorder'), \
             patch('core.api.AudioPlayer'), \
             patch('core.api.SimplePlayback'), \
             patch('core.api.VoiceAnalyzer'), \
             patch('core.api.SessionManager'), \
             patch('core.api.FastAnalysisEngine'), \
             patch('core.api.VoiceValidator'), \
             patch('core.api.ClinicalWorkflowManager'), \
             patch('core.api.PrivacyManager'):
            
            api = VoiceAnalysisAPI(temp_data_dir)
            api.create_session("Test Patient")
            
            result = api.analyze_audio("/nonexistent/file.wav", "glissando")
            
            assert "error" in result
            assert "Audio file not found" in result["error"]
    
    def test_recording_without_session(self, temp_data_dir):
        """Test starting recording without a session."""
        with patch('core.api.AudioRecorder'), \
             patch('core.api.AudioPlayer'), \
             patch('core.api.SimplePlayback'), \
             patch('core.api.VoiceAnalyzer'), \
             patch('core.api.SessionManager'), \
             patch('core.api.FastAnalysisEngine'), \
             patch('core.api.VoiceValidator'), \
             patch('core.api.ClinicalWorkflowManager'), \
             patch('core.api.PrivacyManager'):
            
            api = VoiceAnalysisAPI(temp_data_dir)
            
            result = api.start_recording("glissando")
            assert result is False
    
    def test_play_nonexistent_audio(self, temp_data_dir):
        """Test playing non-existent audio file."""
        with patch('core.api.AudioRecorder'), \
             patch('core.api.AudioPlayer'), \
             patch('core.api.SimplePlayback'), \
             patch('core.api.VoiceAnalyzer'), \
             patch('core.api.SessionManager'), \
             patch('core.api.FastAnalysisEngine'), \
             patch('core.api.VoiceValidator'), \
             patch('core.api.ClinicalWorkflowManager'), \
             patch('core.api.PrivacyManager'):
            
            api = VoiceAnalysisAPI(temp_data_dir)
            
            result = api.play_audio("/nonexistent/file.wav")
            assert result is False
