import time
from pathlib import Path
from typing import Dict, Any
import numpy as np

from .config import load_config, PipelineConfig
from .models.detector import YoloDetector
from .models.tracker import DeepSortTracker
from .models.flow import FlowEstimator
from .models.temporal import TemporalModel
from .fusion.ekf import EKFSensorFusion, SensorPacket
from .alerting.notifier import Notifier
from .utils.video import stream_frames


class AccidentDetectionSystem:
    def __init__(self, cfg: PipelineConfig):
        self.cfg = cfg
        self.detector = YoloDetector(cfg.model.detector_path, cfg.model.confidence_threshold, cfg.model.iou_threshold)
        self.tracker = DeepSortTracker()
        self.flow = FlowEstimator()
        self.temporal = TemporalModel()
        self.fusion = EKFSensorFusion(
            cfg.fusion.accel_threshold_g,
            cfg.fusion.roll_threshold_deg,
            cfg.fusion.stop_duration_s,
        )
        self.notifier = Notifier(cfg.alert.webhook_url, cfg.alert.recipients)

    def process_frame(self, frame: np.ndarray) -> Dict[str, Any]:
        detections = self.detector.detect(frame)
        tracks = self.tracker.update(detections)
        motion_energy = self.flow.compute_energy(frame)
        packet = SensorPacket(accel_g=2.6, roll_deg=10.0, speed_mps=5.0, gps_fix=(0.0, 0.0))
        sensor_score = self.fusion.update(packet)
        self.temporal.add_observation(motion_energy, sensor_score)
        prob = self.temporal.accident_probability()
        severity = self._estimate_severity(prob, sensor_score)
        return {
            "probability": prob,
            "severity": severity,
            "tracks": len(tracks),
            "motion_energy": motion_energy,
            "sensor_score": sensor_score,
            "gps": packet.gps_fix,
        }

    def _estimate_severity(self, prob: float, sensor_score: float) -> str:
        combined = prob + 0.3 * sensor_score
        if combined > 1.8:
            return "fatal"
        if combined > 1.2:
            return "major"
        return "minor"

    def run(self) -> None:
        for frame in stream_frames(self.cfg.stream_uri):
            result = self.process_frame(frame)
            if result["probability"] > 0.8 and result["sensor_score"] > 0.8:
                payload = {
                    "severity": result["severity"],
                    "probability": result["probability"],
                    "gps": result["gps"],
                    "timestamp": time.time(),
                }
                self.notifier.send_alert(payload)
            time.sleep(1.0 / max(self.cfg.sample_rate, 1))


def main():
    cfg_path = Path(__file__).resolve().parents[2] / "config" / "edge.yaml"
    cfg = load_config(cfg_path)
    system = AccidentDetectionSystem(cfg)
    system.run()


if __name__ == "__main__":
    main()
