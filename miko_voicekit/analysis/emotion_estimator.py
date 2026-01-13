"""Emotion estimation functionality using pretrained models."""

import numpy as np
import warnings


def estimate_emotion(audio: np.ndarray, sr: int, use_pretrained: bool = True) -> dict:
    """
    Estimate emotion from speech audio.
    
    Args:
        audio: Input audio array
        sr: Sample rate
        use_pretrained: Whether to use pretrained model (requires transformers)
        
    Returns:
        Dictionary with 'dominant' emotion and 'scores' for all emotions
    """
    if use_pretrained:
        try:
            return _estimate_emotion_pretrained(audio, sr)
        except ImportError:
            warnings.warn(
                "Transformers library not available. Falling back to simple emotion estimation. "
                "Install with: pip install transformers torch"
            )
            return _estimate_emotion_simple(audio, sr)
    else:
        return _estimate_emotion_simple(audio, sr)


def _estimate_emotion_pretrained(audio: np.ndarray, sr: int) -> dict:
    """
    Use pretrained Wav2Vec2 model for emotion recognition.
    
    This requires the transformers library and a pretrained model.
    """
    try:
        from transformers import pipeline
        import torch
        
        # Initialize emotion classifier (downloads model on first use)
        # Using a lightweight emotion recognition model
        classifier = pipeline(
            "audio-classification",
            model="ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition",
            device=0 if torch.cuda.is_available() else -1
        )
        
        # Resample to 16kHz if needed (model expects 16kHz)
        if sr != 16000:
            import librosa
            audio = librosa.resample(audio, orig_sr=sr, target_sr=16000)
            sr = 16000
        
        # Run inference
        results = classifier(audio)
        
        # Convert to our format
        emotion_scores = {}
        for result in results:
            emotion = result['label'].lower()
            score = result['score']
            emotion_scores[emotion] = score
        
        # Find dominant emotion
        dominant = max(emotion_scores.items(), key=lambda x: x[1])[0]
        
        return {
            "dominant": dominant,
            "scores": emotion_scores
        }
        
    except Exception as e:
        warnings.warn(f"Pretrained model failed: {e}. Using simple estimation.")
        return _estimate_emotion_simple(audio, sr)


def _estimate_emotion_simple(audio: np.ndarray, sr: int) -> dict:
    """
    Simple emotion estimation based on acoustic features.
    
    This is a fallback method using basic audio features:
    - Energy (loudness) -> excitement/anger vs calm
    - Pitch variance -> emotional vs neutral
    - Speaking rate -> excited vs sad
    """
    import librosa
    
    # Extract features
    # 1. Energy (RMS)
    rms = librosa.feature.rms(y=audio)[0]
    energy = np.mean(rms)
    energy_var = np.std(rms)
    
    # 2. Pitch (F0)
    pitches, magnitudes = librosa.piptrack(y=audio, sr=sr)
    pitch_values = []
    for t in range(pitches.shape[1]):
        index = magnitudes[:, t].argmax()
        pitch = pitches[index, t]
        if pitch > 0:
            pitch_values.append(pitch)
    
    if len(pitch_values) > 0:
        pitch_mean = np.mean(pitch_values)
        pitch_var = np.std(pitch_values)
    else:
        pitch_mean = 0
        pitch_var = 0
    
    # 3. Zero crossing rate (speaking rate indicator)
    zcr = librosa.feature.zero_crossing_rate(audio)[0]
    zcr_mean = np.mean(zcr)
    
    # Simple rule-based classification
    scores = {
        "neutral": 0.3,
        "happy": 0.2,
        "sad": 0.2,
        "angry": 0.15,
        "fearful": 0.15
    }
    
    # High energy + high pitch variance -> happy or angry
    if energy > 0.05 and pitch_var > 50:
        if zcr_mean > 0.1:
            scores["happy"] = 0.5
            scores["angry"] = 0.3
        else:
            scores["angry"] = 0.5
            scores["happy"] = 0.2
    
    # Low energy + low pitch -> sad
    elif energy < 0.03 and pitch_mean < 150:
        scores["sad"] = 0.6
        scores["neutral"] = 0.2
    
    # High pitch variance + high ZCR -> fearful
    elif pitch_var > 60 and zcr_mean > 0.12:
        scores["fearful"] = 0.5
        scores["neutral"] = 0.2
    
    # Otherwise neutral
    else:
        scores["neutral"] = 0.6
    
    # Normalize scores
    total = sum(scores.values())
    scores = {k: v / total for k, v in scores.items()}
    
    # Find dominant
    dominant = max(scores.items(), key=lambda x: x[1])[0]
    
    return {
        "dominant": dominant,
        "scores": scores
    }


def get_emotion_timeline(
    audio: np.ndarray,
    sr: int,
    window_size: float = 3.0,
    hop_size: float = 1.5
) -> list[dict]:
    """
    Get emotion estimates over time windows.
    
    Args:
        audio: Input audio array
        sr: Sample rate
        window_size: Window size in seconds
        hop_size: Hop size in seconds
        
    Returns:
        List of emotion estimates with timestamps
    """
    window_samples = int(window_size * sr)
    hop_samples = int(hop_size * sr)
    
    timeline = []
    
    for start in range(0, len(audio) - window_samples, hop_samples):
        end = start + window_samples
        window_audio = audio[start:end]
        
        emotion = estimate_emotion(window_audio, sr, use_pretrained=False)
        
        timeline.append({
            "start_time_sec": start / sr,
            "end_time_sec": end / sr,
            "dominant_emotion": emotion["dominant"],
            "scores": emotion["scores"]
        })
    
    return timeline
