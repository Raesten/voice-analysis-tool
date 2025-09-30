"""
Create test audio file for TEST_MODE
"""
import numpy as np
import soundfile as sf
import os

def create_sine_glissando():
    """Create a sine wave glissando test file."""
    # Parameters
    sample_rate = 44100
    duration = 5.0
    f0_start = 100  # Start frequency (Hz)
    f0_end = 400    # End frequency (Hz)
    
    # Generate time array
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    # Create glissando (frequency sweep)
    f0 = f0_start + (f0_end - f0_start) * t / duration
    
    # Generate sine wave with frequency modulation
    audio = 0.3 * np.sin(2 * np.pi * f0 * t)
    
    # Add some harmonics for more realistic sound
    audio += 0.1 * np.sin(2 * np.pi * f0 * 2 * t)  # Second harmonic
    audio += 0.05 * np.sin(2 * np.pi * f0 * 3 * t)  # Third harmonic
    
    # Add slight amplitude modulation
    audio *= (1 + 0.1 * np.sin(2 * np.pi * 0.5 * t))
    
    # Normalize
    audio = audio / np.max(np.abs(audio)) * 0.8
    
    return audio, sample_rate

if __name__ == "__main__":
    # Create fixtures directory
    os.makedirs("fixtures", exist_ok=True)
    
    # Generate test audio
    audio, sr = create_sine_glissando()
    
    # Save as WAV file
    output_path = "fixtures/sine_gliss.wav"
    sf.write(output_path, audio, sr)
    
    print(f"Created test audio file: {output_path}")
    print(f"Duration: {len(audio)/sr:.2f} seconds")
    print(f"Sample rate: {sr} Hz")
    print(f"Frequency range: 100-400 Hz")
