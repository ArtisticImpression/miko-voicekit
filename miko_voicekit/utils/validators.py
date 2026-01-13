"""Input validation utilities."""

import os
from typing import Any


def validate_audio_file(file_path: str, max_size_mb: float = 100.0) -> tuple[bool, str]:
    """
    Validate audio file for processing.
    
    Args:
        file_path: Path to audio file
        max_size_mb: Maximum file size in MB
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check existence
    if not os.path.exists(file_path):
        return False, f"File not found: {file_path}"
    
    # Check if it's a file
    if not os.path.isfile(file_path):
        return False, f"Path is not a file: {file_path}"
    
    # Check file extension
    valid_extensions = ['.wav', '.mp3', '.flac', '.ogg', '.m4a']
    file_ext = os.path.splitext(file_path)[1].lower()
    
    if file_ext not in valid_extensions:
        return False, f"Unsupported file format: {file_ext}. Supported: {', '.join(valid_extensions)}"
    
    # Check file size
    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if file_size_mb > max_size_mb:
        return False, f"File too large: {file_size_mb:.2f}MB (max: {max_size_mb}MB)"
    
    return True, ""


def validate_config(config: dict) -> tuple[bool, str]:
    """
    Validate configuration dictionary.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not isinstance(config, dict):
        return False, "Config must be a dictionary"
    
    # Check target sample rate
    if 'target_sr' in config:
        sr = config['target_sr']
        if not isinstance(sr, int) or sr <= 0:
            return False, f"Invalid target_sr: {sr}. Must be positive integer"
        if sr < 8000 or sr > 48000:
            return False, f"target_sr {sr} out of reasonable range (8000-48000)"
    
    # Check silence threshold
    if 'silence_threshold_db' in config:
        threshold = config['silence_threshold_db']
        if not isinstance(threshold, (int, float)):
            return False, f"Invalid silence_threshold_db: {threshold}"
        if threshold > 0 or threshold < -80:
            return False, f"silence_threshold_db {threshold} out of range (-80 to 0)"
    
    # Check noise reduction factor
    if 'noise_reduce_factor' in config:
        factor = config['noise_reduce_factor']
        if not isinstance(factor, (int, float)):
            return False, f"Invalid noise_reduce_factor: {factor}"
        if factor < 0 or factor > 1:
            return False, f"noise_reduce_factor {factor} out of range (0-1)"
    
    # Check max speakers
    if 'max_speakers' in config:
        max_spk = config['max_speakers']
        if not isinstance(max_spk, int) or max_spk < 1:
            return False, f"Invalid max_speakers: {max_spk}. Must be positive integer"
    
    return True, ""


def validate_output_path(output_path: str, create_dirs: bool = True) -> tuple[bool, str]:
    """
    Validate output file path.
    
    Args:
        output_path: Path for output file
        create_dirs: Whether to create parent directories
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Check if parent directory exists
    parent_dir = os.path.dirname(output_path)
    
    if parent_dir and not os.path.exists(parent_dir):
        if create_dirs:
            try:
                os.makedirs(parent_dir, exist_ok=True)
            except Exception as e:
                return False, f"Cannot create output directory: {e}"
        else:
            return False, f"Output directory does not exist: {parent_dir}"
    
    # Check if file already exists and is writable
    if os.path.exists(output_path):
        if not os.access(output_path, os.W_OK):
            return False, f"Output file is not writable: {output_path}"
    
    return True, ""
