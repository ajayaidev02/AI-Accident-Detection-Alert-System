"""
Utility functions for the accident detection system.
"""

import cv2
import numpy as np
from pathlib import Path
import yaml
from typing import Dict, Tuple, List, Any


class ConfigLoader:
    """Load and manage configuration."""
    
    _config = None
    
    @classmethod
    def load_config(cls) -> Dict:
        """Load configuration from YAML file."""
        if cls._config is not None:
            return cls._config
        
        config_path = Path(__file__).parent.parent / "config" / "config.yaml"
        with open(config_path) as f:
            cls._config = yaml.safe_load(f)
        
        return cls._config
    
    @classmethod
    def get(cls, key: str, default: Any = None) -> Any:
        """Get configuration value by dot-notation key."""
        config = cls.load_config()
        keys = key.split(".")
        value = config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        
        return value if value is not None else default


class FrameProcessor:
    """Process video frames."""
    
    @staticmethod
    def resize_frame(frame: np.ndarray, width: int = None, height: int = None) -> np.ndarray:
        """Resize frame maintaining aspect ratio."""
        if width is None and height is None:
            return frame
        
        h, w = frame.shape[:2]
        
        if width is None:
            width = int((height / h) * w)
        elif height is None:
            height = int((width / w) * h)
        
        return cv2.resize(frame, (width, height), interpolation=cv2.INTER_LINEAR)
    
    @staticmethod
    def convert_to_grayscale(frame: np.ndarray) -> np.ndarray:
        """Convert frame to grayscale."""
        return cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    @staticmethod
    def apply_gaussian_blur(frame: np.ndarray, kernel_size: int = 5) -> np.ndarray:
        """Apply Gaussian blur to frame."""
        return cv2.GaussianBlur(frame, (kernel_size, kernel_size), 0)
    
    @staticmethod
    def apply_clahe(frame: np.ndarray) -> np.ndarray:
        """Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)."""
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        return clahe.apply(frame)
    
    @staticmethod
    def draw_bounding_box(frame: np.ndarray, bbox: Tuple[int, int, int, int], 
                         label: str = "", color: Tuple[int, int, int] = (0, 255, 0),
                         thickness: int = 2) -> np.ndarray:
        """Draw bounding box on frame."""
        x1, y1, x2, y2 = [int(i) for i in bbox]
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, thickness)
        
        if label:
            cv2.putText(frame, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        return frame
    
    @staticmethod
    def draw_motion_vectors(frame: np.ndarray, flow: np.ndarray, step: int = 16) -> np.ndarray:
        """Draw optical flow vectors on frame."""
        h, w = frame.shape[:2]
        y, x = np.mgrid[0:h:step, 0:w:step].reshape(2, -1).astype(int)
        
        fx, fy = flow[y, x].T
        
        lines = np.vstack([x, y, x + fx, y + fy]).T.reshape(-1, 2, 2)
        lines = np.int32(lines)
        
        frame = cv2.polylines(frame, lines, 0, (0, 255, 0))
        
        for (x1, y1), (x2, y2) in lines:
            cv2.circle(frame, (x1, y1), 1, (0, 255, 0), -1)
        
        return frame
    
    @staticmethod
    def add_text_overlay(frame: np.ndarray, text: str, position: Tuple[int, int] = (10, 30),
                        font_scale: float = 0.6, color: Tuple[int, int, int] = (0, 255, 0),
                        thickness: int = 2) -> np.ndarray:
        """Add text overlay to frame."""
        cv2.putText(frame, text, position, cv2.FONT_HERSHEY_SIMPLEX,
                   font_scale, color, thickness)
        return frame


class VelocityEstimator:
    """Estimate velocity from optical flow."""
    
    @staticmethod
    def calculate_motion_magnitude(flow: np.ndarray) -> float:
        """Calculate average motion magnitude from optical flow."""
        mag, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
        return np.mean(mag)
    
    @staticmethod
    def calculate_velocity_vectors(flow: np.ndarray, fps: int = 30,
                                  pixels_per_meter: float = 50) -> Tuple[float, float]:
        """Calculate velocity magnitude and direction from optical flow."""
        mag, ang = cv2.cartToPolar(flow[..., 0], flow[..., 1])
        avg_mag = np.mean(mag)
        avg_ang = np.mean(ang)
        
        # Convert pixels to meters and frames to seconds
        velocity = (avg_mag * fps) / pixels_per_meter
        
        return velocity, float(avg_ang)
    
    @staticmethod
    def smooth_velocity(velocities: List[float], window_size: int = 5) -> float:
        """Smooth velocity estimates using moving average."""
        if len(velocities) == 0:
            return 0.0
        
        if len(velocities) < window_size:
            return np.mean(velocities)
        
        return np.mean(velocities[-window_size:])


class MotionAnalyzer:
    """Analyze motion patterns in frames."""
    
    @staticmethod
    def calculate_frame_difference(frame1: np.ndarray, frame2: np.ndarray) -> float:
        """Calculate difference between two frames."""
        diff = cv2.absdiff(frame1, frame2)
        return np.mean(diff)
    
    @staticmethod
    def detect_sudden_motion_change(motion_history: List[float], threshold: float = 0.6) -> bool:
        """Detect sudden change in motion."""
        if len(motion_history) < 2:
            return False
        
        recent = motion_history[-1]
        average = np.mean(motion_history[:-1])
        
        if average == 0:
            return False
        
        change_ratio = recent / average
        return change_ratio > (1 + threshold)
    
    @staticmethod
    def cluster_motion_regions(frame: np.ndarray, flow: np.ndarray, n_clusters: int = 3) -> np.ndarray:
        """Cluster motion regions using K-means."""
        from sklearn.cluster import KMeans
        
        h, w = flow.shape[:2]
        
        # Create feature vectors: [x, y, flow_x, flow_y, magnitude]
        y, x = np.mgrid[0:h, 0:w]
        mag, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
        
        features = np.column_stack([x.ravel(), y.ravel(), 
                                   flow[..., 0].ravel(), 
                                   flow[..., 1].ravel(),
                                   mag.ravel()])
        
        kmeans = KMeans(n_clusters=min(n_clusters, len(features)), n_init=10)
        labels = kmeans.fit_predict(features)
        
        return labels.reshape(h, w)


def create_output_directories():
    """Create necessary output directories."""
    config = ConfigLoader.load_config()
    
    frame_dir = config.get("output", {}).get("frame_output_dir", "./output/frames")
    video_dir = config.get("output", {}).get("video_output_dir", "./output/videos")
    
    Path(frame_dir).mkdir(parents=True, exist_ok=True)
    Path(video_dir).mkdir(parents=True, exist_ok=True)
