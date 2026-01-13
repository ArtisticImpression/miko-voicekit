"""Silence trimming functionality."""

import numpy as np
import librosa


def trim_silence(
    audio: np.ndarray,
    sr: int,
    threshold_db: float = -40.0,
    frame_length: int = 2048,
    hop_length: int = 512
) -> tuple[np.ndarray, dict]:
    """
    Remove leading and trailing silence from audio.
    
    Args:
        audio: Input audio array
        sr: Sample rate
        threshold_db: Silence threshold in dB (default: -40)
        frame_length: Frame length for energy calculation
        hop_length: Hop length for energy calculation
        
    Returns:
        Tuple of (trimmed_audio, metadata_dict)
        metadata includes: duration_removed_start, duration_removed_end
    """
    if len(audio) == 0:
        return audio, {"duration_removed_start_sec": 0, "duration_removed_end_sec": 0}
    
    # Get original length
    orig_length = len(audio)
    
    # Trim silence using librosa
    trimmed_audio, index = librosa.effects.trim(
        audio,
        top_db=-threshold_db,
        frame_length=frame_length,
        hop_length=hop_length
    )
    
    # Calculate removed durations
    start_samples = index[0]
    end_samples = orig_length - index[1]
    
    metadata = {
        "duration_removed_start_sec": start_samples / sr,
        "duration_removed_end_sec": end_samples / sr,
        "total_duration_removed_sec": (start_samples + end_samples) / sr
    }
    
    return trimmed_audio, metadata


def detect_silence_segments(
    audio: np.ndarray,
    sr: int,
    threshold_db: float = -40.0,
    min_silence_duration: float = 0.5
) -> list[tuple[float, float]]:
    """
    Detect all silence segments in audio.
    
    Args:
        audio: Input audio array
        sr: Sample rate
        threshold_db: Silence threshold in dB
        min_silence_duration: Minimum silence duration in seconds
        
    Returns:
        List of (start_time, end_time) tuples for silence segments
    """
    # Calculate frame-wise energy
    frame_length = 2048
    hop_length = 512
    
    # Get RMS energy
    rms = librosa.feature.rms(
        y=audio,
        frame_length=frame_length,
        hop_length=hop_length
    )[0]
    
    # Convert to dB
    rms_db = librosa.amplitude_to_db(rms, ref=np.max)
    
    # Find silence frames
    silence_frames = rms_db < threshold_db
    
    # Convert frames to time segments
    min_silence_frames = int(min_silence_duration * sr / hop_length)
    silence_segments = []
    
    in_silence = False
    silence_start = 0
    
    for i, is_silent in enumerate(silence_frames):
        if is_silent and not in_silence:
            silence_start = i
            in_silence = True
        elif not is_silent and in_silence:
            silence_length = i - silence_start
            if silence_length >= min_silence_frames:
                start_time = silence_start * hop_length / sr
                end_time = i * hop_length / sr
                silence_segments.append((start_time, end_time))
            in_silence = False
    
    return silence_segments
