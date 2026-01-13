# Pretrained Models

This directory is for storing pretrained models used by Miko VoiceKit.

## Emotion Recognition Model

The emotion estimator can use a pretrained Wav2Vec2 model from Hugging Face.

### Automatic Download

When you use `use_pretrained_emotion=True`, the model will be automatically downloaded on first use:

```python
from miko_voicekit import VoiceKitPipeline

pipeline = VoiceKitPipeline({
    'use_pretrained_emotion': True
})
```

### Model Details

- **Model**: `ehcalabres/wav2vec2-lg-xlsr-en-speech-emotion-recognition`
- **Size**: ~300MB
- **Emotions**: angry, calm, disgust, fearful, happy, neutral, sad, surprised
- **Requirements**: `transformers` and `torch` packages

### Installation

To use pretrained models, install the optional dependencies:

```bash
pip install miko-voicekit[emotion]
```

Or manually:

```bash
pip install transformers torch
```

## Custom Models

You can add your own pretrained models to this directory and modify the emotion estimator to use them.

## Note

Model files are excluded from git by default (see `.gitignore`) to keep the repository size manageable.
