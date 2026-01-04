"""
Video processing module for frame capture and preprocessing.
"""

import cv2
import numpy as np
from typing import Optional, Tuple, Generator
from pathlib import Path
from src.logger import get_logger
from src.utils import ConfigLoader

logger = get_logger()


class VideoProcessor:
    """Video input and processing."""
    
    def __init__(self, source: any = 0):
        """
        Initialize video processor.
        
        Args:
            source: Video source (0 for webcam, or path to video file)
        """
        config = ConfigLoader.load_config()
        video_config = config.get("video", {})
        
        if source is None:
            source = video_config.get("source", 0)
        
        self.source = source
        self.fps = video_config.get("fps", 30)
        self.frame_width = video_config.get("frame_width", 1280)
        self.frame_height = video_config.get("frame_height", 720)
        self.skip_frames = video_config.get("skip_frames", 1)
        
        self.cap = None
        self.frame_count = 0
        self.skipped_frames = 0
        
        self._initialize_capture()
    
    def _initialize_capture(self):
        """Initialize video capture."""
        try:
            if isinstance(self.source, str):
                logger.info(f"Opening video file: {self.source}")
            else:
                logger.info(f"Opening camera: {self.source}")
            
            self.cap = cv2.VideoCapture(self.source)
            
            if not self.cap.isOpened():
                raise RuntimeError("Failed to open video source")
            
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
            self.cap.set(cv2.CAP_PROP_FPS, self.fps)
            
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            actual_fps = self.cap.get(cv2.CAP_PROP_FPS)
            
            logger.info(f"Video capture initialized: {actual_width}x{actual_height} @ {actual_fps} FPS")
            
        except Exception as e:
            logger.error(f"Failed to initialize video capture: {e}")
            raise
    
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Read next frame.
        
        Returns:
            Tuple of (success, frame)
        """
        if self.cap is None or not self.cap.isOpened():
            return False, None
        
        try:
            success, frame = self.cap.read()
            
            if not success:
                return False, None
            
            self.frame_count += 1
            
            # Skip frames if configured
            if self.frame_count % self.skip_frames != 0:
                self.skipped_frames += 1
                return True, None
            
            # Resize if needed
            if frame.shape[1] != self.frame_width or frame.shape[0] != self.frame_height:
                frame = cv2.resize(frame, (self.frame_width, self.frame_height))
            
            return True, frame
            
        except Exception as e:
            logger.error(f"Error reading frame: {e}")
            return False, None
    
    def get_frame_iterator(self) -> Generator:
        """Get frame iterator."""
        while True:
            success, frame = self.read_frame()
            
            if not success:
                break
            
            if frame is not None:
                yield frame
    
    def get_properties(self) -> dict:
        """Get video properties."""
        if self.cap is None or not self.cap.isOpened():
            return {}
        
        return {
            "frame_width": int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            "frame_height": int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            "fps": self.cap.get(cv2.CAP_PROP_FPS),
            "frame_count": int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            "processed_frames": self.frame_count
        }
    
    def release(self):
        """Release video capture."""
        if self.cap is not None:
            self.cap.release()
            logger.info("Video capture released")


class FrameBuffer:
    """Circular buffer for frames."""
    
    def __init__(self, max_size: int = 30):
        """
        Initialize frame buffer.
        
        Args:
            max_size: Maximum buffer size
        """
        self.max_size = max_size
        self.frames = []
        self.timestamps = []
    
    def add(self, frame: np.ndarray, timestamp: float = None):
        """Add frame to buffer."""
        self.frames.append(frame.copy())
        self.timestamps.append(timestamp)
        
        if len(self.frames) > self.max_size:
            self.frames.pop(0)
            self.timestamps.pop(0)
    
    def get_last(self, n: int = 1) -> list:
        """Get last n frames."""
        return self.frames[-n:] if len(self.frames) >= n else self.frames
    
    def clear(self):
        """Clear buffer."""
        self.frames.clear()
        self.timestamps.clear()
    
    def __len__(self):
        """Get buffer size."""
        return len(self.frames)


class FrameSaver:
    """Save frames and videos."""
    
    def __init__(self):
        """Initialize frame saver."""
        config = ConfigLoader.load_config()
        output_config = config.get("output", {})
        
        self.save_frames = output_config.get("save_frames", True)
        self.save_video = output_config.get("save_video", True)
        self.frame_output_dir = output_config.get("frame_output_dir", "./output/frames")
        self.video_output_dir = output_config.get("video_output_dir", "./output/videos")
        self.max_frames_to_save = output_config.get("max_frames_to_save", 50)
        
        Path(self.frame_output_dir).mkdir(parents=True, exist_ok=True)
        Path(self.video_output_dir).mkdir(parents=True, exist_ok=True)
    
    def save_frame(self, frame: np.ndarray, name: str) -> bool:
        """
        Save single frame.
        
        Args:
            frame: Frame to save
            name: Frame filename
            
        Returns:
            True if successful
        """
        if not self.save_frames:
            return False
        
        try:
            filepath = Path(self.frame_output_dir) / name
            cv2.imwrite(str(filepath), frame)
            logger.debug(f"Frame saved: {filepath}")
            return True
        except Exception as e:
            logger.error(f"Failed to save frame: {e}")
            return False
    
    def save_video(self, frames: list, fps: int = 30, filename: str = "output.mp4") -> bool:
        """
        Save frames as video.
        
        Args:
            frames: List of frames
            fps: Frames per second
            filename: Output filename
            
        Returns:
            True if successful
        """
        if not self.save_video or len(frames) == 0:
            return False
        
        try:
            filepath = Path(self.video_output_dir) / filename
            
            h, w = frames[0].shape[:2]
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            
            writer = cv2.VideoWriter(str(filepath), fourcc, fps, (w, h))
            
            for frame in frames:
                writer.write(frame)
            
            writer.release()
            logger.info(f"Video saved: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save video: {e}")
            return False
