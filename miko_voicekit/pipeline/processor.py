"""Main voice processing pipeline."""

import time
import numpy as np
from typing import Optional

from miko_voicekit.core.audio_loader import load_audio, get_audio_info
from miko_voicekit.core.resampler import resample_audio
from miko_voicekit.core.silence_trimmer import trim_silence
from miko_voicekit.core.noise_suppressor import suppress_noise
from miko_voicekit.analysis.speaker_counter import estimate_speaker_count
from miko_voicekit.analysis.emotion_estimator import estimate_emotion
from miko_voicekit.utils.validators import validate_audio_file, validate_config
from miko_voicekit.utils.output_formatter import create_output_structure
from miko_voicekit.__version__ import __version__


class VoiceKitPipeline:
    """
    Main pipeline for voice preprocessing and analysis.
    
    This class orchestrates the complete processing flow:
    1. Load audio
    2. Resample to target sample rate
    3. Trim silence
    4. Suppress noise
    5. Estimate speaker count
    6. Estimate emotion
    7. Generate structured output
    """
    
    def __init__(self, config: Optional[dict] = None):
        """
        Initialize pipeline with configuration.
        
        Args:
            config: Configuration dictionary with optional keys:
                - target_sr: Target sample rate (default: 16000)
                - silence_threshold_db: Silence threshold (default: -40)
                - noise_reduce_factor: Noise reduction strength (default: 0.5)
                - max_speakers: Maximum speakers to detect (default: 5)
                - enable_emotion: Enable emotion detection (default: True)
                - use_pretrained_emotion: Use pretrained model (default: False)
        """
        self.config = config or {}
        
        # Validate config
        is_valid, error_msg = validate_config(self.config)
        if not is_valid:
            raise ValueError(f"Invalid configuration: {error_msg}")
        
        # Set defaults
        self.target_sr = self.config.get('target_sr', 16000)
        self.silence_threshold_db = self.config.get('silence_threshold_db', -40.0)
        self.noise_reduce_factor = self.config.get('noise_reduce_factor', 0.5)
        self.max_speakers = self.config.get('max_speakers', 5)
        self.enable_emotion = self.config.get('enable_emotion', True)
        self.use_pretrained_emotion = self.config.get('use_pretrained_emotion', False)
    
    def process(self, audio_path: str) -> dict:
        """
        Process a single audio file through the complete pipeline.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Dictionary with processing results
            
        Raises:
            FileNotFoundError: If audio file doesn't exist
            ValueError: If audio file is invalid
        """
        start_time = time.time()
        
        # Validate input
        is_valid, error_msg = validate_audio_file(audio_path)
        if not is_valid:
            raise ValueError(error_msg)
        
        # Get file info
        file_info = get_audio_info(audio_path)
        original_duration = file_info['duration_sec']
        
        # Step 1: Load audio
        audio, orig_sr = load_audio(audio_path)
        
        # Step 2: Resample
        if orig_sr != self.target_sr:
            audio = resample_audio(audio, orig_sr, self.target_sr)
        
        # Step 3: Trim silence
        audio, trim_metadata = trim_silence(
            audio,
            self.target_sr,
            threshold_db=self.silence_threshold_db
        )
        
        # Step 4: Suppress noise
        audio = suppress_noise(
            audio,
            self.target_sr,
            noise_reduce_factor=self.noise_reduce_factor
        )
        
        # Calculate processed duration
        processed_duration = len(audio) / self.target_sr
        
        # Step 5: Estimate speaker count
        speaker_result = estimate_speaker_count(
            audio,
            self.target_sr,
            max_speakers=self.max_speakers
        )
        
        # Step 6: Estimate emotion
        if self.enable_emotion:
            emotion_result = estimate_emotion(
                audio,
                self.target_sr,
                use_pretrained=self.use_pretrained_emotion
            )
        else:
            emotion_result = None
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        # Create output structure
        output = create_output_structure(
            file_info={
                "filename": file_info['filename'],
                "original_duration_sec": round(original_duration, 2),
                "processed_duration_sec": round(processed_duration, 2),
                "sample_rate": self.target_sr,
                "channels": 1  # Always mono after processing
            },
            preprocessing={
                "silence_removed_sec": round(trim_metadata['total_duration_removed_sec'], 2),
                "noise_suppression_applied": True,
                "noise_reduce_factor": self.noise_reduce_factor
            },
            analysis={
                "speaker_count": speaker_result,
                "emotion": emotion_result
            },
            processing_time=processing_time,
            voicekit_version=__version__
        )
        
        return output
    
    def process_batch(self, audio_paths: list[str]) -> list[dict]:
        """
        Process multiple audio files.
        
        Args:
            audio_paths: List of paths to audio files
            
        Returns:
            List of result dictionaries
        """
        results = []
        
        for audio_path in audio_paths:
            try:
                result = self.process(audio_path)
                results.append(result)
            except Exception as e:
                # Add error result
                results.append({
                    "file_info": {"filename": audio_path},
                    "error": str(e),
                    "success": False
                })
        
        return results
    
    def get_processed_audio(self, audio_path: str) -> tuple[np.ndarray, int]:
        """
        Get preprocessed audio array (without analysis).
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Tuple of (audio_array, sample_rate)
        """
        # Validate input
        is_valid, error_msg = validate_audio_file(audio_path)
        if not is_valid:
            raise ValueError(error_msg)
        
        # Load and preprocess
        audio, orig_sr = load_audio(audio_path)
        
        if orig_sr != self.target_sr:
            audio = resample_audio(audio, orig_sr, self.target_sr)
        
        audio, _ = trim_silence(audio, self.target_sr, threshold_db=self.silence_threshold_db)
        audio = suppress_noise(audio, self.target_sr, noise_reduce_factor=self.noise_reduce_factor)
        
        return audio, self.target_sr
