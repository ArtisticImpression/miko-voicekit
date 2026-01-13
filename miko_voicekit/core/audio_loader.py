"""Audio loading functionality for WAV and MP3 files."""

import os
import numpy as np
import soundfile as sf
import librosa


def load_audio(file_path: str, sr: int = None) -> tuple[np.ndarray, int]:
    """
    Load audio file (WAV or MP3) and return audio array and sample rate.
    
    Args:
        file_path: Path to audio file
        sr: Target sample rate (None = use original)
        
    Returns:
        Tuple of (audio_array, sample_rate)
        
    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If file format is unsupported or corrupted
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Audio file not found: {file_path}")
    
    file_ext = os.path.splitext(file_path)[1].lower()
    
    try:
        # Try soundfile first (faster for WAV)
        if file_ext in ['.wav', '.flac']:
            audio, sample_rate = sf.read(file_path, dtype='float32')
            
            # Convert stereo to mono if needed
            if len(audio.shape) > 1:
                audio = np.mean(audio, axis=1)
                
            # Resample if needed
            if sr is not None and sr != sample_rate:
                audio = librosa.resample(audio, orig_sr=sample_rate, target_sr=sr)
                sample_rate = sr
                
        else:
            # Use librosa for MP3 and other formats
            audio, sample_rate = librosa.load(file_path, sr=sr, mono=True)
            
    except Exception as e:
        raise ValueError(f"Failed to load audio file {file_path}: {str(e)}")
    
    return audio, sample_rate


def get_audio_info(file_path: str) -> dict:
    """
    Get metadata about an audio file without loading the full content.
    
    Args:
        file_path: Path to audio file
        
    Returns:
        Dictionary with file metadata
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Audio file not found: {file_path}")
    
    try:
        info = sf.info(file_path)
        return {
            "filename": os.path.basename(file_path),
            "duration_sec": info.duration,
            "sample_rate": info.samplerate,
            "channels": info.channels,
            "format": info.format,
            "subtype": info.subtype
        }
    except Exception:
        # Fallback to librosa for formats soundfile can't handle
        audio, sr = librosa.load(file_path, sr=None, mono=False)
        duration = librosa.get_duration(y=audio, sr=sr)
        channels = 1 if len(audio.shape) == 1 else audio.shape[0]
        
        return {
            "filename": os.path.basename(file_path),
            "duration_sec": duration,
            "sample_rate": sr,
            "channels": channels,
            "format": os.path.splitext(file_path)[1][1:].upper(),
            "subtype": "UNKNOWN"
        }
