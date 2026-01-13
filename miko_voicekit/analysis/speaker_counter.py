"""Speaker count estimation functionality."""

import numpy as np
import librosa
from sklearn.cluster import KMeans


def estimate_speaker_count(
    audio: np.ndarray,
    sr: int,
    max_speakers: int = 5,
    n_mfcc: int = 13
) -> dict:
    """
    Estimate the number of speakers in audio using MFCC clustering.
    
    This is a simple implementation using K-means clustering on MFCC features.
    For production use, consider more sophisticated diarization systems.
    
    Args:
        audio: Input audio array
        sr: Sample rate
        max_speakers: Maximum number of speakers to detect
        n_mfcc: Number of MFCC coefficients
        
    Returns:
        Dictionary with 'estimate' and 'confidence' keys
    """
    if len(audio) == 0:
        return {"estimate": 0, "confidence": 0.0}
    
    # Extract MFCC features
    mfccs = librosa.feature.mfcc(
        y=audio,
        sr=sr,
        n_mfcc=n_mfcc,
        n_fft=2048,
        hop_length=512
    )
    
    # Transpose to get (n_frames, n_features)
    features = mfccs.T
    
    # If too few frames, assume single speaker
    if len(features) < 10:
        return {"estimate": 1, "confidence": 0.5}
    
    # Try different numbers of clusters and use elbow method
    inertias = []
    K_range = range(1, min(max_speakers + 1, len(features)))
    
    for k in K_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        kmeans.fit(features)
        inertias.append(kmeans.inertia_)
    
    # Find elbow point (simplified)
    if len(inertias) == 1:
        estimated_speakers = 1
        confidence = 0.6
    else:
        # Calculate rate of change
        deltas = np.diff(inertias)
        # Normalize deltas
        if len(deltas) > 0:
            deltas_normalized = deltas / deltas[0] if deltas[0] != 0 else deltas
            # Find where improvement becomes marginal (< 20% of initial improvement)
            threshold = 0.2
            elbow_idx = 1
            for i, delta in enumerate(deltas_normalized):
                if abs(delta) < threshold:
                    elbow_idx = i + 1
                    break
            
            estimated_speakers = min(elbow_idx + 1, max_speakers)
        else:
            estimated_speakers = 1
        
        # Calculate confidence based on cluster separation
        if estimated_speakers > 1:
            kmeans = KMeans(n_clusters=estimated_speakers, random_state=42, n_init=10)
            labels = kmeans.fit_predict(features)
            
            # Calculate silhouette-like score (simplified)
            cluster_sizes = np.bincount(labels)
            size_variance = np.std(cluster_sizes) / np.mean(cluster_sizes) if np.mean(cluster_sizes) > 0 else 1
            
            # Lower variance in cluster sizes = higher confidence
            confidence = max(0.3, min(0.95, 1.0 - size_variance))
        else:
            confidence = 0.7
    
    return {
        "estimate": int(estimated_speakers),
        "confidence": float(confidence)
    }


def get_speaker_segments(
    audio: np.ndarray,
    sr: int,
    n_speakers: int = 2,
    n_mfcc: int = 13
) -> list[dict]:
    """
    Segment audio by speaker (simple diarization).
    
    Args:
        audio: Input audio array
        sr: Sample rate
        n_speakers: Number of speakers to detect
        n_mfcc: Number of MFCC coefficients
        
    Returns:
        List of segment dictionaries with speaker_id, start_time, end_time
    """
    # Extract MFCC features
    hop_length = 512
    mfccs = librosa.feature.mfcc(
        y=audio,
        sr=sr,
        n_mfcc=n_mfcc,
        n_fft=2048,
        hop_length=hop_length
    )
    
    features = mfccs.T
    
    # Cluster frames
    kmeans = KMeans(n_clusters=n_speakers, random_state=42, n_init=10)
    labels = kmeans.fit_predict(features)
    
    # Convert frame labels to time segments
    segments = []
    current_speaker = labels[0]
    segment_start = 0
    
    for i, speaker in enumerate(labels):
        if speaker != current_speaker:
            # End current segment
            start_time = segment_start * hop_length / sr
            end_time = i * hop_length / sr
            segments.append({
                "speaker_id": int(current_speaker),
                "start_time_sec": start_time,
                "end_time_sec": end_time,
                "duration_sec": end_time - start_time
            })
            
            # Start new segment
            current_speaker = speaker
            segment_start = i
    
    # Add final segment
    start_time = segment_start * hop_length / sr
    end_time = len(labels) * hop_length / sr
    segments.append({
        "speaker_id": int(current_speaker),
        "start_time_sec": start_time,
        "end_time_sec": end_time,
        "duration_sec": end_time - start_time
    })
    
    return segments
