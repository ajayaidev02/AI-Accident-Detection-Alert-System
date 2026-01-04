# Project File Structure & Descriptions

## Complete Project Layout

```
AI Accident Detection & Alert System/
│
├── 📄 README.md                          ★ Main documentation & setup guide
├── 📄 QUICKSTART.md                      ★ 5-minute quick start guide
├── 📄 ML_ALGORITHMS.md                   ★ Detailed ML algorithm documentation
│
├── 📄 main.py                            ★ Application entry point
├── 📄 api_server.py                      ★ Flask REST API server
├── 📄 examples.py                        ★ Usage examples (10 different demos)
├── 📄 settings.py                        Configuration settings
│
├── requirements.txt                      Python dependencies (29 packages)
├── .env.example                          Environment variables template
│
│
├── 📁 src/                               Main source code
│   ├── __init__.py                       Package initialization
│   ├── logger.py                         Logging configuration (Rotating file logs)
│   ├── utils.py                          Utility functions & helpers
│   │   ├── ConfigLoader                  YAML configuration management
│   │   ├── FrameProcessor                Frame manipulation & visualization
│   │   ├── VelocityEstimator             Velocity calculation from optical flow
│   │   └── MotionAnalyzer                Motion pattern analysis
│   │
│   ├── video_processor.py                Video I/O & frame handling
│   │   ├── VideoProcessor                Webcam/video file capture
│   │   ├── FrameBuffer                   Circular buffer for frames
│   │   └── FrameSaver                    Save frames and videos
│   │
│   ├── vehicle_detector.py               ★ YOLOv8 vehicle detection
│   │   ├── VehicleDetector               YOLO model wrapper
│   │   ├── Detection                     Detection data structure
│   │   └── Collision detection           IoU-based collision detection
│   │
│   ├── motion_analyzer.py                ★ Optical flow & frame differencing
│   │   ├── OpticalFlowAnalyzer           
│   │   │   ├── lucas_kanade_flow()       Sparse feature tracking
│   │   │   └── farneback_flow()          Dense optical flow
│   │   ├── FrameDifferenceAnalyzer       Frame subtraction analysis
│   │   └── MotionAnalyzer                Combined motion analysis
│   │
│   ├── speed_analyzer.py                 ★ Velocity & deceleration detection
│   │   ├── SpeedAnalyzer                 Single vehicle speed analysis
│   │   └── MultiVehicleSpeedAnalyzer     Multi-vehicle interaction analysis
│   │
│   ├── ensemble_model.py                 ★ ML ensemble learning
│   │   └── EnsembleAccidentDetector      Weighted ensemble scoring
│   │       ├── calculate_yolo_score()
│   │       ├── calculate_optical_flow_score()
│   │       ├── calculate_frame_diff_score()
│   │       ├── calculate_speed_analysis_score()
│   │       └── detect_accident()         Ensemble voting
│   │
│   ├── accident_detector.py              ★ Main detection pipeline
│   │   ├── AccidentDetector              Master detection controller
│   │   ├── AccidentEvent                 Accident data structure
│   │   └── Detection pipeline            Combines all algorithms
│   │
│   ├── alert_system.py                   ★ Email & SMS alerts
│   │   └── AlertSystem
│   │       ├── send_email_alert()        SMTP email (Gmail)
│   │       ├── send_sms_alert()          Twilio SMS
│   │       └── send_accident_alert()     Comprehensive alerts
│   │
│   └── main.py                           ★ System orchestrator
│       └── AccidentDetectionSystem       Main system class
│
├── 📁 config/                            Configuration files
│   └── config.yaml                       ★ Main system configuration (60+ settings)
│       ├── video settings                Webcam/video source configuration
│       ├── yolo settings                 Model, thresholds, device
│       ├── motion settings               Optical flow & frame diff parameters
│       ├── accident settings             Detection thresholds
│       ├── alert settings                Email/SMS configuration
│       ├── ml settings                   Ensemble model weights
│       ├── logging settings              Log levels, rotation
│       └── performance settings          Buffer sizes, workers
│
├── 📁 tests/                             Unit tests
│   ├── test_detector.py                  Vehicle detection tests
│   │   ├── test_vehicle_detection()
│   │   ├── test_iou_calculation()
│   │   └── test_collision_detection()
│   └── test_alert.py                     Alert system tests
│       ├── test_alert_system_initialization()
│       ├── test_email_alert()
│       ├── test_sms_alert()
│       └── test_accident_alert()
│
├── 📁 models/                            ML model weights
│   └── (auto-downloaded)                 YOLOv8 weights downloaded on first run
│       └── yolov8m.pt                    ~100 MB YOLO model
│
├── 📁 output/                            Generated outputs
│   ├── frames/                           Accident frame snapshots
│   │   └── accident_YYYYMMDD_HHMMSS_NNN.jpg
│   ├── videos/                           Accident video clips
│   │   └── accident_YYYYMMDD_HHMMSS.mp4
│   └── accident_detection.log            System logs with rotation
│
├── 📁 .github/                           GitHub configuration
│   └── copilot-instructions.md           Copilot instructions
│
└── 📁 data/ (optional)                   Data storage
    ├── train/                            Training video samples
    └── test/                             Test video samples
```

## Key Files & Components

### ★ High Priority Files

#### 1. **README.md** (~550 lines)
- Complete project documentation
- Installation instructions
- Configuration guide
- API reference
- Troubleshooting section

#### 2. **QUICKSTART.md** (~200 lines)
- 5-minute setup guide
- Code examples
- Configuration quick reference
- Common issues & solutions

