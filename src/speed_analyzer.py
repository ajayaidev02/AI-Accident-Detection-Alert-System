"""
Speed analyzer module for velocity-based accident detection.
"""

import numpy as np
from typing import List, Tuple, Dict, Optional
from collections import deque
from src.logger import get_logger
from src.utils import ConfigLoader

logger = get_logger()


class SpeedAnalyzer:
    """Analyze vehicle speeds for accident detection."""
    
    def __init__(self, window_size: int = 10):
        """
        Initialize speed analyzer.
        
        Args:
            window_size: Number of frames for velocity history
        """
        self.window_size = window_size
        self.velocity_history = deque(maxlen=window_size)
        self.speed_anomaly_threshold = ConfigLoader.get("accident.motion_anomaly_threshold", 0.65)
    
    def add_velocity(self, velocity: float):
        """Add velocity reading."""
        self.velocity_history.append(velocity)
    
    def get_average_velocity(self) -> float:
        """Get average velocity."""
        if len(self.velocity_history) == 0:
            return 0.0
        return np.mean(list(self.velocity_history))
    
    def get_velocity_change_rate(self) -> float:
        """Get rate of velocity change."""
        if len(self.velocity_history) < 2:
            return 0.0
        
        velocities = list(self.velocity_history)
        recent = velocities[-1]
        previous = velocities[-2] if len(velocities) >= 2 else recent
        
        if previous == 0:
            return 0.0
        
        return (recent - previous) / abs(previous)
    
    def detect_sudden_deceleration(self, threshold: float = -0.6) -> bool:
        """
        Detect sudden deceleration (sudden braking).
        
        Args:
            threshold: Velocity change threshold (negative values indicate braking)
            
        Returns:
            True if sudden deceleration detected
        """
        change_rate = self.get_velocity_change_rate()
        return change_rate < threshold
    
    def detect_speed_anomaly(self) -> Tuple[bool, float]:
        """
        Detect speed anomalies.
        
        Returns:
            Tuple of (is_anomaly, anomaly_score)
        """
        if len(self.velocity_history) < 3:
            return False, 0.0
        
        velocities = list(self.velocity_history)
        
        # Calculate standard deviation
        std_dev = np.std(velocities)
        mean_vel = np.mean(velocities)
        
        # Recent velocity
        recent = velocities[-1]
        
        # Z-score
        if std_dev == 0:
            z_score = 0
        else:
            z_score = abs((recent - mean_vel) / std_dev)
        
        # Anomaly detected if Z-score > 2 (2 standard deviations)
        is_anomaly = z_score > 2.0
        
        # Normalize score to 0-1
        anomaly_score = min(z_score / 3.0, 1.0)
        
        return is_anomaly, anomaly_score
    
    def detect_velocity_drop(self, drop_threshold: float = 0.6) -> Tuple[bool, float]:
        """
        Detect significant velocity drop (potential accident indicator).
        
        Args:
            drop_threshold: Threshold for velocity drop (0-1)
            
        Returns:
            Tuple of (is_drop, drop_score)
        """
        if len(self.velocity_history) < 2:
            return False, 0.0
        
        velocities = list(self.velocity_history)
        prev_velocity = velocities[-2]
        current_velocity = velocities[-1]
        
        if prev_velocity == 0:
            return False, 0.0
        
        velocity_drop = (prev_velocity - current_velocity) / prev_velocity
        
        is_drop = velocity_drop > drop_threshold
        
        return is_drop, min(velocity_drop, 1.0)
    
    def analyze_speed_pattern(self) -> Dict:
        """
        Comprehensive speed analysis.
        
        Returns:
            Dictionary with speed analysis results
        """
        avg_velocity = self.get_average_velocity()
        change_rate = self.get_velocity_change_rate()
        
        is_decel, _ = self.detect_sudden_deceleration()
        is_anomaly, anomaly_score = self.detect_speed_anomaly()
        is_drop, drop_score = self.detect_velocity_drop()
        
        # Overall risk score
        risk_score = 0.0
        
        if is_decel:
            risk_score += 0.3
        
        if is_anomaly:
            risk_score += anomaly_score * 0.4
        
        if is_drop:
            risk_score += drop_score * 0.3
        
        risk_score = min(risk_score, 1.0)
        
        return {
            "average_velocity": avg_velocity,
            "velocity_change_rate": change_rate,
            "sudden_deceleration": is_decel,
            "speed_anomaly": is_anomaly,
            "anomaly_score": anomaly_score,
            "velocity_drop": is_drop,
            "drop_score": drop_score,
            "risk_score": risk_score
        }
    
    def reset(self):
        """Reset analyzer state."""
        self.velocity_history.clear()


class MultiVehicleSpeedAnalyzer:
    """Analyze speeds of multiple vehicles."""
    
    def __init__(self):
        """Initialize multi-vehicle speed analyzer."""
        self.vehicle_speeds = {}  # vehicle_id -> SpeedAnalyzer
        self.interaction_scores = {}  # (id1, id2) -> score
    
    def update_vehicle_speed(self, vehicle_id: int, velocity: float):
        """Update speed for a vehicle."""
        if vehicle_id not in self.vehicle_speeds:
            self.vehicle_speeds[vehicle_id] = SpeedAnalyzer()
        
        self.vehicle_speeds[vehicle_id].add_velocity(velocity)
    
    def analyze_vehicle_interaction(self, vehicle_id1: int, vehicle_id2: int,
                                   distance: float) -> float:
        """
        Analyze interaction between two vehicles.
        
        Args:
            vehicle_id1: First vehicle ID
            vehicle_id2: Second vehicle ID
            distance: Distance between vehicles
            
        Returns:
            Collision risk score (0-1)
        """
        if vehicle_id1 not in self.vehicle_speeds or vehicle_id2 not in self.vehicle_speeds:
            return 0.0
        
        analyzer1 = self.vehicle_speeds[vehicle_id1]
        analyzer2 = self.vehicle_speeds[vehicle_id2]
        
        vel1 = analyzer1.get_average_velocity()
        vel2 = analyzer2.get_average_velocity()
        
        # Relative velocity (closing speed)
        relative_velocity = abs(vel1 - vel2)
        
        # Risk increases with closing speed and decreases with distance
        if distance > 0:
            risk_score = min((relative_velocity / 100.0) * (100.0 / distance), 1.0)
        else:
            risk_score = 1.0
        
        # Check for sudden deceleration
        if analyzer1.detect_sudden_deceleration() or analyzer2.detect_sudden_deceleration():
            risk_score += 0.2
        
        return min(risk_score, 1.0)
    
    def get_all_risk_scores(self) -> Dict[Tuple[int, int], float]:
        """Get risk scores for all vehicle pairs."""
        return self.interaction_scores.copy()
    
    def reset(self):
        """Reset analyzer state."""
        self.vehicle_speeds.clear()
        self.interaction_scores.clear()
