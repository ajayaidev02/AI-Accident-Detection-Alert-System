"""
AI Accident Detection & Alert System
A production-ready ML system for real-time vehicle accident detection.
"""

__version__ = "1.0.0"
__author__ = "AI Accident Detection Team"

# Lazy import to avoid circular dependencies
def __getattr__(name):
    if name == "AccidentDetectionSystem":
        from src.main import AccidentDetectionSystem
        return AccidentDetectionSystem
    elif name == "main":
        from src.main import main
        return main
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")

from src.accident_detector import AccidentDetector
from src.alert_system import AlertSystem
from src.vehicle_detector import VehicleDetector
from src.motion_analyzer import MotionAnalyzer
from src.ensemble_model import EnsembleAccidentDetector

__all__ = [
    "AccidentDetectionSystem",
    "AccidentDetector",
    "AlertSystem",
    "VehicleDetector",
    "MotionAnalyzer",
    "EnsembleAccidentDetector",
    "main"
]
