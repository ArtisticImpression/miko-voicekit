# Deployment Guide - Miko VoiceKit

## 🚀 Deployment Options

### Option 1: Docker Container (Recommended)

#### Dockerfile

```dockerfile
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libsndfile1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY miko_voicekit/ ./miko_voicekit/
COPY setup.py .
COPY README.md .
COPY LICENSE .

# Install package
RUN pip install --no-cache-dir -e .

# Create directories for data
RUN mkdir -p /app/input /app/output

# Expose port for API (if using REST wrapper)
EXPOSE 5000

# Default command
CMD ["python", "-m", "miko_voicekit.cli.main", "--help"]
```

#### Build and Run

```bash
# Build image
docker build -t miko-voicekit:0.1.0 .

# Run CLI
docker run --rm \
  -v $(pwd)/audio:/app/input \
  -v $(pwd)/results:/app/output \
  miko-voicekit:0.1.0 \
  python -m miko_voicekit.cli.main process /app/input/audio.wav --output /app/output/result.json

# Run batch processing
docker run --rm \
  -v $(pwd)/audio:/app/input \
  -v $(pwd)/results:/app/output \
  miko-voicekit:0.1.0 \
  python -m miko_voicekit.cli.main batch /app/input --output-dir /app/output
```

#### Docker Compose

```yaml
version: '3.8'

services:
  miko-voicekit:
    build: .
    image: miko-voicekit:0.1.0
    volumes:
      - ./audio:/app/input
      - ./results:/app/output
    environment:
      - PYTHONUNBUFFERED=1
    command: python -m miko_voicekit.cli.main batch /app/input --output-dir /app/output
```

---

### Option 2: REST API Service

#### Create API Server (`api_server.py`)

```python
from flask import Flask, request, jsonify, send_file
from miko_voicekit import VoiceKitPipeline
import tempfile
import os
import json

app = Flask(__name__)
pipeline = VoiceKitPipeline()

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'service': 'miko-voicekit',
        'version': '0.1.0'
    })

@app.route('/process', methods=['POST'])
def process_audio():
    """Process audio file."""
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file provided'}), 400
    
    audio_file = request.files['audio']
    
    # Save temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp:
        audio_file.save(tmp.name)
        tmp_path = tmp.name
    
    try:
        # Process
        result = pipeline.process(tmp_path)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        # Cleanup
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

@app.route('/process-url', methods=['POST'])
def process_url():
    """Process audio from URL."""
    data = request.get_json()
    if 'url' not in data:
        return jsonify({'error': 'No URL provided'}), 400
    
    # Download and process (implementation needed)
    return jsonify({'error': 'Not implemented'}), 501

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
```

#### API Dockerfile

```dockerfile
FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libsndfile1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt flask

COPY miko_voicekit/ ./miko_voicekit/
COPY setup.py .
COPY api_server.py .

RUN pip install --no-cache-dir -e .

EXPOSE 5000

CMD ["python", "api_server.py"]
```

#### Usage

```bash
# Build and run
docker build -f Dockerfile.api -t miko-voicekit-api:0.1.0 .
docker run -p 5000:5000 miko-voicekit-api:0.1.0

# Test API
curl -X POST -F "audio=@test.wav" http://localhost:5000/process
```

---

### Option 3: Kubernetes Deployment

#### Deployment YAML

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: miko-voicekit
  labels:
    app: miko-voicekit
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
        image: miko-voicekit-api:0.1.0
        ports:
        - containerPort: 5000
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: miko-voicekit-service
spec:
  selector:
    app: miko-voicekit
  ports:
    - protocol: TCP
      port: 80
      targetPort: 5000
  type: LoadBalancer
```

#### Deploy

```bash
kubectl apply -f deployment.yaml
kubectl get pods
kubectl get services
```

---

### Option 4: PyPI Package Distribution

#### Prepare for PyPI

```bash
# Install build tools
pip install build twine

# Build distribution
python -m build

