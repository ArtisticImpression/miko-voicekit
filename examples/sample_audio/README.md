# Sample Audio Files

This directory is for sample audio files used in examples and testing.

## Adding Sample Files

Place your WAV or MP3 audio files here to test the toolkit:

```bash
examples/sample_audio/
├── sample1.wav
├── sample2.mp3
└── ...
```

## Generating Test Audio

You can generate simple test audio files using Python:

```python
import numpy as np
import soundfile as sf

# Generate 5 seconds of 440Hz sine wave (A note)
sample_rate = 16000
duration = 5
t = np.linspace(0, duration, int(sample_rate * duration))
audio = 0.5 * np.sin(2 * np.pi * 440 * t)

# Save as WAV
sf.write('sample1.wav', audio, sample_rate)
```

## Note

Sample audio files are excluded from git by default (see `.gitignore`).
This keeps the repository size small.
