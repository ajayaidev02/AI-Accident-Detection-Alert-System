from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional
import yaml


@dataclass
class ModelConfig:
    detector_path: str = "weights/yolov8n.pt"
    tracker_model: Optional[str] = None
    flow_model: Optional[str] = None
    temporal_model: Optional[str] = None
    confidence_threshold: float = 0.35
    iou_threshold: float = 0.45


@dataclass
class FusionConfig:
    imu_topic: str = "imu"
    gps_topic: str = "gps"
    speed_topic: str = "speed"
    accel_threshold_g: float = 2.5
    roll_threshold_deg: float = 35.0
    stop_duration_s: float = 1.2


@dataclass
class AlertConfig:
    webhook_url: Optional[str] = None
    sms_api_key: Optional[str] = None
    email_smtp: Optional[str] = None
    recipients: List[str] = None
    min_severity: str = "minor"


@dataclass
class PipelineConfig:
    stream_uri: str
    sample_rate: int = 1
    pre_event_seconds: float = 2.0
    post_event_seconds: float = 2.0
    model: ModelConfig = ModelConfig()
    fusion: FusionConfig = FusionConfig()
    alert: AlertConfig = AlertConfig(recipients=[])


def load_config(path: Path) -> PipelineConfig:
    data = yaml.safe_load(path.read_text())
    model = ModelConfig(**data.get("model", {}))
    fusion = FusionConfig(**data.get("fusion", {}))
    alert = AlertConfig(**data.get("alert", {}))
    return PipelineConfig(
        stream_uri=data["stream_uri"],
        sample_rate=data.get("sample_rate", 1),
        pre_event_seconds=data.get("pre_event_seconds", 2.0),
        post_event_seconds=data.get("post_event_seconds", 2.0),
        model=model,
        fusion=fusion,
        alert=alert,
    )
