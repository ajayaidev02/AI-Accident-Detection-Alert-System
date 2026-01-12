from dataclasses import dataclass
from typing import Optional
import numpy as np


@dataclass
class SensorPacket:
    accel_g: float
    roll_deg: float
    speed_mps: float
    gps_fix: Optional[tuple] = None


class EKFSensorFusion:
    def __init__(self, accel_threshold_g: float, roll_threshold_deg: float, stop_duration_s: float):
        self.accel_threshold_g = accel_threshold_g
        self.roll_threshold_deg = roll_threshold_deg
        self.stop_duration_s = stop_duration_s
        self.stop_counter = 0

    def update(self, packet: SensorPacket) -> float:
        accel_score = packet.accel_g / max(self.accel_threshold_g, 1e-3)
        roll_score = packet.roll_deg / max(self.roll_threshold_deg, 1e-3)
        stop = packet.speed_mps < 0.2
        self.stop_counter = self.stop_counter + 1 if stop else 0
        stop_score = self.stop_counter * 0.05 / max(self.stop_duration_s, 1e-3)
        score = accel_score * 0.5 + roll_score * 0.3 + stop_score * 0.2
        return float(np.clip(score, 0.0, 3.0))
