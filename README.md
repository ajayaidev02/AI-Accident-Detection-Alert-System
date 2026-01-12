# AI Accident Detection & Alert System

End-to-end scaffold for a real-time, multi-modal accident detection and alerting pipeline. The edge node combines vision (YOLO + DeepSORT + optical flow), temporal reasoning, simple sensor fusion, severity estimation, and alert dispatching.

## What’s Here
- Edge pipeline entry: [src/edge/pipeline.py](src/edge/pipeline.py)
- Config template: [config/edge.yaml](config/edge.yaml)
- Detector stub: [src/edge/models/detector.py](src/edge/models/detector.py)
- Tracker stub: [src/edge/models/tracker.py](src/edge/models/tracker.py)
- Optical flow: [src/edge/models/flow.py](src/edge/models/flow.py)
- Temporal model placeholder: [src/edge/models/temporal.py](src/edge/models/temporal.py)
- Sensor fusion stub: [src/edge/fusion/ekf.py](src/edge/fusion/ekf.py)
- Alerting webhook: [src/edge/alerting/notifier.py](src/edge/alerting/notifier.py)
- RTSP frame helper: [src/edge/utils/video.py](src/edge/utils/video.py)

## Quickstart
1) Create env and install deps:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2) Edit [config/edge.yaml](config/edge.yaml) with your RTSP/HLS stream and alert webhook.
3) Run the edge loop (CPU-friendly placeholders by default):
   ```bash
   python -m src.edge.pipeline
   ```

## How It Works (scaffold)
- YOLO detector runs per frame and feeds DeepSORT-like tracker; optical flow estimates motion energy.
- EKF-like fusion stub scores IMU/GPS/speed packets (replace with real sensor ingest).
- Temporal model maintains a short window to smooth probabilities and infer an accident likelihood.
- Alerting publishes confirmed events to a webhook; extend for SMS/email/REST integrations.

## Extending
- Swap detector weights or export to TensorRT/ONNX for Jetson/edge.
- Replace DeepSortTracker with a real DeepSORT/OC-SORT implementation and add ReID embeddings.
- Plug in RAFT or CUDA optical flow; feed Δv and roll from real IMU/GPS streams.
- Train a CNN-LSTM/3D CNN clip classifier and severity regressor; call them from `TemporalModel`.
- Harden alerting with retries, signature headers, and provider SDKs (Twilio/SES/voice).

## Notes
- Current code is a runnable skeleton with safe defaults; it favors clarity over accuracy.
- Add unit tests once concrete models and integrations are chosen (e.g., pytest with synthetic frames).
