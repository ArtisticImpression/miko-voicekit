"""
Miko VoiceKit - A modular voice preprocessing toolkit
Developed by Artistic Impression for Miko AI

This package provides tools for preparing raw audio for downstream AI systems.
"""

from miko_voicekit.__version__ import __version__
from miko_voicekit.pipeline.processor import VoiceKitPipeline

__all__ = ["__version__", "VoiceKitPipeline"]
