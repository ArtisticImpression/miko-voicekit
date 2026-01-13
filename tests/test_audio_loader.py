"""Tests for audio loader module."""

import pytest
import numpy as np
from miko_voicekit.core.audio_loader import load_audio, get_audio_info


def test_load_audio_file_not_found():
    """Test that FileNotFoundError is raised for non-existent file."""
    with pytest.raises(FileNotFoundError):
        load_audio("nonexistent_file.wav")


def test_load_audio_returns_tuple():
    """Test that load_audio returns a tuple of (audio, sr)."""
    # This test would need a real audio file
    # For now, it's a placeholder
    pass


def test_get_audio_info_file_not_found():
    """Test that FileNotFoundError is raised for non-existent file."""
    with pytest.raises(FileNotFoundError):
        get_audio_info("nonexistent_file.wav")


# Add more tests with actual audio files
