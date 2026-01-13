"""Audio resampling functionality."""

import numpy as np
import librosa


def resample_audio(audio: np.ndarray, orig_sr: int, target_sr: int = 16000) -> np.ndarray:
    """
    Resample audio to target sample rate.
    
    Args:
        audio: Input audio array
        orig_sr: Original sample rate
        target_sr: Target sample rate (default: 16000 Hz)
        
    Returns:
        Resampled audio array
        
    Raises:
        ValueError: If sample rates are invalid
    """
    if orig_sr <= 0 or target_sr <= 0:
        raise ValueError("Sample rates must be positive")
    
    if orig_sr == target_sr:
        return audio
    
    # Use high-quality resampling
    resampled = librosa.resample(
        audio,
        orig_sr=orig_sr,
        target_sr=target_sr,
        res_type='kaiser_best'
    )
    
    return resampled


def get_resample_ratio(orig_sr: int, target_sr: int) -> float:
    """
    Calculate the resampling ratio.
    
    Args:
        orig_sr: Original sample rate
        target_sr: Target sample rate
        
    Returns:
        Resampling ratio
    """
    return target_sr / orig_sr
