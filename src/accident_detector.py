"""
Main accident detection module combining all algorithms.
"""

import cv2
import numpy as np
from typing import Dict, Tuple, List, Optional
from dataclasses import dataclass
from datetime import datetime
from src.logger import get_logger
from src.utils import ConfigLoader
from src.vehicle_detector import VehicleDetector
from src.motion_analyzer import MotionAnalyzer
from src.ensemble_model import EnsembleAccidentDetector

logger = get_logger()


@dataclass
class AccidentEvent:
    """Accident event data."""
    timestamp: datetime
    frame_index: int
    ensemble_score: float
    yolo_score: float
    optical_flow_score: float
    frame_diff_score: float
    speed_analysis_score: float
    vehicle_count: int
    collision_count: int
    description: str


class AccidentDetector:
    """Main accident detection system."""
    
    def __init__(self):
        """Initialize accident detector."""
        logger.info("Initializing Accident Detector...")
        
        self.vehicle_detector = VehicleDetector()
        self.motion_analyzer = MotionAnalyzer()
        self.ensemble_model = EnsembleAccidentDetector()
        
        config = ConfigLoader.load_config()
        self.accident_config = config.get("accident", {})
        
        self.frame_index = 0
        self.accident_events = []
        self.last_alert_time = None
        
        logger.info("Accident Detector initialized successfully")
    
    def detect(self, frame: np.ndarray) -> Tuple[bool, Dict]:
        """
        Detect accidents in frame.
        
        Args:
            frame: Input frame
            
        Returns:
            Tuple of (is_accident, detection_results)
        """
        # Vehicle detection
        detections = self.vehicle_detector.detect(frame)
        
        # Collision detection
        collisions = self.vehicle_detector.detect_collision(detections)
        
        # Motion analysis
        motion_data = self.motion_analyzer.analyze_frame(frame)
        
        # Prepare detection data for ensemble
        detection_data = {
            "num_vehicles": len(detections),
            "collision_count": len(collisions),
            "has_collision": len(collisions) > 0,
            "collision_iou": max([c[2] for c in collisions]) if collisions else 0.0,
            "optical_flow_magnitude": motion_data["optical_flow_magnitude"],
            "velocity": motion_data["velocity"],
            "velocity_change": self.motion_analyzer.get_velocity_change(),
            "frame_diff_score": motion_data["frame_diff_score"],
            "sudden_motion": motion_data["sudden_motion"],
            "bounding_box_change": self._calculate_bbox_change(detections)
        }
        
        # Ensemble accident detection
        accident_result = self.ensemble_model.detect_accident(detection_data)
        
        is_accident = accident_result["is_accident"]
        
        # Store accident event if detected
        if is_accident:
            event = AccidentEvent(
                timestamp=datetime.now(),
                frame_index=self.frame_index,
                ensemble_score=accident_result["ensemble_score"],
                yolo_score=accident_result["yolo_score"],
                optical_flow_score=accident_result["optical_flow_score"],
                frame_diff_score=accident_result["frame_diff_score"],
                speed_analysis_score=accident_result["speed_analysis_score"],
                vehicle_count=len(detections),
                collision_count=len(collisions),
                description=self._generate_description(accident_result, len(detections))
            )
            self.accident_events.append(event)
            logger.warning(f"ACCIDENT DETECTED! Event: {event}")
        
        self.frame_index += 1
        
        return is_accident, {
            "detections": detections,
            "collisions": collisions,
            "motion_data": motion_data,
            "detection_data": detection_data,
            "accident_result": accident_result,
            "is_accident": is_accident
        }
    
    def _calculate_bbox_change(self, detections) -> float:
        """Calculate bounding box changes."""
        # Simplified: returns average bbox area change
        if len(detections) == 0:
            return 0.0
        
        total_area = 0
        for det in detections:
            x1, y1, x2, y2 = det.bbox
            total_area += (x2 - x1) * (y2 - y1)
        
        avg_area = total_area / len(detections)
        
        # Normalize by frame area
        return min(avg_area / (1280 * 720), 1.0)
    
    def _generate_description(self, accident_result: Dict, vehicle_count: int) -> str:
        """Generate human-readable description of accident."""
        scores = [
            ("YOLO", accident_result["yolo_score"]),
            ("Optical Flow", accident_result["optical_flow_score"]),
            ("Frame Diff", accident_result["frame_diff_score"]),
            ("Speed", accident_result["speed_analysis_score"])
        ]
        
        top_score = max(scores, key=lambda x: x[1])
        
        description = f"Accident detected via {top_score[0]} (confidence: {accident_result['confidence']:.2%}). "
        description += f"Vehicles involved: {vehicle_count}. "
        description += f"Ensemble score: {accident_result['ensemble_score']:.3f}"
        
        return description
    
    def get_accident_events(self) -> List[AccidentEvent]:
        """Get all detected accident events."""
        return self.accident_events
    
    def reset(self):
        """Reset detector state."""
        self.vehicle_detector = VehicleDetector()
        self.motion_analyzer.reset()
        self.ensemble_model.reset()
        self.frame_index = 0
        self.accident_events.clear()
