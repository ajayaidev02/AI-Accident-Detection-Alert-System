"""
Ensemble model combining multiple ML algorithms for accident detection.
"""

import numpy as np
from typing import Dict, List
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from src.logger import get_logger
from src.utils import ConfigLoader

logger = get_logger()


class EnsembleAccidentDetector:
    """Ensemble model for accident detection."""
    
    def __init__(self):
        """Initialize ensemble model."""
        config = ConfigLoader.load_config()
        ml_config = config.get("ml", {})
        accident_config = config.get("accident", {})
        
        self.use_ensemble = ml_config.get("use_ensemble", True)
        self.ensemble_weights = ml_config.get("ensemble_weights", {
            "yolo": 0.4,
            "optical_flow": 0.3,
            "frame_diff": 0.2,
            "speed_analysis": 0.1
        })
        
        self.collision_confidence = accident_config.get("collision_confidence", 0.7)
        self.speed_drop_threshold = accident_config.get("speed_drop_threshold", 0.6)
        self.motion_anomaly_threshold = accident_config.get("motion_anomaly_threshold", 0.65)
        self.consecutive_frames = accident_config.get("consecutive_frames", 3)
        
        # ML classifiers
        self.scaler = StandardScaler()
        self.rf_classifier = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42
        )
        
        self.frame_buffer = []
        self.accident_frame_counter = 0
        self.is_trained = False
        
        logger.info("Ensemble Accident Detector initialized")
    
    def extract_features(self, detection_data: Dict) -> np.ndarray:
        """
        Extract features from detection data.
        
        Args:
            detection_data: Dictionary with detection information
            
        Returns:
            Feature vector
        """
        features = [
            detection_data.get("collision_iou", 0.0),
            detection_data.get("optical_flow_magnitude", 0.0),
            detection_data.get("velocity", 0.0),
            detection_data.get("frame_diff_score", 0.0),
            detection_data.get("velocity_change", 0.0),
            detection_data.get("num_vehicles", 0),
            detection_data.get("motion_anomaly_score", 0.0),
            detection_data.get("bounding_box_change", 0.0)
        ]
        
        return np.array(features)
    
    def calculate_yolo_score(self, collision_data: Dict) -> float:
        """Calculate YOLO-based accident score."""
        if not collision_data.get("has_collision", False):
            return 0.0
        
        max_iou = collision_data.get("collision_iou", 0.0)
        collision_count = collision_data.get("collision_count", 0)
        
        score = min(max_iou * 1.5, 1.0)  # IoU contribution
        score += min(collision_count * 0.1, 0.3)  # Multiple collisions
        
        return min(score, 1.0)
    
    def calculate_optical_flow_score(self, motion_data: Dict) -> float:
        """Calculate optical flow-based accident score."""
        optical_flow_mag = motion_data.get("optical_flow_magnitude", 0.0)
        velocity = motion_data.get("velocity", 0.0)
        
        # High motion magnitude can indicate collision
        flow_score = min(optical_flow_mag / 50.0, 1.0)
        
        # Rapid velocity changes indicate sudden impact
        velocity_change = motion_data.get("velocity_change", 0.0)
        if velocity_change > 0.5:  # 50% velocity increase
            flow_score += 0.3
        
        return min(flow_score, 1.0)
    
    def calculate_frame_diff_score(self, motion_data: Dict) -> float:
        """Calculate frame differencing-based accident score."""
        frame_diff = motion_data.get("frame_diff_score", 0.0)
        sudden_motion = motion_data.get("sudden_motion", False)
        
        score = frame_diff  # Direct use of frame difference
        
        if sudden_motion:
            score += 0.3
        
        return min(score, 1.0)
    
    def calculate_speed_analysis_score(self, motion_data: Dict) -> float:
        """Calculate speed analysis-based accident score."""
        velocity_change = motion_data.get("velocity_change", 0.0)
        velocity = motion_data.get("velocity", 0.0)
        
        # Negative velocity change indicates sudden braking
        if velocity_change < -self.speed_drop_threshold:
            return 0.8
        
        # Very low velocity after high velocity indicates impact
        if 0 < velocity < 2.0:
            return 0.6
        
        return 0.0
    
    def detect_accident(self, detection_data: Dict) -> Dict:
        """
        Detect accident using ensemble approach.
        
        Args:
            detection_data: Dictionary with all detection information
            
        Returns:
            Dictionary with accident detection results
        """
        # Calculate individual scores
        yolo_score = self.calculate_yolo_score(detection_data)
        optical_flow_score = self.calculate_optical_flow_score(detection_data)
        frame_diff_score = self.calculate_frame_diff_score(detection_data)
        speed_analysis_score = self.calculate_speed_analysis_score(detection_data)
        
        # Weighted ensemble score
        ensemble_score = (
            self.ensemble_weights.get("yolo", 0.4) * yolo_score +
            self.ensemble_weights.get("optical_flow", 0.3) * optical_flow_score +
            self.ensemble_weights.get("frame_diff", 0.2) * frame_diff_score +
            self.ensemble_weights.get("speed_analysis", 0.1) * speed_analysis_score
        )
        
        # Add frame to buffer
        self.frame_buffer.append({
            "ensemble_score": ensemble_score,
            "yolo_score": yolo_score,
            "optical_flow_score": optical_flow_score,
            "frame_diff_score": frame_diff_score,
            "speed_analysis_score": speed_analysis_score
        })
        
        # Keep only recent frames
        if len(self.frame_buffer) > 30:
            self.frame_buffer.pop(0)
        
        # Check for sustained accident confidence
        is_accident = False
        if len(self.frame_buffer) >= self.consecutive_frames:
            recent_scores = [f["ensemble_score"] for f in self.frame_buffer[-self.consecutive_frames:]]
            avg_score = np.mean(recent_scores)
            
            if avg_score > self.collision_confidence:
                is_accident = True
                self.accident_frame_counter += 1
            else:
                self.accident_frame_counter = 0
        
        return {
            "is_accident": is_accident,
            "ensemble_score": ensemble_score,
            "yolo_score": yolo_score,
            "optical_flow_score": optical_flow_score,
            "frame_diff_score": frame_diff_score,
            "speed_analysis_score": speed_analysis_score,
            "confidence": float(np.mean([f["ensemble_score"] for f in self.frame_buffer[-5:]]))
            if len(self.frame_buffer) >= 5 else ensemble_score
        }
    
    def reset(self):
        """Reset detector state."""
        self.frame_buffer.clear()
        self.accident_frame_counter = 0
