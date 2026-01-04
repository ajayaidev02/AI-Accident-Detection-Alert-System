#!/usr/bin/env python
"""
Main application entry point for AI Accident Detection System.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

import cv2
import time
from datetime import datetime
from typing import Optional
import argparse
import os
from src.logger import get_logger
from src.utils import ConfigLoader, FrameProcessor, create_output_directories
from src.video_processor import VideoProcessor, FrameBuffer, FrameSaver
from src.accident_detector import AccidentDetector
from src.alert_system import AlertSystem

logger = get_logger()


class AccidentDetectionSystem:
    """Main accident detection system."""
    
    def __init__(self, video_source: Optional[int] = None):
        """
        Initialize accident detection system.
        
        Args:
            video_source: Video source (0 for webcam, or path to video file)
        """
        logger.info("="*60)
        logger.info("AI ACCIDENT DETECTION & ALERT SYSTEM")
        logger.info("="*60)
        
        create_output_directories()
        
        config = ConfigLoader.load_config()
        
        self.video_processor = VideoProcessor(video_source)
        self.accident_detector = AccidentDetector()
        self.alert_system = AlertSystem()
        self.frame_saver = FrameSaver()
        self.frame_buffer = FrameBuffer(max_size=50)
        
        self.config = config
        self.is_running = False
        self.last_alert_time = None
        self.min_alert_interval = config.get("alert.min_alert_interval", 30)
        
        # Statistics
        self.total_frames = 0
        self.accident_detected_frames = 0
        self.start_time = None
        
        logger.info("System initialization complete")
    
    def should_send_alert(self) -> bool:
        """Check if enough time has passed since last alert."""
        if self.last_alert_time is None:
            return True
        
        elapsed = time.time() - self.last_alert_time
        return elapsed >= self.min_alert_interval
    
    def process_frame(self, frame):
        """
        Process single frame.
        
        Args:
            frame: Input frame
            
        Returns:
            Tuple of (is_accident, annotated_frame)
        """
        # Run accident detection
        is_accident, results = self.accident_detector.detect(frame)
        
        # Create annotated frame
        annotated_frame = frame.copy()
        
        # Draw detections
        detections = results.get("detections", [])
        for detection in detections:
            x1, y1, x2, y2 = detection.bbox
            color = (0, 255, 0)  # Green for normal detection
            
            if is_accident:
                color = (0, 0, 255)  # Red for accident
            
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
            
            label = f"{detection.class_name} {detection.confidence:.2f}"
            cv2.putText(annotated_frame, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Draw collision indicators
        collisions = results.get("collisions", [])
        if collisions:
            for i, j, iou in collisions:
                det_i = detections[i]
                det_j = detections[j]
                
                x1_i, y1_i, x2_i, y2_i = det_i.bbox
                x1_j, y1_j, x2_j, y2_j = det_j.bbox
                
                cx_i = (x1_i + x2_i) // 2
                cy_i = (y1_i + y2_i) // 2
                cx_j = (x1_j + x2_j) // 2
                cy_j = (y1_j + y2_j) // 2
                
                cv2.line(annotated_frame, (cx_i, cy_i), (cx_j, cy_j), (0, 0, 255), 2)
        
        # Draw accident indicator
        accident_result = results.get("accident_result", {})
        
        y_offset = 30
        
        # Draw ensemble score
        ensemble_score = accident_result.get("ensemble_score", 0)
        color = (0, 0, 255) if is_accident else (0, 255, 0)
        
        cv2.putText(annotated_frame, f"Ensemble: {ensemble_score:.3f}", (10, y_offset),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        y_offset += 30
        
        # Draw individual scores
        scores = [
            f"YOLO: {accident_result.get('yolo_score', 0):.3f}",
            f"Flow: {accident_result.get('optical_flow_score', 0):.3f}",
            f"FD: {accident_result.get('frame_diff_score', 0):.3f}",
            f"Speed: {accident_result.get('speed_analysis_score', 0):.3f}"
        ]
        
        for score_text in scores:
            cv2.putText(annotated_frame, score_text, (10, y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 0), 1)
            y_offset += 25
        
        # Draw status
        status_text = "🚨 ACCIDENT DETECTED" if is_accident else "✓ Normal"
        status_color = (0, 0, 255) if is_accident else (0, 255, 0)
        
        cv2.putText(annotated_frame, status_text, (10, y_offset + 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, status_color, 2)
        
        # Draw timestamp
        timestamp_text = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(annotated_frame, timestamp_text, 
                   (annotated_frame.shape[1] - 300, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        
        return is_accident, annotated_frame
    
    def run(self, display: bool = True, save_video: bool = True):
        """
        Run accident detection on video source.
        
        Args:
            display: Display video window
            save_video: Save output video
        """
        logger.info("Starting accident detection...")
        
        self.is_running = True
        self.start_time = time.time()
        
        accident_frames = []
        
        try:
            for frame in self.video_processor.get_frame_iterator():
                if frame is None:
                    continue
                
                self.total_frames += 1
                
                # Process frame
                is_accident, annotated_frame = self.process_frame(frame)
                
                # Add to buffer
                self.frame_buffer.add(annotated_frame)
                
                if is_accident:
                    self.accident_detected_frames += 1
                    accident_frames.append(annotated_frame)
                    
                    # Send alert if enough time has passed
                    if self.should_send_alert():
                        self._send_accident_alert()
                        self.last_alert_time = time.time()
                
                # Display frame
                if display:
                    cv2.imshow("Accident Detection", annotated_frame)
                    
                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break
                
                # Log progress
                if self.total_frames % 100 == 0:
                    elapsed = time.time() - self.start_time
                    fps = self.total_frames / elapsed
                    logger.info(f"Processed {self.total_frames} frames @ {fps:.1f} FPS")
        
        except KeyboardInterrupt:
            logger.info("Detection interrupted by user")
        
        except Exception as e:
            logger.error(f"Error during detection: {e}")
        
        finally:
            self._cleanup(save_video, accident_frames, display)
    
    def _send_accident_alert(self):
        """Send accident alert."""
        logger.info("Sending accident alert...")
        
        events = self.accident_detector.get_accident_events()
        if events:
            last_event = events[-1]
            
            accident_data = {
                "vehicle_count": last_event.vehicle_count,
                "collision_count": last_event.collision_count,
                "yolo_score": last_event.yolo_score,
                "optical_flow_score": last_event.optical_flow_score,
                "frame_diff_score": last_event.frame_diff_score,
                "speed_analysis_score": last_event.speed_analysis_score,
                "ensemble_score": last_event.ensemble_score,
                "confidence": last_event.ensemble_score
            }
            
            self.alert_system.send_accident_alert(accident_data)
    
    def _cleanup(self, save_video: bool, accident_frames: list, display: bool):
        """Cleanup resources."""
        logger.info("Cleaning up...")
        
        # Release video processor
        self.video_processor.release()
        
        # Close display window
        if display:
            cv2.destroyAllWindows()
        
        # Save accident video
        if save_video and accident_frames:
            self.frame_saver.save_video(accident_frames, 
                                       fps=int(self.video_processor.fps),
                                       filename=f"accident_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4")
        
        # Print statistics
        self._print_statistics()
        
        self.is_running = False
    
    def _print_statistics(self):
        """Print processing statistics."""
        elapsed = time.time() - self.start_time
        fps = self.total_frames / elapsed if elapsed > 0 else 0
        
        logger.info("="*60)
        logger.info("PROCESSING STATISTICS")
        logger.info("="*60)
        logger.info(f"Total Frames: {self.total_frames}")
        logger.info(f"Processing Time: {elapsed:.2f} seconds")
        logger.info(f"Average FPS: {fps:.2f}")
        logger.info(f"Accident Frames: {self.accident_detected_frames}")
        
        if self.total_frames > 0:
            accident_rate = (self.accident_detected_frames / self.total_frames) * 100
            logger.info(f"Accident Detection Rate: {accident_rate:.2f}%")
        
        events = self.accident_detector.get_accident_events()
        logger.info(f"Total Accident Events: {len(events)}")
        
        logger.info("="*60)
    
    def get_statistics(self) -> dict:
        """Get current statistics."""
        elapsed = time.time() - self.start_time if self.start_time else 0
        fps = self.total_frames / elapsed if elapsed > 0 else 0
        
        return {
            "total_frames": self.total_frames,
            "accident_detected_frames": self.accident_detected_frames,
            "elapsed_time": elapsed,
            "average_fps": fps,
            "accident_events": len(self.accident_detector.get_accident_events())
        }


def main(video_source: Optional[int] = None, display: bool = True, save_video: bool = True):
    """
    Main entry point.
    
    Args:
        video_source: Video source (0 for webcam, or path to video file)
        display: Display video window
        save_video: Save output video
    """
    try:
        system = AccidentDetectionSystem(video_source)
        system.run(display=display, save_video=save_video)
        
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Accident Detection & Alert System")
    parser.add_argument("--source", "-s", help="Video source (0 for webcam or path to file). Overrides config.", default=None)
    parser.add_argument("--display", dest="display", action="store_true", help="Display video window (overrides config)")
    parser.add_argument("--no-display", dest="display", action="store_false", help="Do not display video window")
    parser.set_defaults(display=True)
    parser.add_argument("--save-video", dest="save_video", action="store_true", help="Save output video")
    parser.add_argument("--no-save-video", dest="save_video", action="store_false", help="Do not save output video")
    parser.set_defaults(save_video=True)

    args = parser.parse_args()

    # Interpret source: try int for camera index, otherwise treat as path
    video_source = None
    if args.source is not None:
        src = args.source
        # allow environment variable expansion
        src = os.path.expandvars(src)
        try:
            video_source = int(src)
        except Exception:
            video_source = src

    try:
        main(video_source=video_source, display=args.display, save_video=args.save_video)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        raise
