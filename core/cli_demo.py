#!/usr/bin/env python3
"""
CLI Demo for Voice Analysis Tool

This demonstrates how to use the core API without any GUI components.
Perfect for testing, automation, and headless operation.
"""

import sys
import os
import time
import argparse
from typing import Dict, Any

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.api import VoiceAnalysisAPI, get_version, get_system_info


class VoiceAnalysisCLI:
    """Command-line interface for Voice Analysis Tool."""
    
    def __init__(self, data_dir: str = "data"):
        self.api = VoiceAnalysisAPI(data_dir)
        self.current_session_id = None
    
    def print_header(self):
        """Print application header."""
        print("=" * 60)
        print("🎤 Voice Analysis Tool - CLI Demo")
        print(f"Version: {get_version()}")
        print("=" * 60)
    
    def print_menu(self):
        """Print main menu options."""
        print("\n📋 Available Commands:")
        print("1.  Create new session")
        print("2.  Load existing session")
        print("3.  List sessions")
        print("4.  Start recording")
        print("5.  Stop recording")
        print("6.  Play audio")
        print("7.  Analyze audio")
        print("8.  Set exercise ratings")
        print("9.  Generate report")
        print("10. Show session info")
        print("11. System info")
        print("0.  Exit")
        print("-" * 40)
    
    def create_session(self):
        """Create a new session."""
        print("\n🆕 Creating new session...")
        
        patient_name = input("Enter patient name (optional): ").strip()
        patient_id = input("Enter patient ID (optional): ").strip()
        
        session_id = self.api.create_session(patient_name, patient_id)
        self.current_session_id = session_id
        
        print(f"✅ Session created: {session_id}")
        print(f"Patient: {patient_name or 'Anonymous'}")
        print(f"ID: {patient_id or 'Not specified'}")
    
    def load_session(self):
        """Load an existing session."""
        print("\n📂 Loading session...")
        
        sessions = self.api.list_sessions()
        if not sessions:
            print("❌ No sessions found")
            return
        
        print("\nAvailable sessions:")
        for i, session in enumerate(sessions, 1):
            print(f"{i}. {session.get('patient_name', 'Unknown')} - {session.get('session_id', 'Unknown')}")
        
        try:
            choice = int(input("\nSelect session (number): ")) - 1
            if 0 <= choice < len(sessions):
                session_id = sessions[choice]['session_id']
                if self.api.load_session(session_id):
                    self.current_session_id = session_id
                    print(f"✅ Session loaded: {session_id}")
                else:
                    print("❌ Failed to load session")
            else:
                print("❌ Invalid selection")
        except ValueError:
            print("❌ Invalid input")
    
    def list_sessions(self):
        """List all sessions."""
        print("\n📋 Available sessions:")
        
        sessions = self.api.list_sessions()
        if not sessions:
            print("No sessions found")
            return
        
        for session in sessions:
            print(f"• {session.get('patient_name', 'Unknown')} - {session.get('session_id', 'Unknown')}")
            print(f"  Date: {session.get('session_date', 'Unknown')}")
            print(f"  Notes: {session.get('session_notes', 'None')}")
            print()
    
    def start_recording(self):
        """Start recording audio."""
        if not self.current_session_id:
            print("❌ No active session. Create or load a session first.")
            return
        
        print("\n🎤 Available exercises:")
        exercises = self.api.get_supported_exercises()
        for i, exercise in enumerate(exercises, 1):
            print(f"{i}. {exercise}")
        
        try:
            choice = int(input("\nSelect exercise (number): ")) - 1
            if 0 <= choice < len(exercises):
                exercise = exercises[choice]
                if self.api.start_recording(exercise):
                    print(f"🎤 Recording started for {exercise}")
                    print("Press Enter to stop recording...")
                    input()
                    filepath = self.api.stop_recording()
                    if filepath:
                        print(f"✅ Recording saved: {filepath}")
                    else:
                        print("❌ Failed to save recording")
                else:
                    print("❌ Failed to start recording")
            else:
                print("❌ Invalid selection")
        except ValueError:
            print("❌ Invalid input")
    
    def play_audio(self):
        """Play audio file."""
        filepath = input("\nEnter audio file path: ").strip()
        if not filepath:
            print("❌ No file path provided")
            return
        
        if self.api.play_audio(filepath):
            print(f"🔊 Playing: {filepath}")
            print("Press Enter to stop playback...")
            input()
            self.api.stop_playback()
            print("⏹ Playback stopped")
        else:
            print("❌ Failed to play audio file")
    
    def analyze_audio(self):
        """Analyze audio file."""
        if not self.current_session_id:
            print("❌ No active session. Create or load a session first.")
            return
        
        print("\n📊 Available analysis types:")
        analysis_types = self.api.get_analysis_types()
        for i, analysis_type in enumerate(analysis_types, 1):
            print(f"{i}. {analysis_type}")
        
        try:
            choice = int(input("\nSelect analysis type (number): ")) - 1
            if 0 <= choice < len(analysis_types):
                analysis_type = analysis_types[choice]
                
                print("\nAvailable exercises:")
                exercises = self.api.get_supported_exercises()
                for i, exercise in enumerate(exercises, 1):
                    print(f"{i}. {exercise}")
                
                exercise_choice = int(input("\nSelect exercise (number): ")) - 1
                if 0 <= exercise_choice < len(exercises):
                    exercise = exercises[exercise_choice]
                    
                    # Get audio file path from session
                    session = self.api.get_current_session()
                    if session and exercise in session.exercises:
                        audio_file = session.exercises[exercise].audio_file_path
                        if audio_file and os.path.exists(audio_file):
                            print(f"🔍 Analyzing {exercise} with {analysis_type} analysis...")
                            result = self.api.analyze_audio(audio_file, exercise, analysis_type)
                            
                            if result.get('success'):
                                print("✅ Analysis completed successfully")
                                print(f"Results: {result.get('analysis', {})}")
                            else:
                                print(f"❌ Analysis failed: {result.get('error', 'Unknown error')}")
                        else:
                            print(f"❌ No audio file found for {exercise}")
                    else:
                        print(f"❌ Exercise {exercise} not found in current session")
                else:
                    print("❌ Invalid exercise selection")
            else:
                print("❌ Invalid analysis type selection")
        except ValueError:
            print("❌ Invalid input")
    
    def set_ratings(self):
        """Set exercise ratings."""
        if not self.current_session_id:
            print("❌ No active session. Create or load a session first.")
            return
        
        print("\n⭐ Setting exercise ratings...")
        exercises = self.api.get_supported_exercises()
        
        for exercise in exercises:
            print(f"\n{exercise.title()}:")
            try:
                loudness = float(input("Loudness (1-10): "))
                richness = float(input("Richness (1-10): "))
                breathiness = float(input("Breathiness (1-10): "))
                stability = float(input("Stability (1-10): "))
                
                ratings = {
                    'loudness': loudness,
                    'richness': richness,
                    'breathiness': breathiness,
                    'stability': stability
                }
                
                if self.api.set_exercise_ratings(exercise, ratings):
                    print(f"✅ Ratings saved for {exercise}")
                else:
                    print(f"❌ Failed to save ratings for {exercise}")
            except ValueError:
                print(f"❌ Invalid rating for {exercise}")
    
    def generate_report(self):
        """Generate report."""
        if not self.current_session_id:
            print("❌ No active session. Create or load a session first.")
            return
        
        print("\n📄 Available export formats:")
        formats = self.api.get_export_formats()
        for i, format_type in enumerate(formats, 1):
            print(f"{i}. {format_type.upper()}")
        
        try:
            choice = int(input("\nSelect format (number): ")) - 1
            if 0 <= choice < len(formats):
                format_type = formats[choice]
                print(f"📄 Generating {format_type.upper()} report...")
                
                filepath = self.api.generate_report(format=format_type)
                if filepath:
                    print(f"✅ Report generated: {filepath}")
                else:
                    print("❌ Failed to generate report")
            else:
                print("❌ Invalid format selection")
        except ValueError:
            print("❌ Invalid input")
    
    def show_session_info(self):
        """Show current session information."""
        if not self.current_session_id:
            print("❌ No active session")
            return
        
        session = self.api.get_current_session()
        if not session:
            print("❌ Session not found")
            return
        
        print(f"\n📋 Session Information:")
        print(f"ID: {session.session_id}")
        print(f"Patient: {session.patient_name or 'Anonymous'}")
        print(f"Patient ID: {session.patient_id or 'Not specified'}")
        print(f"Date: {session.session_date}")
        print(f"Notes: {session.session_notes or 'None'}")
        
        print(f"\n📊 Exercise Status:")
        for exercise_name, exercise_data in session.exercises.items():
            has_audio = bool(exercise_data.audio_file_path)
            has_analysis = bool(exercise_data.analysis_results)
            has_ratings = bool(exercise_data.clinician_ratings)
            
            print(f"• {exercise_name}:")
            print(f"  Audio: {'✅' if has_audio else '❌'}")
            print(f"  Analysis: {'✅' if has_analysis else '❌'}")
            print(f"  Ratings: {'✅' if has_ratings else '❌'}")
    
    def show_system_info(self):
        """Show system information."""
        print("\n💻 System Information:")
        info = get_system_info()
        for key, value in info.items():
            print(f"{key}: {value}")
    
    def run(self):
        """Run the CLI application."""
        self.print_header()
        
        while True:
            self.print_menu()
            
            try:
                choice = input("Select option: ").strip()
                
                if choice == "0":
                    print("👋 Goodbye!")
                    break
                elif choice == "1":
                    self.create_session()
                elif choice == "2":
                    self.load_session()
                elif choice == "3":
                    self.list_sessions()
                elif choice == "4":
                    self.start_recording()
                elif choice == "5":
                    print("❌ No recording in progress")
                elif choice == "6":
                    self.play_audio()
                elif choice == "7":
                    self.analyze_audio()
                elif choice == "8":
                    self.set_ratings()
                elif choice == "9":
                    self.generate_report()
                elif choice == "10":
                    self.show_session_info()
                elif choice == "11":
                    self.show_system_info()
                else:
                    print("❌ Invalid option")
                
                # Auto-save session after operations
                if self.current_session_id and choice in ["1", "2", "4", "7", "8"]:
                    if self.api.save_session():
                        print("💾 Session auto-saved")
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
            
            input("\nPress Enter to continue...")


def main():
    """Main entry point for CLI demo."""
    parser = argparse.ArgumentParser(description="Voice Analysis Tool CLI Demo")
    parser.add_argument("--data-dir", default="data", help="Data directory path")
    parser.add_argument("--version", action="version", version=get_version())
    
    args = parser.parse_args()
    
    try:
        cli = VoiceAnalysisCLI(args.data_dir)
        cli.run()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    # Only run CLI demo when executed directly, not when imported
    main()
