"""Tests for VoiceKitPipeline."""

import pytest
from miko_voicekit.pipeline.processor import VoiceKitPipeline


def test_pipeline_initialization():
    """Test that pipeline can be initialized."""
    pipeline = VoiceKitPipeline()
    assert pipeline is not None
    assert pipeline.target_sr == 16000


def test_pipeline_with_config():
    """Test pipeline initialization with custom config."""
    config = {
        'target_sr': 22050,
        'silence_threshold_db': -35,
        'noise_reduce_factor': 0.7
    }
    pipeline = VoiceKitPipeline(config)
    assert pipeline.target_sr == 22050
    assert pipeline.silence_threshold_db == -35
    assert pipeline.noise_reduce_factor == 0.7


def test_pipeline_invalid_config():
    """Test that invalid config raises ValueError."""
    config = {'target_sr': -1}  # Invalid sample rate
    with pytest.raises(ValueError):
        VoiceKitPipeline(config)


def test_pipeline_process_file_not_found():
    """Test that processing non-existent file raises error."""
    pipeline = VoiceKitPipeline()
    with pytest.raises(ValueError):
        pipeline.process("nonexistent_file.wav")


# Add more integration tests with real audio files
