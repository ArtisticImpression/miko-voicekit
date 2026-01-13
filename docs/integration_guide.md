# Integration Guide: Miko VoiceKit → Miko AI

This guide explains how to integrate **Miko VoiceKit** into the proprietary **Miko** AI product.

## Overview

Miko VoiceKit serves as a preprocessing layer that prepares raw audio for Miko's downstream AI systems (ASR, NLU, etc.). The toolkit handles:

- Audio format normalization
- Quality enhancement (noise reduction, silence removal)
- Metadata extraction (speaker count, emotion)

## Integration Patterns

### Pattern 1: Preprocessing Pipeline

Use VoiceKit to preprocess audio before feeding to Miko's ASR system.

```python
from miko_voicekit import VoiceKitPipeline
from miko.asr import MikoASR  # Your proprietary ASR

# Initialize components
voicekit = VoiceKitPipeline({'target_sr': 16000})
asr = MikoASR()

# Process audio
def process_voice_input(audio_path):
    # Step 1: Preprocess with VoiceKit
    preprocessed_audio, sr = voicekit.get_processed_audio(audio_path)
    
    # Step 2: Transcribe with Miko ASR
    transcription = asr.transcribe(preprocessed_audio, sr)
    
    # Step 3: Get metadata
    metadata = voicekit.process(audio_path)
    
    return {
        'transcription': transcription,
        'speaker_count': metadata['analysis']['speaker_count']['estimate'],
        'emotion': metadata['analysis']['emotion']['dominant']
    }
```

### Pattern 2: Metadata Enrichment

Use VoiceKit to add metadata to Miko's existing pipeline.

```python
from miko_voicekit import VoiceKitPipeline
from miko.core import MikoProcessor

class EnrichedMikoProcessor(MikoProcessor):
    def __init__(self):
        super().__init__()
        self.voicekit = VoiceKitPipeline()
    
    def process(self, audio_path):
        # Get Miko's standard processing
        miko_result = super().process(audio_path)
        
        # Enrich with VoiceKit metadata
        voicekit_result = self.voicekit.process(audio_path)
        
        # Merge results
        miko_result['metadata'] = {
            'speaker_count': voicekit_result['analysis']['speaker_count'],
            'emotion': voicekit_result['analysis']['emotion'],
            'audio_quality': {
                'silence_removed': voicekit_result['preprocessing']['silence_removed_sec'],
                'noise_suppressed': voicekit_result['preprocessing']['noise_suppression_applied']
            }
        }
        
        return miko_result
```

### Pattern 3: Real-time Streaming

For real-time applications, process audio in chunks.

```python
from miko_voicekit.core import resample_audio, suppress_noise, trim_silence
from miko.streaming import MikoStreamProcessor
import numpy as np

class StreamingVoiceProcessor:
    def __init__(self, target_sr=16000):
        self.target_sr = target_sr
        self.miko_stream = MikoStreamProcessor()
        self.buffer = np.array([])
    
    def process_chunk(self, audio_chunk, sr):
        # Resample chunk
        if sr != self.target_sr:
            audio_chunk = resample_audio(audio_chunk, sr, self.target_sr)
        
        # Denoise
        audio_chunk = suppress_noise(audio_chunk, self.target_sr, noise_reduce_factor=0.3)
        
        # Add to buffer
        self.buffer = np.concatenate([self.buffer, audio_chunk])
        
        # Process with Miko when buffer is large enough
        if len(self.buffer) > self.target_sr * 2:  # 2 seconds
            result = self.miko_stream.process(self.buffer)
            self.buffer = np.array([])  # Clear buffer
            return result
        
        return None
```

### Pattern 4: Batch Processing Service

Create a service that processes multiple files for Miko.

```python
from miko_voicekit import VoiceKitPipeline
from miko.batch import MikoBatchProcessor
from pathlib import Path
import json

class MikoVoiceKitService:
    def __init__(self):
        self.voicekit = VoiceKitPipeline()
        self.miko_batch = MikoBatchProcessor()
    
    def process_batch(self, input_dir, output_dir):
        """Process all audio files in a directory."""
        input_path = Path(input_dir)
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        # Find audio files
        audio_files = list(input_path.glob("*.wav")) + list(input_path.glob("*.mp3"))
        
        results = []
        for audio_file in audio_files:
            # Preprocess with VoiceKit
            voicekit_result = self.voicekit.process(str(audio_file))
            
            # Get preprocessed audio
            preprocessed_audio, sr = self.voicekit.get_processed_audio(str(audio_file))
            
            # Process with Miko
            miko_result = self.miko_batch.process_audio(preprocessed_audio, sr)
            
            # Combine results
            combined_result = {
                'file': audio_file.name,
                'miko': miko_result,
                'voicekit': voicekit_result
            }
            
            # Save
            output_file = output_path / f"{audio_file.stem}_result.json"
            with open(output_file, 'w') as f:
                json.dump(combined_result, f, indent=2)
            
            results.append(combined_result)
        
        return results
```

