# Deployment & Installation Guide

## System Requirements

### Minimum Requirements
- **OS**: Windows 10+, Linux (Ubuntu 18.04+), macOS 10.14+
- **CPU**: Intel i5 or equivalent (6+ cores recommended)
- **RAM**: 8 GB minimum, 16 GB recommended
- **Storage**: 10 GB free (for models and outputs)
- **Python**: 3.9 - 3.11

### Recommended Specifications
- **CPU**: Intel i7/i9 or AMD Ryzen 7/9
- **GPU**: NVIDIA CUDA-capable (RTX 3060 or better)
- **RAM**: 16-32 GB
- **Storage**: 50+ GB SSD
- **Network**: Stable internet for Twilio/Email

## Installation Methods

### Method 1: Local Development (Recommended for Testing)

#### Step 1: Clone Repository
```bash
git clone https://github.com/yourusername/accident-detection.git
cd accident-detection
```

#### Step 2: Create Virtual Environment
```bash
# Using Python venv
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/macOS)
source venv/bin/activate
```

#### Step 3: Install Dependencies
```bash
pip install -r requirements.txt

# Verify CUDA (optional, for GPU)
python -c "import torch; print(torch.cuda.is_available())"
```

#### Step 4: Configure Environment
```bash
cp .env.example .env
# Edit .env with your credentials
nano .env  # or use your text editor
```

#### Step 5: Test Installation
```bash
python -c "from src.main import AccidentDetectionSystem; print('✓ Installation successful')"

# Run quick test
python tests/test_detector.py
```

### Method 2: Docker Deployment (Recommended for Production)

#### Dockerfile
```dockerfile
FROM python:3.10-slim-bullseye

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libsm6 libxext6 libxrender-dev \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Create output directories
RUN mkdir -p output/frames output/videos

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import sys; from src.main import AccidentDetectionSystem; sys.exit(0)" || exit 1

# Run API server
CMD ["python", "api_server.py"]
```

#### Build & Run Docker
```bash
# Build image
docker build -t accident-detection:latest .

# Run container
docker run -d \
    --name accident-detection \
    -p 5000:5000 \
    -v $(pwd)/output:/app/output \
    -v $(pwd)/.env:/app/.env \
    --gpus all \
    accident-detection:latest

# Check logs
docker logs -f accident-detection

# Stop container
docker stop accident-detection
```

### Method 3: Cloud Deployment (AWS/GCP/Azure)

#### AWS Lambda + ECS
```yaml
# CloudFormation template
AWSTemplateFormatVersion: '2010-09-09'

Resources:
  AccidentDetectionTask:
    Type: AWS::ECS::TaskDefinition
    Properties:
      Family: accident-detection
      Memory: '8192'
      Cpu: '4096'
      RequiresCompatibilities:
        - FARGATE
      NetworkMode: awsvpc
      ContainerDefinitions:
        - Name: accident-detection
          Image: your-registry/accident-detection:latest
          PortMappings:
            - ContainerPort: 5000
              HostPort: 5000
              Protocol: tcp
          Environment:
            - Name: TWILIO_ACCOUNT_SID
              Value: !Sub '{{resolve:secretsmanager:accident-detection:SecretString:TWILIO_ACCOUNT_SID}}'
```

#### Google Cloud Run
```bash
# Deploy to Cloud Run
gcloud run deploy accident-detection \
    --source . \
    --platform managed \
    --region us-central1 \
    --memory 8Gi \
    --cpu 4 \
    --set-env-vars TWILIO_ACCOUNT_SID=xxx,TWILIO_AUTH_TOKEN=xxx \
    --allow-unauthenticated
```

### Method 4: Conda Installation

```bash
# Create conda environment
conda create -n accident-detection python=3.10

# Activate environment
conda activate accident-detection

# Install dependencies
conda install -c pytorch pytorch torchvision torchaudio pytorch-cuda=11.8
pip install -r requirements.txt
```

## Configuration

### Environment Variables (.env)

```bash
# Twilio Configuration
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1234567890

# Email Configuration
EMAIL_SENDER=your-email@gmail.com
EMAIL_PASSWORD=your_app_password

# Recipients
EMAIL_RECIPIENTS=recipient1@gmail.com,recipient2@gmail.com
SMS_RECIPIENTS=+1234567890,+9876543210

# System
VIDEO_SOURCE=0
DISPLAY_FRAMES=true
SAVE_VIDEO=true
```

### Configuration File (config.yaml)

Key configurations:

```yaml
# Performance tuning
video:
  skip_frames: 1  # Process every frame
  frame_width: 1280
  frame_height: 720

# Detection sensitivity
accident:
  collision_confidence: 0.7
  consecutive_frames: 3

# Ensemble weights
ml:
  ensemble_weights:
    yolo: 0.4
    optical_flow: 0.3
    frame_diff: 0.2
    speed_analysis: 0.1
```

## Running the System

### Command Line

```bash
# Basic usage
python main.py

# With specific video
python main.py --video /path/to/video.mp4

# With configuration file
python main.py --config config/custom.yaml
```

### API Server

```bash
# Start API
python api_server.py

# Server runs on http://localhost:5000
# API endpoints:
#   GET  /api/status
#   POST /api/start
#   POST /api/stop
#   GET  /api/accidents
#   POST /api/test-alert
```

### Docker

```bash
# Start in background
docker run -d \
    --name accident-detection \
    -p 5000:5000 \
    -v $(pwd)/output:/app/output \
    accident-detection:latest

# Access logs
docker logs accident-detection

# Stop system
docker stop accident-detection
```

## Systemd Service (Linux)

Create `/etc/systemd/system/accident-detection.service`:

```ini
[Unit]
Description=AI Accident Detection System
After=network.target

[Service]
Type=simple
User=accident
WorkingDirectory=/home/accident/accident-detection
EnvironmentFile=/home/accident/accident-detection/.env
ExecStart=/home/accident/accident-detection/venv/bin/python api_server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable accident-detection
sudo systemctl start accident-detection
sudo systemctl status accident-detection
```

## Monitoring & Logging

### Log Rotation

Logs automatically rotate at 10MB with 5 backups:

```
output/
├── accident_detection.log       (current)
├── accident_detection.log.1     (rotated)
├── accident_detection.log.2
└── ...
```

### Monitoring Health

```bash
# Check system status
curl http://localhost:5000/api/status

# View logs
tail -f output/accident_detection.log

# Monitor performance
docker stats accident-detection  # if using Docker
```

### Alerting

Set up monitoring for:
- Detection accuracy
- Processing latency (target: <100ms/frame)
- System memory usage
- API response times

## Performance Optimization

### For Speed

```yaml
video:
  skip_frames: 2
  frame_width: 640
  frame_height: 480

yolo:
  model: "yolov8n.pt"  # Nano model
  device: "cpu"

ml:
  ensemble_weights:
    yolo: 0.5
    optical_flow: 0.2
    frame_diff: 0.2
    speed_analysis: 0.1
```

### For Accuracy

```yaml
video:
  skip_frames: 0  # Process all frames
  frame_width: 1920
  frame_height: 1080

yolo:
  model: "yolov8x.pt"  # XLarge model
  confidence_threshold: 0.6
  device: "cuda"

accident:
  collision_confidence: 0.75
  consecutive_frames: 5
```

## Troubleshooting Deployment

### CUDA Not Available
```bash
# Check CUDA
python -c "import torch; print(torch.cuda.is_available())"

# Install CUDA drivers
# https://developer.nvidia.com/cuda-downloads

# Or use CPU
# Set in config.yaml: yolo.device: "cpu"
```

### Memory Issues
```bash
# Reduce frame buffer size
# Reduce frame resolution
# Skip more frames
# Use smaller YOLO model
```

### Slow Performance
```bash
# Increase skip_frames
# Use nano/small YOLO model
# Enable GPU (CUDA)
# Reduce frame resolution
```

## Backup & Recovery

### Backup Configuration
```bash
# Backup important files
tar -czf accident-detection-backup.tar.gz \
    config/ \
    .env \
    output/
```

### Restore
```bash
tar -xzf accident-detection-backup.tar.gz
```

## Security Considerations

1. **Environment Variables**: Keep `.env` secret
2. **API Authentication**: Add authentication if exposed
3. **HTTPS**: Use HTTPS in production
4. **Credentials**: Rotate Twilio/Email credentials regularly
5. **Access Control**: Restrict API access by IP/authentication

## Maintenance Schedule

### Daily
- Monitor logs for errors
- Check system status

### Weekly
- Review accident detections
- Verify alert system
- Check disk space

### Monthly
- Update dependencies: `pip install -r requirements.txt --upgrade`
- Review and tune thresholds based on false positives
- Backup configuration

### Quarterly
- Test disaster recovery
- Update YOLO model if new version available
- Performance analysis and optimization

## Support & Updates

- **GitHub Issues**: Report bugs and request features
- **Documentation**: See README.md and ML_ALGORITHMS.md
- **Community**: Join discussions in GitHub Discussions

---

**For questions or issues, please refer to the README.md file or contact support.**