# Check distribution
twine check dist/*

# Upload to TestPyPI (for testing)
twine upload --repository testpypi dist/*

# Upload to PyPI (production)
twine upload dist/*
```

#### Installation from PyPI

```bash
# After publishing
pip install miko-voicekit

# With optional dependencies
pip install miko-voicekit[emotion]
```

---

### Option 5: AWS Lambda (Serverless)

#### Lambda Handler

```python
import json
import boto3
import tempfile
import os
from miko_voicekit import VoiceKitPipeline

pipeline = VoiceKitPipeline()
s3 = boto3.client('s3')

def lambda_handler(event, context):
    """AWS Lambda handler for audio processing."""
    
    # Get S3 bucket and key from event
    bucket = event['bucket']
    key = event['key']
    
    # Download file from S3
    with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp:
        s3.download_file(bucket, key, tmp.name)
        tmp_path = tmp.name
    
    try:
        # Process
        result = pipeline.process(tmp_path)
        
        # Upload result to S3
        result_key = key.replace('.wav', '_result.json')
        s3.put_object(
            Bucket=bucket,
            Key=result_key,
            Body=json.dumps(result),
            ContentType='application/json'
        )
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Processing complete',
                'result_key': result_key
            })
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
```

#### Lambda Deployment Package

```bash
# Create deployment package
mkdir lambda_package
pip install -r requirements.txt -t lambda_package/
cp -r miko_voicekit lambda_package/
cp lambda_handler.py lambda_package/

cd lambda_package
zip -r ../miko-voicekit-lambda.zip .
```

---

## 📊 Production Considerations

### 1. Monitoring

```python
# Add logging
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add metrics
from prometheus_client import Counter, Histogram

processing_counter = Counter('voicekit_processed_total', 'Total files processed')
processing_duration = Histogram('voicekit_processing_seconds', 'Processing duration')

@processing_duration.time()
def process_with_metrics(audio_path):
    result = pipeline.process(audio_path)
    processing_counter.inc()
    return result
```

### 2. Caching

```python
from functools import lru_cache
import hashlib

@lru_cache(maxsize=100)
def process_cached(audio_hash):
    return pipeline.process(audio_path)
```

### 3. Rate Limiting

```python
from flask_limiter import Limiter

limiter = Limiter(app, key_func=lambda: request.remote_addr)

@app.route('/process', methods=['POST'])
@limiter.limit("10 per minute")
def process_audio():
    # ... processing code
```

### 4. Error Handling

```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
def process_with_retry(audio_path):
    return pipeline.process(audio_path)
```

---

## 🔒 Security

### 1. Input Validation

```python
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'flac'}
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def validate_file_size(file):
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)
    return size <= MAX_FILE_SIZE
```

### 2. API Authentication

```python
from functools import wraps
from flask import request

def require_api_key(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        if api_key != os.environ.get('API_KEY'):
            return jsonify({'error': 'Invalid API key'}), 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/process', methods=['POST'])
@require_api_key
def process_audio():
    # ... processing code
```

---

## 📈 Scaling

### Horizontal Scaling

```yaml
# Kubernetes HPA
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: miko-voicekit-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: miko-voicekit
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

### Load Balancing

```python
# Use Celery for distributed processing
from celery import Celery

celery = Celery('voicekit', broker='redis://localhost:6379')

@celery.task
def process_audio_task(audio_path):
    pipeline = VoiceKitPipeline()
    return pipeline.process(audio_path)
```

---

## ✅ Deployment Checklist

- [ ] Choose deployment method
- [ ] Set up monitoring and logging
- [ ] Configure error handling
- [ ] Implement caching strategy
- [ ] Set up authentication/authorization
- [ ] Configure rate limiting
- [ ] Test with production-like data
- [ ] Set up CI/CD pipeline
- [ ] Document API endpoints
- [ ] Create runbooks for operations
- [ ] Set up alerts and notifications
- [ ] Plan for disaster recovery
- [ ] Conduct security audit
- [ ] Load test the system
- [ ] Create backup strategy

---

## 🎯 Recommended Production Stack

**For Small Scale** (< 1000 requests/day):
- Docker container on single server
- Simple REST API
- File-based caching

**For Medium Scale** (1000-10000 requests/day):
- Kubernetes with 3-5 replicas
- Redis for caching
- PostgreSQL for metadata
- S3 for audio storage

**For Large Scale** (> 10000 requests/day):
- Kubernetes with auto-scaling
- Distributed caching (Redis Cluster)
- Message queue (RabbitMQ/SQS)
- CDN for static assets
- Separate processing workers

---

This deployment guide covers all major deployment scenarios for Miko VoiceKit!
