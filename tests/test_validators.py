"""Tests for validators."""

import pytest
from miko_voicekit.utils.validators import validate_config, validate_audio_file
import tempfile
import os


def test_validate_config_valid():
    """Test validation of valid config."""
    config = {
        'target_sr': 16000,
        'silence_threshold_db': -40,
        'noise_reduce_factor': 0.5,
        'max_speakers': 5
    }
    is_valid, error = validate_config(config)
    assert is_valid is True
    assert error == ""


def test_validate_config_invalid_sr():
    """Test validation of invalid sample rate."""
    config = {'target_sr': -1}
    is_valid, error = validate_config(config)
    assert is_valid is False
    assert "target_sr" in error


def test_validate_config_invalid_threshold():
    """Test validation of invalid silence threshold."""
    config = {'silence_threshold_db': 10}  # Should be negative
    is_valid, error = validate_config(config)
    assert is_valid is False


def test_validate_audio_file_not_found():
    """Test validation of non-existent file."""
    is_valid, error = validate_audio_file("nonexistent.wav")
    assert is_valid is False
    assert "not found" in error.lower()


def test_validate_audio_file_invalid_extension():
    """Test validation of unsupported file format."""
    # Create temp file with wrong extension
    with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as tmp:
        tmp_path = tmp.name
    
    try:
        is_valid, error = validate_audio_file(tmp_path)
        assert is_valid is False
        assert "format" in error.lower()
    finally:
        os.unlink(tmp_path)