## Configuration Best Practices

### For Speech Recognition

```python
# Optimize for ASR
voicekit = VoiceKitPipeline({
    'target_sr': 16000,              # Standard ASR sample rate
    'silence_threshold_db': -40,     # Remove silence
    'noise_reduce_factor': 0.5,      # Moderate noise reduction
    'enable_emotion': False,         # Disable if not needed
})
```

### For Emotion Analysis

```python
# Optimize for emotion detection
voicekit = VoiceKitPipeline({
    'target_sr': 16000,
    'silence_threshold_db': -35,     # Less aggressive trimming
    'noise_reduce_factor': 0.3,      # Light noise reduction (preserve emotion cues)
    'enable_emotion': True,
    'use_pretrained_emotion': True,  # Better accuracy
})
```

### For Speaker Diarization

```python
# Optimize for speaker analysis
voicekit = VoiceKitPipeline({
    'target_sr': 16000,
    'silence_threshold_db': -45,     # Keep more audio
    'noise_reduce_factor': 0.4,
    'max_speakers': 10,              # Allow more speakers
    'enable_emotion': False,
})
```

## API Integration

### REST API Wrapper

Create a REST API around VoiceKit for microservice architecture:

```python
from flask import Flask, request, jsonify
from miko_voicekit import VoiceKitPipeline
import tempfile
import os

app = Flask(__name__)
voicekit = VoiceKitPipeline()

@app.route('/api/v1/preprocess', methods=['POST'])
def preprocess_audio():
    """Preprocess audio file."""
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
    
    audio_file = request.files['audio']
    
    # Save temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp:
        audio_file.save(tmp.name)
        tmp_path = tmp.name
    
    try:
        # Process
        result = voicekit.process(tmp_path)
        return jsonify(result)
    finally:
        # Cleanup
        os.unlink(tmp_path)

@app.route('/api/v1/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({'status': 'healthy', 'service': 'miko-voicekit'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

### gRPC Service

For high-performance integration:

```python
# voicekit_service.proto
"""
syntax = "proto3";

service VoiceKitService {
    rpc PreprocessAudio (AudioRequest) returns (AudioResponse);
}

message AudioRequest {
    bytes audio_data = 1;
    int32 sample_rate = 2;
}

message AudioResponse {
    bytes preprocessed_audio = 1;
    int32 sample_rate = 2;
    SpeakerCount speaker_count = 3;
    Emotion emotion = 4;
}
"""

# Implementation
import grpc
from concurrent import futures
import voicekit_pb2
import voicekit_pb2_grpc
from miko_voicekit import VoiceKitPipeline
import numpy as np

class VoiceKitServicer(voicekit_pb2_grpc.VoiceKitServiceServicer):
    def __init__(self):
        self.pipeline = VoiceKitPipeline()
    
    def PreprocessAudio(self, request, context):
        # Convert bytes to numpy array
        audio = np.frombuffer(request.audio_data, dtype=np.float32)
        
        # Process (simplified - would need temp file in reality)
        # preprocessed_audio, sr = self.pipeline.get_processed_audio(...)
        
        # Return response
        return voicekit_pb2.AudioResponse(
            preprocessed_audio=preprocessed_audio.tobytes(),
            sample_rate=sr,
            # ... other fields
        )
```

## Performance Optimization

### Caching

```python
from functools import lru_cache
import hashlib

class CachedVoiceKitPipeline:
    def __init__(self):
        self.pipeline = VoiceKitPipeline()
        self.cache = {}
    
    def _get_file_hash(self, file_path):
        """Get hash of file for caching."""
        with open(file_path, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    
    def process(self, audio_path):
        """Process with caching."""
        file_hash = self._get_file_hash(audio_path)
        
        if file_hash in self.cache:
            return self.cache[file_hash]
        
        result = self.pipeline.process(audio_path)
        self.cache[file_hash] = result
        
        return result
```

### Parallel Processing

```python
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from miko_voicekit import VoiceKitPipeline

def process_file(audio_path):
    """Process single file (for parallel execution)."""
    pipeline = VoiceKitPipeline()
    return pipeline.process(audio_path)

def parallel_batch_process(audio_files, max_workers=4):
    """Process files in parallel."""
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(process_file, audio_files))
    return results
