"""
Vehicle detection module using YOLOv8.
"""

import cv2
import numpy as np
from ultralytics import YOLO
from typing import List, Tuple, Dict, Any
from dataclasses import dataclass
from src.logger import get_logger
from src.utils import ConfigLoader

logger = get_logger()


@dataclass
class Detection:
    """Detection result."""
    bbox: Tuple[int, int, int, int]  # x1, y1, x2, y2
    confidence: float
    class_id: int
    class_name: str
    center: Tuple[int, int]


class VehicleDetector:
    """Vehicle detection using YOLOv8."""
    
    def __init__(self):
        """Initialize YOLO model."""
        config = ConfigLoader.load_config()
        yolo_config = config.get("yolo", {})
        
        model_name = yolo_config.get("model", "yolov8m.pt")
        device = yolo_config.get("device", "cpu")
        
        logger.info(f"Loading YOLO model: {model_name} on device: {device}")
        
        self.model = YOLO(model_name)
        self.model.to(device)
        
        self.confidence_threshold = yolo_config.get("confidence_threshold", 0.5)
        self.iou_threshold = yolo_config.get("iou_threshold", 0.45)
        self.target_classes = yolo_config.get("classes", [2, 5, 7])
        
        self.class_names = {
            0: "person", 1: "bicycle", 2: "car", 3: "motorcycle",
            4: "airplane", 5: "bus", 6: "train", 7: "truck",
            8: "boat", 9: "traffic light"
        }
        
        logger.info("YOLO model loaded successfully")
    
    def detect(self, frame: np.ndarray) -> List[Detection]:
        """
        Detect vehicles in frame.
        
        Args:
            frame: Input frame
            
        Returns:
            List of Detection objects
        """
        # Run inference
        results = self.model(frame, conf=self.confidence_threshold, iou=self.iou_threshold,
                            verbose=False)
        
        detections = []
        
        if len(results) > 0:
            result = results[0]
            
            if result.boxes is not None:
                for box in result.boxes:
                    class_id = int(box.cls[0])
                    
                    # Filter by target classes (vehicles)
                    if class_id not in self.target_classes:
                        continue
                    
                    confidence = float(box.conf[0])
                    
                    # Get bounding box coordinates
                    x1, y1, x2, y2 = [int(i) for i in box.xyxy[0]]
                    
                    # Calculate center
                    center_x = (x1 + x2) // 2
                    center_y = (y1 + y2) // 2
                    
                    detection = Detection(
                        bbox=(x1, y1, x2, y2),
                        confidence=confidence,
                        class_id=class_id,
                        class_name=self.class_names.get(class_id, "unknown"),
                        center=(center_x, center_y)
                    )
                    
                    detections.append(detection)
        
        return detections
    
    def calculate_iou(self, box1: Tuple[int, int, int, int],
                     box2: Tuple[int, int, int, int]) -> float:
        """
        Calculate Intersection over Union (IoU) between two boxes.
        
        Args:
            box1: First bounding box (x1, y1, x2, y2)
            box2: Second bounding box (x1, y1, x2, y2)
            
        Returns:
            IoU value between 0 and 1
        """
        x1_min, y1_min, x1_max, y1_max = box1
        x2_min, y2_min, x2_max, y2_max = box2
        
        # Calculate intersection
        inter_x_min = max(x1_min, x2_min)
        inter_y_min = max(y1_min, y2_min)
        inter_x_max = min(x1_max, x2_max)
        inter_y_max = min(y1_max, y2_max)
        
        if inter_x_max < inter_x_min or inter_y_max < inter_y_min:
            return 0.0
        
        inter_area = (inter_x_max - inter_x_min) * (inter_y_max - inter_y_min)
        
        # Calculate union
        box1_area = (x1_max - x1_min) * (y1_max - y1_min)
        box2_area = (x2_max - x2_min) * (y2_max - y2_min)
        union_area = box1_area + box2_area - inter_area
        
        if union_area == 0:
            return 0.0
        
        return inter_area / union_area
    
    def detect_collision(self, detections: List[Detection],
                        iou_threshold: float = 0.3) -> List[Tuple[int, int, float]]:
        """
        Detect potential collisions between vehicles.
        
        Args:
            detections: List of detected vehicles
            iou_threshold: IoU threshold for collision detection
            
        Returns:
            List of tuples (detection1_idx, detection2_idx, iou_score)
        """
        collisions = []
        
        for i in range(len(detections)):
            for j in range(i + 1, len(detections)):
                iou = self.calculate_iou(detections[i].bbox, detections[j].bbox)
                
                if iou > iou_threshold:
                    collisions.append((i, j, iou))
        
        return collisions
