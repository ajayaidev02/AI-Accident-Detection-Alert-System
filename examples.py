"""
Example usage of the AI Accident Detection & Alert System.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

import cv2
from main import AccidentDetectionSystem
from src.alert_system import AlertSystem


def example_basic_detection():
    """Example 1: Basic real-time detection with webcam."""
    print("Example 1: Basic Real-time Detection")
    print("-" * 50)
    
    system = AccidentDetectionSystem(video_source=0)  # 0 = webcam
    system.run(display=True, save_video=True)
    
    # Print statistics
    stats = system.get_statistics()
    print(f"\nProcessed {stats['total_frames']} frames")
    print(f"Detected {stats['accident_events']} accident events")


def example_video_file_detection():
    """Example 2: Detection on video file."""
    print("Example 2: Video File Detection")
    print("-" * 50)
    
    video_file = "sample_video.mp4"  # Replace with your video
    
    system = AccidentDetectionSystem(video_source=video_file)
    system.run(display=False, save_video=True)
    
    # Get accident events
    events = system.accident_detector.get_accident_events()
    
    for i, event in enumerate(events, 1):
        print(f"\nAccident Event #{i}:")
        print(f"  Time: {event.timestamp}")
        print(f"  Frame: {event.frame_index}")
        print(f"  Confidence: {event.ensemble_score:.2%}")
        print(f"  Vehicles: {event.vehicle_count}")
        print(f"  Description: {event.description}")


def example_batch_processing():
    """Example 3: Batch processing multiple videos."""
    print("Example 3: Batch Processing Multiple Videos")
    print("-" * 50)
    
    videos = [
        "traffic_video1.mp4",
        "traffic_video2.mp4",
        "traffic_video3.mp4"
    ]
    
    total_accidents = 0
    
    for video_path in videos:
        print(f"\nProcessing: {video_path}")
        
        system = AccidentDetectionSystem(video_source=video_path)
        system.run(display=False, save_video=True)
        
        accidents = len(system.accident_detector.get_accident_events())
        total_accidents += accidents
        
        print(f"  Found {accidents} accidents")
    
    print(f"\nTotal accidents found: {total_accidents}")


def example_custom_configuration():
    """Example 4: Using custom configuration."""
    print("Example 4: Custom Configuration")
    print("-" * 50)
    
    from src.utils import ConfigLoader
    
    # Load default configuration
    config = ConfigLoader.load_config()
    
    # Display current settings
    print("Current Configuration:")
    print(f"  YOLO Model: {config['yolo']['model']}")
    print(f"  Confidence Threshold: {config['yolo']['confidence_threshold']}")
    print(f"  Collision Confidence: {config['accident']['collision_confidence']}")
    print(f"  Motion Threshold: {config['motion']['flow_threshold']}")
    
    # Run system with current config
    system = AccidentDetectionSystem(video_source=0)
    system.run(display=True, save_video=True)


def example_alert_testing():
    """Example 5: Testing alert system."""
    print("Example 5: Alert System Testing")
    print("-" * 50)
    
    alert_system = AlertSystem()
    
    # Send test alert
    print("Sending test alert...")
    success = alert_system.send_test_alert()
    
    if success:
        print("✓ Test alert sent successfully!")
    else:
        print("✗ Failed to send test alert (check .env configuration)")
    
    # Test individual channels
    print("\nTesting email alert...")
    alert_system.send_email_alert(
        subject="Test: Accident Detection System",
        message="This is a test email from the accident detection system."
    )
    
    print("Testing SMS alert...")
    alert_system.send_sms_alert("Test SMS from accident detection system")


def example_custom_accident_alert():
    """Example 6: Sending custom accident alert."""
    print("Example 6: Custom Accident Alert")
    print("-" * 50)
    
    alert_system = AlertSystem()
    
    # Create sample accident data
    accident_data = {
        "vehicle_count": 3,
        "collision_count": 2,
        "yolo_score": 0.92,
        "optical_flow_score": 0.88,
        "frame_diff_score": 0.85,
        "speed_analysis_score": 0.79,
        "ensemble_score": 0.86,
        "confidence": 0.86
    }
    
    # Send alert
    print("Sending accident alert with sample data...")
    alert_system.send_accident_alert(accident_data)
    print("✓ Accident alert sent!")


def example_get_detection_statistics():
    """Example 7: Get detailed detection statistics."""
    print("Example 7: Detection Statistics")
    print("-" * 50)
    
    system = AccidentDetectionSystem(video_source=0)
    
    # Run for a short duration
    print("Running detection for 30 seconds...")
    # (In practice, you'd run this for a longer period)
    
    stats = system.get_statistics()
    
    print("\nDetection Statistics:")
    print(f"  Total Frames: {stats['total_frames']}")
    print(f"  Accident Frames: {stats['accident_detected_frames']}")
    print(f"  Processing Time: {stats['elapsed_time']:.2f}s")
    print(f"  Average FPS: {stats['average_fps']:.2f}")
    print(f"  Accident Events: {stats['accident_events']}")


def example_motion_analysis():
    """Example 8: Analyze motion patterns."""
    print("Example 8: Motion Analysis")
    print("-" * 50)
    
    from src.motion_analyzer import MotionAnalyzer
    import cv2
    
    analyzer = MotionAnalyzer()
    
    # Open video file
    cap = cv2.VideoCapture("sample_video.mp4")
    frame_count = 0
    
    while frame_count < 100:  # Analyze first 100 frames
        ret, frame = cap.read()
        if not ret:
            break
        
        motion_data = analyzer.analyze_frame(frame)
        
        if frame_count % 10 == 0:  # Print every 10 frames
            print(f"\nFrame {frame_count}:")
            print(f"  Optical Flow Magnitude: {motion_data['optical_flow_magnitude']:.3f}")
            print(f"  Velocity: {motion_data['velocity']:.3f}")
            print(f"  Frame Diff Score: {motion_data['frame_diff_score']:.3f}")
            print(f"  Has Motion: {motion_data['has_motion']}")
        
        frame_count += 1
    
    cap.release()


def example_vehicle_detection():
    """Example 9: Test vehicle detection."""
    print("Example 9: Vehicle Detection")
    print("-" * 50)
    
    from src.vehicle_detector import VehicleDetector
    import cv2
    
    detector = VehicleDetector()
    
    # Open video file
    cap = cv2.VideoCapture("sample_video.mp4")
    frame_count = 0
    
    while frame_count < 50:  # Check first 50 frames
        ret, frame = cap.read()
        if not ret:
            break
        
        detections = detector.detect(frame)
        
        if frame_count % 10 == 0:
            print(f"\nFrame {frame_count}:")
            print(f"  Vehicles detected: {len(detections)}")
            
            for i, det in enumerate(detections, 1):
                print(f"    Vehicle {i}: {det.class_name} ({det.confidence:.2%})")
        
        frame_count += 1
    
    cap.release()


def example_api_usage():
    """Example 10: Using the REST API."""
    print("Example 10: REST API Usage")
    print("-" * 50)
    print("Start the API server in another terminal:")
    print("  python api_server.py")
    print("\nThen use these commands:")
    print("  curl http://localhost:5000/api/status")
    print("  curl -X POST http://localhost:5000/api/start")
    print("  curl http://localhost:5000/api/accidents")
    print("  curl -X POST http://localhost:5000/api/test-alert")


def main():
    """Run examples."""
    print("\n" + "="*60)
    print("AI ACCIDENT DETECTION & ALERT SYSTEM - EXAMPLES")
    print("="*60 + "\n")
    
    examples = [
        ("1", "Basic Real-time Detection", example_basic_detection),
        ("2", "Video File Detection", example_video_file_detection),
        ("3", "Batch Processing", example_batch_processing),
        ("4", "Custom Configuration", example_custom_configuration),
        ("5", "Alert System Testing", example_alert_testing),
        ("6", "Custom Accident Alert", example_custom_accident_alert),
        ("7", "Detection Statistics", example_get_detection_statistics),
        ("8", "Motion Analysis", example_motion_analysis),
        ("9", "Vehicle Detection", example_vehicle_detection),
        ("10", "REST API Usage", example_api_usage),
    ]
    
    print("Available Examples:\n")
    for num, name, _ in examples:
        print(f"  {num}. {name}")
    
    print("\nUsage:")
    print("  python examples.py <example_number>")
    print("  python examples.py 1  # Run example 1")
    print("  python examples.py    # Run all examples (with prompts)")
    
    import sys
    
    if len(sys.argv) > 1:
        example_num = sys.argv[1]
        
        for num, name, func in examples:
            if num == example_num:
                print(f"\nRunning: {name}\n")
                try:
                    func()
                except Exception as e:
                    print(f"Error: {e}")
                break
    else:
        # Interactive mode
        print("\nNote: Some examples require video files or specific setup.")
        print("Modify the examples with your own video paths.\n")
        
        response = input("Run example 1 (Basic Detection)? (y/n): ")
        if response.lower() == 'y':
            example_basic_detection()


if __name__ == "__main__":
    main()
