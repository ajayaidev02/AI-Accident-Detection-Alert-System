# AI Accident Detection & Alert System - Quick Start Guide

## 🚀 5-Minute Setup

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Set Up Environment
```bash
cp .env.example .env
# Edit .env with your settings (optional for basic testing)
```

### Step 3: Configure System (Optional)
Edit `config/config.yaml` for your needs. Default settings work for webcam input.

### Step 4: Run the System

**Option A: Webcam Input**
```bash
python main.py
```

**Option B: Video File**
```python
from src.main import main
main(video_source="path/to/video.mp4", display=True)
```

**Option C: API Server**
```bash
python api_server.py
# Then in another terminal:
# curl http://localhost:5000/api/status
# curl -X POST http://localhost:5000/api/start
```

## 📊 Sample Output

When running the system, you'll see:

```
INFO - AI ACCIDENT DETECTION & ALERT SYSTEM
INFO - System initialization complete
INFO - Processed 100 frames @ 18.5 FPS
INFO - ACCIDENT DETECTED! Event: ...
INFO - Sending accident alert...
```

## 🎯 Usage Examples

### Example 1: Basic Real-time Detection
```python
from src.main import AccidentDetectionSystem

system = AccidentDetectionSystem(video_source=0)  # Webcam
system.run(display=True, save_video=True)

# Get statistics
stats = system.get_statistics()
print(f"Processed {stats['total_frames']} frames")
print(f"Detected {stats['accident_events']} accidents")
```

### Example 2: Batch Processing
```python
from src.main import AccidentDetectionSystem

videos = ["video1.mp4", "video2.mp4", "video3.mp4"]

for video_path in videos:
    print(f"Processing {video_path}...")
    system = AccidentDetectionSystem(video_source=video_path)
    system.run(display=False, save_video=True)
    
    accidents = system.accident_detector.get_accident_events()
    print(f"Found {len(accidents)} accidents")
```

### Example 3: Custom Configuration
```python
from src.main import AccidentDetectionSystem
from src.utils import ConfigLoader

# Load and modify config
config = ConfigLoader.load_config()
config['accident']['collision_confidence'] = 0.8  # Stricter detection

# Run with modified config
system = AccidentDetectionSystem()
system.run()
```

### Example 4: Alert System Testing
```python
from src.alert_system import AlertSystem

alert_system = AlertSystem()

# Send test alert
alert_system.send_test_alert()

# Send custom alert
alert_system.send_email_alert(
    subject="Test Accident Alert",
    message="This is a test accident detection alert"
)

alert_system.send_sms_alert("Test SMS from accident detection system")
```

### Example 5: API Usage
```python
import requests

API_URL = "http://localhost:5000"

# Start detection
response = requests.post(f"{API_URL}/api/start", json={
    "video_source": 0,
    "display": False,
    "save_video": True
})

# Check status
response = requests.get(f"{API_URL}/api/status")
print(response.json())

# Get detected accidents
response = requests.get(f"{API_URL}/api/accidents")
accidents = response.json()["accidents"]
print(f"Detected {len(accidents)} accidents")

# Stop detection
requests.post(f"{API_URL}/api/stop")
```

## ⚙️ Configuration Quick Reference

### Sensitivity (Thresholds)
- **High Sensitivity** (More Alerts):
  - `collision_confidence: 0.6`
  - `consecutive_frames: 2`
  
- **Normal Sensitivity**:
  - `collision_confidence: 0.7`
  - `consecutive_frames: 3`
  
- **Low Sensitivity** (Fewer Alerts):
  - `collision_confidence: 0.8`
  - `consecutive_frames: 5`

### Performance (Speed)
- **High Speed** (Lower Accuracy):
  - `skip_frames: 3`
  - `yolo: yolov8n.pt` (nano model)
  - `frame_width: 640`
  
- **Balanced**:
  - `skip_frames: 1`
  - `yolo: yolov8m.pt` (medium model)
  - `frame_width: 1280`
  
- **High Accuracy** (Slower):
  - `skip_frames: 0` (process all frames)
  - `yolo: yolov8l.pt` (large model)
  - `frame_width: 1920`

## 🧪 Testing

### Test Vehicle Detection
```python
from src.vehicle_detector import VehicleDetector
import cv2
import numpy as np

detector = VehicleDetector()
frame = cv2.imread("sample_image.jpg")
detections = detector.detect(frame)

for det in detections:
    print(f"Detected {det.class_name} with confidence {det.confidence:.2f}")
```

### Test Motion Analysis
```python
from src.motion_analyzer import MotionAnalyzer
import cv2

analyzer = MotionAnalyzer()

cap = cv2.VideoCapture("sample_video.mp4")
while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    motion_data = analyzer.analyze_frame(frame)
    print(f"Motion magnitude: {motion_data['optical_flow_magnitude']:.2f}")
    print(f"Velocity: {motion_data['velocity']:.2f}")
```

### Test Alert System
```bash
python -c "from src.alert_system import AlertSystem; AlertSystem().send_test_alert()"
```

## 🐛 Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'torch'` | Run `pip install -r requirements.txt` |
| `CUDA out of memory` | Set `device: cpu` in config.yaml |
| `Webcam not found` | Check camera permissions or use video file |
| `Alerts not sending` | Verify credentials in .env and test with `send_test_alert()` |
| `Low FPS` | Increase `skip_frames` or use smaller YOLO model |
| `Too many false positives` | Increase `collision_confidence` threshold |

## 📁 Output Files

The system generates:

```
output/
├── frames/                          # Accident frame snapshots
│   ├── accident_2024-01-04_14-30-45_001.jpg
│   └── accident_2024-01-04_14-30-45_002.jpg
├── videos/                          # Accident video clips
│   └── accident_2024-01-04_14-30-45.mp4
└── accident_detection.log           # System logs
```

## 🔗 API Quick Reference

```bash
# Health check
curl http://localhost:5000/api/health

# Get status
curl http://localhost:5000/api/status

# Start detection
curl -X POST http://localhost:5000/api/start \
  -H "Content-Type: application/json" \
  -d '{"video_source": 0, "display": false}'

# Get accidents
curl http://localhost:5000/api/accidents

# Test alert
curl -X POST http://localhost:5000/api/test-alert

# Stop detection
curl -X POST http://localhost:5000/api/stop
```

## 📝 Next Steps

1. **Configure Alerts**: Set up email and SMS in `.env`
2. **Test with Real Video**: Use your own traffic video
3. **Tune Thresholds**: Adjust sensitivity in `config.yaml`
4. **Deploy**: Set up on a server or edge device
5. **Monitor**: Check logs in `output/accident_detection.log`

## 🆘 Need Help?

Check the main [README.md](README.md) for detailed documentation.

---

**Happy accident detection! Stay safe! 🚗✨**
