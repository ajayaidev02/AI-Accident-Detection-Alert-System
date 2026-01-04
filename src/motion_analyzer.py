"""
Motion analysis module using optical flow and frame differencing.
"""

import cv2
import numpy as np
from typing import Tuple, Dict, Optional, List
from src.logger import get_logger
from src.utils import ConfigLoader, VelocityEstimator, MotionAnalyzer as MotionAnalyzerUtil

logger = get_logger()


class OpticalFlowAnalyzer:
    """Optical flow-based motion analysis."""
    
    def __init__(self):
        """Initialize optical flow analyzer."""
        config = ConfigLoader.load_config()
        motion_config = config.get("motion", {})
        
        self.method = motion_config.get("optical_flow_method", "LK")
        self.feature_quality = motion_config.get("feature_quality", 0.01)
        self.feature_distance = motion_config.get("feature_distance", 10)
        
        # Lucas-Kanade parameters
        self.lk_params = {
            'maxLevel': 2,
            'criteria': (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 10, 0.03)
        }
        
        self.prev_gray = None
        self.prev_corners = None
    
    def detect_features(self, frame: np.ndarray) -> np.ndarray:
        """Detect good features to track."""
        if frame.ndim != 2:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        corners = cv2.goodFeaturesToTrack(
            frame,
            maxCorners=100,
            qualityLevel=self.feature_quality,
            minDistance=self.feature_distance
        )
        
        return corners if corners is not None else np.array([]).reshape(0, 1, 2)
    
    def lucas_kanade_flow(self, frame: np.ndarray) -> Optional[np.ndarray]:
        """
        Calculate optical flow using Lucas-Kanade method.
        
        Args:
            frame: Current frame
            
        Returns:
            Optical flow or None
        """
        if frame.ndim != 2:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        else:
            gray = frame
        
        if self.prev_gray is None:
            self.prev_gray = gray
            self.prev_corners = self.detect_features(gray)
            return None
        
        if self.prev_corners is None or len(self.prev_corners) == 0:
            self.prev_corners = self.detect_features(gray)
            self.prev_gray = gray
            return None
        
        # Calculate optical flow
        next_corners, status, err = cv2.calcOpticalFlowPyrLK(
            self.prev_gray, gray, self.prev_corners, None, **self.lk_params
        )
        
        self.prev_gray = gray
        self.prev_corners = self.detect_features(gray)
        
        if next_corners is None:
            return None
        
        return np.column_stack([next_corners - self.prev_corners])
    
    def farneback_flow(self, frame: np.ndarray) -> Optional[np.ndarray]:
        """
        Calculate dense optical flow using Farneback method.
        
        Args:
            frame: Current frame
            
        Returns:
            Dense optical flow
        """
        if frame.ndim != 2:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        else:
            gray = frame
        
        if self.prev_gray is None:
            self.prev_gray = gray
            return None
        
        # Calculate dense optical flow
        flow = cv2.calcOpticalFlowFarneback(
            self.prev_gray, gray, None,
            pyr_scale=0.5, levels=3, winsize=15,
            iterations=3, n8=True, poly_n=5, poly_sigma=1.2, flags=0
        )
        
        self.prev_gray = gray
        return flow
    
    def get_optical_flow(self, frame: np.ndarray) -> Optional[np.ndarray]:
        """Get optical flow using configured method."""
        if self.method == "LK":
            return self.lucas_kanade_flow(frame)
        else:  # Farneback
            return self.farneback_flow(frame)
    
    def reset(self):
        """Reset optical flow state."""
        self.prev_gray = None
        self.prev_corners = None


class FrameDifferenceAnalyzer:
    """Frame differencing for motion detection."""
    
    def __init__(self):
        """Initialize frame difference analyzer."""
        config = ConfigLoader.load_config()
        motion_config = config.get("motion", {})
        
        self.threshold = motion_config.get("frame_difference_threshold", 20)
        self.prev_frame = None
    
    def analyze(self, frame: np.ndarray) -> Tuple[float, np.ndarray]:
        """
        Analyze motion using frame differencing.
        
        Args:
            frame: Current frame
            
        Returns:
            Tuple of (motion_score, difference_frame)
        """
        if frame.ndim != 2:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        else:
            gray = frame
        
        # Apply Gaussian blur to reduce noise
        gray = cv2.GaussianBlur(gray, (5, 5), 0)
        
        if self.prev_frame is None:
            self.prev_frame = gray
            return 0.0, np.zeros_like(gray)
        
        # Calculate difference
        diff = cv2.absdiff(self.prev_frame, gray)
        
        # Apply threshold
        _, thresh = cv2.threshold(diff, self.threshold, 255, cv2.THRESH_BINARY)
        
        # Calculate motion score
        motion_score = np.sum(thresh) / (thresh.shape[0] * thresh.shape[1] * 255)
        
        self.prev_frame = gray
        
        return motion_score, thresh
    
    def reset(self):
        """Reset frame difference state."""
        self.prev_frame = None


class MotionAnalyzer:
    """Combined motion analysis."""
    
    def __init__(self):
        """Initialize motion analyzer."""
        self.optical_flow_analyzer = OpticalFlowAnalyzer()
        self.frame_diff_analyzer = FrameDifferenceAnalyzer()
        
        config = ConfigLoader.load_config()
        self.flow_threshold = config.get("motion.flow_threshold", 5.0)
        
        self.velocity_history = []
        self.motion_history = []
    
    def analyze_frame(self, frame: np.ndarray) -> Dict:
        """
        Analyze motion in frame.
        
        Args:
            frame: Input frame
            
        Returns:
            Dictionary with motion analysis results
        """
        # Optical flow analysis
        flow = self.optical_flow_analyzer.get_optical_flow(frame)
        
        optical_flow_magnitude = 0.0
        velocity = 0.0
        
        if flow is not None:
            optical_flow_magnitude = VelocityEstimator.calculate_motion_magnitude(flow)
            velocity, _ = VelocityEstimator.calculate_velocity_vectors(flow)
            
            self.velocity_history.append(velocity)
        
        # Frame difference analysis
        frame_diff_score, diff_frame = self.frame_diff_analyzer.analyze(frame)
        self.motion_history.append(frame_diff_score)
        
        # Detect sudden motion changes
        sudden_motion = MotionAnalyzerUtil.detect_sudden_motion_change(
            self.motion_history, threshold=0.6
        )
        
        # Smooth velocity
        smoothed_velocity = VelocityEstimator.smooth_velocity(
            self.velocity_history, window_size=5
        )
        
        return {
            "optical_flow_magnitude": optical_flow_magnitude,
            "velocity": velocity,
            "smoothed_velocity": smoothed_velocity,
            "frame_diff_score": frame_diff_score,
            "sudden_motion": sudden_motion,
            "diff_frame": diff_frame,
            "has_motion": optical_flow_magnitude > self.flow_threshold
        }
    
    def get_velocity_change(self) -> float:
        """Get velocity change rate."""
        if len(self.velocity_history) < 2:
            return 0.0
        
        recent = self.velocity_history[-1]
        previous = self.velocity_history[-2] if len(self.velocity_history) >= 2 else recent
        
        if previous == 0:
            return 0.0
        
        return (recent - previous) / previous
    
    def reset(self):
        """Reset analyzer state."""
        self.optical_flow_analyzer.reset()
        self.frame_diff_analyzer.reset()
        self.velocity_history.clear()
        self.motion_history.clear()