```

## Error Handling

```python
from miko_voicekit import VoiceKitPipeline
import logging

logger = logging.getLogger(__name__)

class RobustVoiceKitProcessor:
    def __init__(self):
        self.pipeline = VoiceKitPipeline()
    
    def process_with_fallback(self, audio_path):
        """Process with error handling and fallback."""
        try:
            return self.pipeline.process(audio_path)
        except FileNotFoundError:
            logger.error(f"Audio file not found: {audio_path}")
            return None
        except ValueError as e:
            logger.error(f"Invalid audio file {audio_path}: {e}")
            return None
        except Exception as e:
            logger.exception(f"Unexpected error processing {audio_path}")
            # Fallback: try with minimal processing
            try:
                minimal_pipeline = VoiceKitPipeline({
                    'enable_emotion': False,
                    'noise_reduce_factor': 0.0
                })
                return minimal_pipeline.process(audio_path)
            except:
                return None
```

## Deployment

### Docker Container

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libsndfile1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY miko_voicekit/ ./miko_voicekit/
COPY setup.py .

# Install package
RUN pip install -e .

# Run service
CMD ["python", "service.py"]
```

### Kubernetes Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: miko-voicekit
spec:
  replicas: 3
  selector:
    matchLabels:
      app: miko-voicekit
  template:
    metadata:
      labels:
        app: miko-voicekit
    spec:
      containers:
      - name: voicekit
        image: miko/voicekit:0.1.0
        ports:
        - containerPort: 5000
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "2000m"
```

## Monitoring

```python
from miko_voicekit import VoiceKitPipeline
import time
import logging

class MonitoredVoiceKitPipeline:
    def __init__(self):
        self.pipeline = VoiceKitPipeline()
        self.logger = logging.getLogger(__name__)
        self.metrics = {
            'total_processed': 0,
            'total_errors': 0,
            'avg_processing_time': 0
        }
    
    def process(self, audio_path):
        """Process with monitoring."""
        start_time = time.time()
        
        try:
            result = self.pipeline.process(audio_path)
            
            # Update metrics
            self.metrics['total_processed'] += 1
            processing_time = time.time() - start_time
            
            # Update average
            n = self.metrics['total_processed']
            self.metrics['avg_processing_time'] = (
                (self.metrics['avg_processing_time'] * (n - 1) + processing_time) / n
            )
            
            self.logger.info(f"Processed {audio_path} in {processing_time:.2f}s")
            
            return result
            
        except Exception as e:
            self.metrics['total_errors'] += 1
            self.logger.error(f"Error processing {audio_path}: {e}")
            raise
    
    def get_metrics(self):
        """Get current metrics."""
        return self.metrics
```

## Testing Integration

```python
import unittest
from miko_voicekit import VoiceKitPipeline
from miko.test_utils import create_test_audio

class TestMikoVoiceKitIntegration(unittest.TestCase):
    def setUp(self):
        self.voicekit = VoiceKitPipeline()
    
    def test_preprocessing_output_format(self):
        """Test that VoiceKit output matches Miko's expected format."""
        test_audio = create_test_audio()
        result = self.voicekit.process(test_audio)
        
        # Verify structure
        self.assertIn('file_info', result)
        self.assertIn('preprocessing', result)
        self.assertIn('analysis', result)
        
        # Verify sample rate
        self.assertEqual(result['file_info']['sample_rate'], 16000)
    
    def test_integration_with_miko_asr(self):
        """Test integration with Miko ASR."""
        from miko.asr import MikoASR
        
        test_audio = create_test_audio()
        preprocessed_audio, sr = self.voicekit.get_processed_audio(test_audio)
        
        asr = MikoASR()
        transcription = asr.transcribe(preprocessed_audio, sr)
        
        self.assertIsNotNone(transcription)
```

## Conclusion

Miko VoiceKit integrates seamlessly with Miko AI through:

1. **Preprocessing Pipeline**: Clean audio before ASR
2. **Metadata Enrichment**: Add speaker/emotion data
3. **Flexible APIs**: REST, gRPC, or direct Python
4. **Production Ready**: Docker, Kubernetes, monitoring

Choose the integration pattern that best fits your Miko architecture!
