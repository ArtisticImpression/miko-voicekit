# Miko VoiceKit Architecture

## Overview

Miko VoiceKit follows a modular, pipeline-based architecture designed for extensibility and maintainability. The system is organized into distinct layers, each with specific responsibilities.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        User Interface                        │
├──────────────────────────┬──────────────────────────────────┤
│      CLI (Click)         │      Python API                   │
└──────────────────────────┴──────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Pipeline Orchestration                     │
│                   (VoiceKitPipeline)                        │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        ▼                     ▼                     ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│ Core Modules │    │   Analysis   │    │  Utilities   │
│              │    │   Modules    │    │              │
├──────────────┤    ├──────────────┤    ├──────────────┤
│ AudioLoader  │    │ SpeakerCount │    │ Validators   │
│ Resampler    │    │ Emotion Est. │    │ Formatters   │
│ SilenceTrim  │    │              │    │              │
│ NoiseSuppres │    │              │    │              │
└──────────────┘    └──────────────┘    └──────────────┘
```

## Module Layers

### 1. Core Processing Layer (`miko_voicekit/core/`)

Handles fundamental audio preprocessing operations:

- **AudioLoader**: Loads audio files in various formats (WAV, MP3, FLAC)
  - Uses `soundfile` for WAV/FLAC (fast)
  - Falls back to `librosa` for MP3 and other formats
  - Converts stereo to mono automatically
  
- **Resampler**: Resamples audio to target sample rate
  - Uses `librosa.resample()` with `kaiser_best` quality
  - Preserves audio quality during resampling
  
- **SilenceTrimmer**: Removes silence from audio
  - Energy-based detection using RMS
  - Configurable threshold in dB
  - Returns metadata about removed segments
  
- **NoiseSuppressor**: Reduces background noise
  - Spectral subtraction method
  - Wiener filtering option
  - Configurable noise reduction factor

### 2. Analysis Layer (`miko_voicekit/analysis/`)

Performs higher-level audio analysis:

- **SpeakerCounter**: Estimates number of speakers
  - Extracts MFCC features
  - K-means clustering on features
  - Elbow method for optimal cluster count
  - Returns estimate with confidence score
  
- **EmotionEstimator**: Detects emotion in speech
  - **Simple mode**: Acoustic features (energy, pitch, ZCR)
  - **Pretrained mode**: Wav2Vec2 model from Hugging Face
  - Returns dominant emotion and confidence scores

### 3. Pipeline Layer (`miko_voicekit/pipeline/`)

Orchestrates the complete processing flow:

- **VoiceKitPipeline**: Main pipeline class
  - Configurable processing steps
  - Sequential execution: load → resample → trim → denoise → analyze
  - Error handling and validation
  - Batch processing support
  - Timing and metadata collection

### 4. Utilities Layer (`miko_voicekit/utils/`)

Provides supporting functionality:

- **Validators**: Input validation
  - Audio file validation (format, size, existence)
  - Configuration validation
  - Output path validation
  
- **OutputFormatter**: JSON output formatting
  - Standardized output structure
  - Pretty printing
  - Batch result merging

### 5. CLI Layer (`miko_voicekit/cli/`)

Command-line interface:

- **Main CLI**: Click-based interface
  - `process`: Single file processing
  - `batch`: Directory batch processing
  - `info`: System information
  - Rich output with progress indicators

## Data Flow

### Single File Processing

```
Input Audio File
      │
      ▼
[Validation] ──✗──> Error
      │ ✓
      ▼
[Load Audio] ──> (audio_array, sample_rate)
      │
      ▼
[Resample] ──> (audio_16khz, 16000)
      │
      ▼
[Trim Silence] ──> (audio_trimmed, trim_metadata)
      │
      ▼
[Suppress Noise] ──> (audio_clean, 16000)
      │
      ├──> [Speaker Count] ──> (estimate, confidence)
      │
      └──> [Emotion Detect] ──> (dominant, scores)
      │
      ▼
[Format Output] ──> JSON Result
      │
      ▼
Output (Console/File)
```

### Batch Processing

```
Input Directory
      │
      ▼
[Find Audio Files] ──> [file1, file2, ...]
      │
      ▼
[For Each File]
      │
      ├──> [Process File] ──> result1.json
      ├──> [Process File] ──> result2.json
      └──> [Process File] ──> result3.json
      │
      ▼
[Merge Results] ──> batch_summary.json
```

## Design Principles

### 1. Modularity

Each module has a single, well-defined responsibility. Modules can be used independently or as part of the pipeline.

```python
# Use modules independently
from miko_voicekit.core.audio_loader import load_audio
from miko_voicekit.core.resampler import resample_audio

audio, sr = load_audio("file.wav")
audio_16k = resample_audio(audio, sr, 16000)
```

### 2. Configurability

Pipeline behavior is controlled through configuration dictionaries:

```python
config = {
    'target_sr': 16000,
    'silence_threshold_db': -40,
    'noise_reduce_factor': 0.5,
    'max_speakers': 5,
    'enable_emotion': True
}
pipeline = VoiceKitPipeline(config)
```

### 3. Extensibility

New modules can be added without modifying existing code:

```python
# Add new preprocessing module
from miko_voicekit.core.new_module import new_function

# Extend pipeline
class CustomPipeline(VoiceKitPipeline):
    def process(self, audio_path):
        result = super().process(audio_path)
        # Add custom processing
        return result
```

### 4. Error Handling

Comprehensive validation and error handling at each layer:

- Input validation before processing
- Graceful fallbacks (e.g., simple emotion if pretrained fails)
- Informative error messages
- Batch processing continues on individual failures

## Performance Considerations

### Memory Efficiency

- Audio is processed in-place where possible
- No unnecessary copies of audio data
- Streaming support for large files (future enhancement)

### Processing Speed

- Fast libraries: `soundfile` for WAV, `librosa` for resampling
- Configurable quality vs. speed tradeoffs
- Optional features can be disabled (e.g., emotion detection)

### Scalability

- Batch processing for multiple files
- Independent processing (parallelization possible)
- Lightweight by default (pretrained models optional)

## Future Enhancements

### Planned Features

1. **Streaming Support**: Process audio in chunks for very large files
2. **GPU Acceleration**: CUDA support for faster processing
3. **Advanced Diarization**: Better speaker segmentation
4. **Language Detection**: Identify spoken language
5. **Quality Metrics**: Audio quality assessment
6. **Plugin System**: Dynamic module loading

### Integration Points

The architecture is designed for easy integration:

- **As Library**: Import and use in Python applications
- **As Service**: Wrap in REST API (Flask/FastAPI)
- **As CLI Tool**: Use in shell scripts and pipelines
- **As Microservice**: Deploy in containerized environments

## Technology Stack

| Layer | Technologies |
|-------|-------------|
| Audio I/O | `soundfile`, `librosa` |
| Signal Processing | `scipy`, `numpy` |
| Machine Learning | `scikit-learn`, `transformers` (optional) |
| CLI | `click` |
| Testing | `pytest` |
| Code Quality | `black`, `flake8`, `mypy` |

## Conclusion

Miko VoiceKit's architecture prioritizes:

- **Simplicity**: Easy to understand and use
- **Modularity**: Components can be used independently
- **Extensibility**: Easy to add new features
- **Reliability**: Comprehensive validation and error handling
- **Performance**: Efficient processing with quality results

This design makes it suitable for both research prototyping and production deployment in the Miko AI ecosystem.
