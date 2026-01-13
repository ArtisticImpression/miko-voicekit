"""Basic noise suppression functionality."""

import numpy as np
from scipy import signal


def suppress_noise(
    audio: np.ndarray,
    sr: int,
    method: str = 'spectral',
    noise_reduce_factor: float = 0.5
) -> np.ndarray:
    """
    Apply basic noise suppression to audio.
    
    Args:
        audio: Input audio array
        sr: Sample rate
        method: Noise suppression method ('spectral' or 'wiener')
        noise_reduce_factor: Noise reduction strength (0-1)
        
    Returns:
        Noise-suppressed audio array
    """
    if method == 'spectral':
        return _spectral_subtraction(audio, sr, noise_reduce_factor)
    elif method == 'wiener':
        return _wiener_filter(audio, noise_reduce_factor)
    else:
        raise ValueError(f"Unknown noise suppression method: {method}")


def _spectral_subtraction(
    audio: np.ndarray,
    sr: int,
    noise_reduce_factor: float = 0.5
) -> np.ndarray:
    """
    Apply spectral subtraction for noise reduction.
    
    This is a simple implementation that estimates noise from the first
    few frames and subtracts it from the entire signal.
    """
    # STFT parameters
    n_fft = 2048
    hop_length = 512
    
    # Compute STFT
    stft = np.fft.rfft(audio, n=n_fft)
    magnitude = np.abs(stft)
    phase = np.angle(stft)
    
    # Estimate noise from first 10% of signal (assumed to be noise)
    noise_frames = int(len(magnitude) * 0.1)
    noise_profile = np.mean(magnitude[:noise_frames])
    
    # Subtract noise
    magnitude_clean = magnitude - (noise_profile * noise_reduce_factor)
    
    # Ensure non-negative
    magnitude_clean = np.maximum(magnitude_clean, 0)
    
    # Reconstruct signal
    stft_clean = magnitude_clean * np.exp(1j * phase)
    audio_clean = np.fft.irfft(stft_clean)
    
    # Match original length
    if len(audio_clean) > len(audio):
        audio_clean = audio_clean[:len(audio)]
    elif len(audio_clean) < len(audio):
        audio_clean = np.pad(audio_clean, (0, len(audio) - len(audio_clean)))
    
    return audio_clean


def _wiener_filter(audio: np.ndarray, noise_reduce_factor: float = 0.5) -> np.ndarray:
    """
    Apply Wiener filtering for noise reduction.
    
    This is a simplified implementation using scipy's Wiener filter.
    """
    # Apply Wiener filter
    # The mysize parameter controls the smoothing window
    window_size = int(5 * (1 - noise_reduce_factor) + 1)
    if window_size % 2 == 0:
        window_size += 1  # Ensure odd window size
    
    filtered = signal.wiener(audio, mysize=window_size)
    
    return filtered


def estimate_noise_level(audio: np.ndarray, sr: int) -> float:
    """
    Estimate the noise level in the audio signal.
    
    Args:
        audio: Input audio array
        sr: Sample rate
        
    Returns:
        Estimated noise level (RMS)
    """
    # Use the quietest 10% of frames as noise estimate
    frame_length = 2048
    hop_length = 512
    
    # Calculate RMS for each frame
    frames = []
    for i in range(0, len(audio) - frame_length, hop_length):
        frame = audio[i:i + frame_length]
        rms = np.sqrt(np.mean(frame ** 2))
        frames.append(rms)
    
    # Get 10th percentile as noise level
    noise_level = np.percentile(frames, 10)
    
    return float(noise_level)
