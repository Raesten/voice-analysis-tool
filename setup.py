#!/usr/bin/env python3
"""
Setup script for Voice Analysis Tool

This script helps set up the development environment and install dependencies.
"""

import os
import sys
import subprocess
import platform


def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required.")
        print(f"Current version: {sys.version}")
        return False
    return True


def install_dependencies():
    """Install required dependencies."""
    print("Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        return False


def create_directories():
    """Create necessary directories."""
    directories = ["recordings", "sessions", "reports", "logs"]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Created directory: {directory}")


def check_audio_backend():
    """Check if audio backend is working."""
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        print(f"✓ Audio backend working. Found {len(devices)} audio devices.")
        return True
    except ImportError:
        print("Warning: sounddevice not installed properly")
        return False
    except Exception as e:
        print(f"Warning: Audio backend issue: {e}")
        return False


def check_praat_integration():
    """Check if Praat integration is working."""
    try:
        import parselmouth
        print("✓ Praat integration (parselmouth) working")
        return True
    except ImportError:
        print("Warning: parselmouth not installed properly")
        return False
    except Exception as e:
        print(f"Warning: Praat integration issue: {e}")
        return False


def main():
    """Main setup function."""
    print("Voice Analysis Tool - Setup Script")
    print("=" * 40)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("Setup failed. Please install dependencies manually:")
        print("pip install -r requirements.txt")
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Check audio backend
    check_audio_backend()
    
    # Check Praat integration
    check_praat_integration()
    
    print("\n" + "=" * 40)
    print("Setup completed!")
    print("\nTo run the application:")
    print("  python main.py")
    print("\nFor help, see README.md")


if __name__ == "__main__":
    main()
