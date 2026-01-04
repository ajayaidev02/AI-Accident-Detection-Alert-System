"""
Tests for vehicle detector module.
"""

import cv2
import numpy as np
from src.vehicle_detector import VehicleDetector


def test_vehicle_detection():
    """Test vehicle detection."""
    # Create dummy frame
    frame = np.zeros((720, 1280, 3), dtype=np.uint8)
    
    detector = VehicleDetector()
    detections = detector.detect(frame)
    
    print(f"Detected {len(detections)} vehicles")
    assert isinstance(detections, list)


def test_iou_calculation():
    """Test IoU calculation."""
    detector = VehicleDetector()
    
    # Test case 1: Identical boxes
    box1 = (0, 0, 100, 100)
    box2 = (0, 0, 100, 100)
    
    iou = detector.calculate_iou(box1, box2)
    assert abs(iou - 1.0) < 0.01, f"Expected IoU=1.0, got {iou}"
    
    # Test case 2: Non-overlapping boxes
    box1 = (0, 0, 100, 100)
    box2 = (150, 150, 250, 250)
    
    iou = detector.calculate_iou(box1, box2)
    assert iou == 0.0, f"Expected IoU=0.0, got {iou}"
    
    # Test case 3: Partially overlapping boxes
    box1 = (0, 0, 100, 100)
    box2 = (50, 50, 150, 150)
    
    iou = detector.calculate_iou(box1, box2)
    assert 0.0 < iou < 1.0, f"Expected 0 < IoU < 1, got {iou}"
    
    print("IoU tests passed!")


def test_collision_detection():
    """Test collision detection."""
    from src.vehicle_detector import Detection
    
    detector = VehicleDetector()
    
    # Create mock detections
    detections = [
        Detection(
            bbox=(100, 100, 200, 200),
            confidence=0.9,
            class_id=2,
            class_name="car",
            center=(150, 150)
        ),
        Detection(
            bbox=(150, 150, 250, 250),
            confidence=0.85,
            class_id=2,
            class_name="car",
            center=(200, 200)
        )
    ]
    
    collisions = detector.detect_collision(detections, iou_threshold=0.1)
    
    print(f"Detected {len(collisions)} collisions")
    assert len(collisions) > 0, "Expected to detect collision"


if __name__ == "__main__":
    print("Running vehicle detector tests...")
    test_vehicle_detection()
    test_iou_calculation()
    test_collision_detection()
    print("All tests passed!")
