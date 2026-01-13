# Miko VoiceKit API Reference

Complete API documentation for all public classes and functions.

## Table of Contents

- [Pipeline](#pipeline)
- [Core Modules](#core-modules)
- [Analysis Modules](#analysis-modules)
- [Utilities](#utilities)

---

## Pipeline

### `VoiceKitPipeline`

Main pipeline class for voice preprocessing and analysis.

```python
from miko_voicekit import VoiceKitPipeline
```

#### Constructor

```python
VoiceKitPipeline(config: Optional[dict] = None)
```

**Parameters:**
- `config` (dict, optional): Configuration dictionary with the following keys:
  - `target_sr` (int): Target sample rate in Hz (default: 16000)
  - `silence_threshold_db` (float): Silence threshold in dB (default: -40)
  - `noise_reduce_factor` (float): Noise reduction strength 0-1 (default: 0.5)
  - `max_speakers` (int): Maximum speakers to detect (default: 5)
  - `enable_emotion` (bool): Enable emotion detection (default: True)
  - `use_pretrained_emotion` (bool): Use pretrained model (default: False)

**Example:**
```python
pipeline = VoiceKitPipeline({
    'target_sr': 16000,
    'silence_threshold_db': -40,
    'noise_reduce_factor': 0.5
})
```

#### Methods

##### `process(audio_path: str) -> dict`

Process a single audio file through the complete pipeline.

**Parameters:**
- `audio_path` (str): Path to audio file

**Returns:**
- `dict`: Processing results with structure:
  ```python
  {
      "file_info": {...},
      "preprocessing": {...},
      "analysis": {...},
      "metadata": {...}
  }
  ```

**Raises:**
- `FileNotFoundError`: If audio file doesn't exist
- `ValueError`: If audio file is invalid

**Example:**
```python
result = pipeline.process("audio.wav")
print(result['analysis']['speaker_count']['estimate'])
```

##### `process_batch(audio_paths: list[str]) -> list[dict]`

Process multiple audio files.

**Parameters:**
- `audio_paths` (list[str]): List of paths to audio files

**Returns:**
- `list[dict]`: List of result dictionaries

**Example:**
```python
results = pipeline.process_batch(["audio1.wav", "audio2.wav"])
```

##### `get_processed_audio(audio_path: str) -> tuple[np.ndarray, int]`

Get preprocessed audio array without analysis.

**Parameters:**
- `audio_path` (str): Path to audio file

**Returns:**
- `tuple`: (audio_array, sample_rate)

**Example:**
```python
audio, sr = pipeline.get_processed_audio("audio.wav")
```

---

## Core Modules

### Audio Loader

```python
from miko_voicekit.core.audio_loader import load_audio, get_audio_info
```

#### `load_audio(file_path: str, sr: int = None) -> tuple[np.ndarray, int]`

Load audio file and return audio array and sample rate.

**Parameters:**
- `file_path` (str): Path to audio file
- `sr` (int, optional): Target sample rate (None = use original)

**Returns:**
- `tuple`: (audio_array, sample_rate)

**Raises:**
- `FileNotFoundError`: If file doesn't exist
- `ValueError`: If file format is unsupported

**Example:**
```python
audio, sr = load_audio("speech.wav")
audio_16k, sr = load_audio("speech.mp3", sr=16000)
```

#### `get_audio_info(file_path: str) -> dict`

Get metadata about an audio file without loading full content.

**Parameters:**
- `file_path` (str): Path to audio file

**Returns:**
- `dict`: File metadata (filename, duration, sample_rate, channels, format)

**Example:**
```python
info = get_audio_info("audio.wav")
print(f"Duration: {info['duration_sec']}s")
```

### Resampler

```python
from miko_voicekit.core.resampler import resample_audio
```

#### `resample_audio(audio: np.ndarray, orig_sr: int, target_sr: int = 16000) -> np.ndarray`

Resample audio to target sample rate.

**Parameters:**
- `audio` (np.ndarray): Input audio array
- `orig_sr` (int): Original sample rate
- `target_sr` (int): Target sample rate (default: 16000)

**Returns:**
- `np.ndarray`: Resampled audio array

**Example:**
```python
audio_16k = resample_audio(audio, 44100, 16000)
```

### Silence Trimmer

```python
from miko_voicekit.core.silence_trimmer import trim_silence, detect_silence_segments
```

#### `trim_silence(audio: np.ndarray, sr: int, threshold_db: float = -40.0) -> tuple[np.ndarray, dict]`

Remove leading and trailing silence from audio.

**Parameters:**
- `audio` (np.ndarray): Input audio array
- `sr` (int): Sample rate
- `threshold_db` (float): Silence threshold in dB (default: -40)

**Returns:**
- `tuple`: (trimmed_audio, metadata_dict)

**Example:**
```python
audio_trimmed, metadata = trim_silence(audio, 16000, threshold_db=-35)
print(f"Removed {metadata['total_duration_removed_sec']}s of silence")
```

#### `detect_silence_segments(audio: np.ndarray, sr: int, threshold_db: float = -40.0, min_silence_duration: float = 0.5) -> list[tuple[float, float]]`

Detect all silence segments in audio.

**Parameters:**
- `audio` (np.ndarray): Input audio array
- `sr` (int): Sample rate
- `threshold_db` (float): Silence threshold in dB
- `min_silence_duration` (float): Minimum silence duration in seconds

**Returns:**
- `list[tuple]`: List of (start_time, end_time) tuples

**Example:**
```python
silence_segments = detect_silence_segments(audio, 16000)
for start, end in silence_segments:
    print(f"Silence from {start:.2f}s to {end:.2f}s")
```

### Noise Suppressor

```python
from miko_voicekit.core.noise_suppressor import suppress_noise, estimate_noise_level
```

#### `suppress_noise(audio: np.ndarray, sr: int, method: str = 'spectral', noise_reduce_factor: float = 0.5) -> np.ndarray`

Apply basic noise suppression to audio.

**Parameters:**
- `audio` (np.ndarray): Input audio array
- `sr` (int): Sample rate
- `method` (str): Method ('spectral' or 'wiener')
- `noise_reduce_factor` (float): Noise reduction strength (0-1)

**Returns:**
- `np.ndarray`: Noise-suppressed audio

**Example:**
```python
audio_clean = suppress_noise(audio, 16000, method='spectral', noise_reduce_factor=0.7)
```

#### `estimate_noise_level(audio: np.ndarray, sr: int) -> float`

Estimate the noise level in the audio signal.

**Parameters:**
- `audio` (np.ndarray): Input audio array
- `sr` (int): Sample rate

**Returns:**
- `float`: Estimated noise level (RMS)

---

## Analysis Modules

### Speaker Counter

```python
from miko_voicekit.analysis.speaker_counter import estimate_speaker_count, get_speaker_segments
```

#### `estimate_speaker_count(audio: np.ndarray, sr: int, max_speakers: int = 5) -> dict`

Estimate the number of speakers in audio.

**Parameters:**
- `audio` (np.ndarray): Input audio array
- `sr` (int): Sample rate
- `max_speakers` (int): Maximum speakers to detect

**Returns:**
- `dict`: {'estimate': int, 'confidence': float}

**Example:**
```python
result = estimate_speaker_count(audio, 16000)
print(f"{result['estimate']} speakers (confidence: {result['confidence']:.2f})")
```

#### `get_speaker_segments(audio: np.ndarray, sr: int, n_speakers: int = 2) -> list[dict]`

Segment audio by speaker (simple diarization).

**Parameters:**
- `audio` (np.ndarray): Input audio array
- `sr` (int): Sample rate
- `n_speakers` (int): Number of speakers to detect

**Returns:**
- `list[dict]`: List of segment dictionaries

**Example:**
```python
segments = get_speaker_segments(audio, 16000, n_speakers=2)
for seg in segments:
    print(f"Speaker {seg['speaker_id']}: {seg['start_time_sec']:.2f}s - {seg['end_time_sec']:.2f}s")
```

### Emotion Estimator

```python
from miko_voicekit.analysis.emotion_estimator import estimate_emotion, get_emotion_timeline
```

#### `estimate_emotion(audio: np.ndarray, sr: int, use_pretrained: bool = True) -> dict`

Estimate emotion from speech audio.

**Parameters:**
- `audio` (np.ndarray): Input audio array
- `sr` (int): Sample rate
- `use_pretrained` (bool): Whether to use pretrained model

**Returns:**
- `dict`: {'dominant': str, 'scores': dict}

**Example:**
```python
emotion = estimate_emotion(audio, 16000, use_pretrained=False)
print(f"Dominant emotion: {emotion['dominant']}")
for emo, score in emotion['scores'].items():
    print(f"  {emo}: {score:.3f}")
```

#### `get_emotion_timeline(audio: np.ndarray, sr: int, window_size: float = 3.0, hop_size: float = 1.5) -> list[dict]`

Get emotion estimates over time windows.

**Parameters:**
- `audio` (np.ndarray): Input audio array
- `sr` (int): Sample rate
- `window_size` (float): Window size in seconds
- `hop_size` (float): Hop size in seconds

**Returns:**
- `list[dict]`: List of emotion estimates with timestamps

**Example:**
```python
timeline = get_emotion_timeline(audio, 16000)
for frame in timeline:
    print(f"{frame['start_time_sec']:.1f}s: {frame['dominant_emotion']}")
```

---

## Utilities

### Validators

```python
from miko_voicekit.utils.validators import validate_audio_file, validate_config
```

#### `validate_audio_file(file_path: str, max_size_mb: float = 100.0) -> tuple[bool, str]`

Validate audio file for processing.

**Parameters:**
- `file_path` (str): Path to audio file
- `max_size_mb` (float): Maximum file size in MB

**Returns:**
- `tuple`: (is_valid, error_message)

**Example:**
```python
is_valid, error = validate_audio_file("audio.wav")
if not is_valid:
    print(f"Validation error: {error}")
```

#### `validate_config(config: dict) -> tuple[bool, str]`

Validate configuration dictionary.

**Parameters:**
- `config` (dict): Configuration dictionary

**Returns:**
- `tuple`: (is_valid, error_message)

### Output Formatter

```python
from miko_voicekit.utils.output_formatter import format_output, save_output, merge_outputs
```

#### `format_output(results: dict, pretty: bool = True) -> str`

Format processing results as JSON string.

**Parameters:**
- `results` (dict): Results dictionary
- `pretty` (bool): Whether to pretty-print JSON

**Returns:**
- `str`: JSON string

#### `save_output(results: dict, output_path: str, pretty: bool = True) -> None`

Save results to JSON file.

**Parameters:**
- `results` (dict): Results dictionary
- `output_path` (str): Path to output file
- `pretty` (bool): Whether to pretty-print JSON

#### `merge_outputs(outputs: list[dict]) -> dict`

Merge multiple output dictionaries (for batch processing).

**Parameters:**
- `outputs` (list[dict]): List of output dictionaries

**Returns:**
- `dict`: Merged dictionary with all results

---

## CLI Reference

### Commands

#### `miko-voicekit process`

Process a single audio file.

```bash
miko-voicekit process AUDIO_FILE [OPTIONS]
```

**Options:**
- `--output, -o PATH`: Output JSON file path
- `--target-sr INTEGER`: Target sample rate (default: 16000)
- `--silence-threshold FLOAT`: Silence threshold in dB (default: -40)
- `--noise-factor FLOAT`: Noise reduction factor 0-1 (default: 0.5)
- `--max-speakers INTEGER`: Maximum speakers to detect (default: 5)
- `--no-emotion`: Disable emotion detection
- `--pretrained-emotion`: Use pretrained emotion model

#### `miko-voicekit batch`

Process multiple audio files in a directory.

```bash
miko-voicekit batch INPUT_DIR [OPTIONS]
```

**Options:**
- `--output-dir, -o PATH`: Output directory (required)
- `--pattern TEXT`: File pattern to match (default: *.wav)
- `--target-sr INTEGER`: Target sample rate (default: 16000)
- `--no-emotion`: Disable emotion detection

#### `miko-voicekit info`

Display version and system information.

```bash
miko-voicekit info
```

---

## Version Information

```python
from miko_voicekit.__version__ import __version__, __author__, __license__

print(__version__)  # "0.1.0"
print(__author__)   # "Artistic Impression"
print(__license__)  # "MIT"
```