#### 3. **ML_ALGORITHMS.md** (~500 lines)
- Detailed algorithm explanations
- YOLO detection logic
- Optical flow analysis (Lucas-Kanade & Farneback)
- Frame differencing
- Speed analysis
- Ensemble learning approach
- Performance metrics

#### 4. **main.py** (~300 lines)
Main application entry point:
```python
AccidentDetectionSystem
├── video_processor: VideoProcessor
├── accident_detector: AccidentDetector
├── alert_system: AlertSystem
└── frame_buffer: FrameBuffer
```

#### 5. **api_server.py** (~250 lines)
Flask REST API with 8 endpoints:
- `/api/status` - System status
- `/api/start` - Start detection
- `/api/stop` - Stop detection
- `/api/accidents` - Get detected accidents
- `/api/config` - Get/update configuration
- `/api/test-alert` - Test alert system
- `/api/health` - Health check

#### 6. **config.yaml** (~80 lines)
System configuration with 60+ parameters organized in sections:
- Video input settings (FPS, resolution)
- YOLO configuration (model, thresholds)
- Motion detection (optical flow methods, thresholds)
- Accident detection (confidence, thresholds)
- Alert settings (email, SMS, recipients)
- ML ensemble weights
- Logging configuration
- Performance settings

### ★ Algorithm Implementation Files

#### 7. **vehicle_detector.py** (~200 lines)
YOLO v8 vehicle detection:
- Feature: Real-time vehicle localization
- Collision detection via IoU calculation
- Supports cars, buses, trucks
- Confidence-based filtering

#### 8. **motion_analyzer.py** (~250 lines)
Motion analysis with dual optical flow methods:
- Lucas-Kanade (sparse feature tracking)
- Farneback (dense optical flow)
- Frame differencing
- Motion anomaly detection

#### 9. **speed_analyzer.py** (~250 lines)
Velocity-based accident detection:
- Velocity tracking & smoothing
- Sudden deceleration detection
- Speed anomaly detection
- Multi-vehicle collision risk

#### 10. **ensemble_model.py** (~200 lines)
ML ensemble learning:
- Weighted combination of 4 algorithms
- Individual scoring functions
- Confidence calculation
- Frame buffer for sustained detection

#### 11. **accident_detector.py** (~250 lines)
Master detection pipeline:
- Orchestrates all algorithms
- Generates accident events
- Maintains event history
- Produces annotated output

#### 12. **alert_system.py** (~200 lines)
Alert notification system:
- Email alerts via SMTP (Gmail)
- SMS alerts via Twilio API
- Configurable recipients
- Test alert functionality

### Utility & Support Files

#### 13. **utils.py** (~300 lines)
Helper utilities:
- `ConfigLoader` - YAML configuration management
- `FrameProcessor` - Frame manipulation & visualization
- `VelocityEstimator` - Optical flow velocity calculation
- `MotionAnalyzer` - Motion pattern analysis

#### 14. **logger.py** (~80 lines)
Centralized logging:
- File rotation support
- Console & file handlers
- Configurable log levels
- Singleton pattern

#### 15. **video_processor.py** (~250 lines)
Video I/O handling:
- `VideoProcessor` - Webcam/video capture
- `FrameBuffer` - Circular frame buffer
- `FrameSaver` - Frame & video export

### Test & Example Files

#### 16. **tests/test_detector.py** (~70 lines)
Vehicle detection tests:
- IoU calculation tests
- Collision detection verification
- Multiple test cases

#### 17. **tests/test_alert.py** (~60 lines)
Alert system tests:
- Initialization tests
- Email/SMS test functions
- Dry-run accident alerts

#### 18. **examples.py** (~400 lines)
10 practical usage examples:
1. Basic real-time detection
2. Video file processing
3. Batch processing
4. Custom configuration
5. Alert system testing
6. Custom accident alerts
7. Statistics collection
8. Motion analysis
9. Vehicle detection
10. REST API usage

## Dependencies Summary

### Core Libraries (29 packages)
- **Vision**: OpenCV 4.8+
- **AI/ML**: PyTorch, YOLOv8, Scikit-learn, Scikit-image
- **Data**: NumPy, SciPy, Pandas
- **Visualization**: Matplotlib, Seaborn, Pillow
- **API**: Flask, Flask-CORS
- **Notifications**: Twilio
- **Config**: PyYAML
- **Utilities**: Python-dotenv, TQDM

## File Statistics

| Category | Files | Lines |
|----------|-------|-------|
| Core Application | 6 | ~1200 |
| ML Algorithms | 6 | ~1300 |
| Utilities | 3 | ~700 |
| Config | 2 | ~140 |
| Tests | 2 | ~130 |
| Documentation | 3 | ~1300 |
| Examples | 1 | ~400 |
| **Total** | **23** | **~5170** |

## Quick Navigation

| Task | File |
|------|------|
| Start system | `main.py` |
| Run API | `api_server.py` |
| See examples | `examples.py` |
| Configure | `config/config.yaml` |
| Read docs | `README.md` |
| Quick start | `QUICKSTART.md` |
| Algorithms | `ML_ALGORITHMS.md` |
| Vehicle detection | `src/vehicle_detector.py` |
| Motion analysis | `src/motion_analyzer.py` |
| Speed analysis | `src/speed_analyzer.py` |
| Ensemble ML | `src/ensemble_model.py` |
| Alerts | `src/alert_system.py` |
| Tests | `tests/` |

---

**Last Updated**: January 4, 2026
**Total Project Size**: ~250-300 MB (including YOLO model weights)
