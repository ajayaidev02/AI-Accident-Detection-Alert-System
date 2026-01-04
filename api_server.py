"""
Flask REST API for accident detection system.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import json
import threading
from pathlib import Path
from datetime import datetime
from main import AccidentDetectionSystem
from src.logger import get_logger
from src.utils import ConfigLoader

logger = get_logger()

app = Flask(__name__)
CORS(app)

# Global system instance
detection_system = None
detection_thread = None


@app.route("/api/status", methods=["GET"])
def get_status():
    """Get current system status."""
    global detection_system
    
    if detection_system is None:
        return jsonify({"status": "stopped"}), 200
    
    stats = detection_system.get_statistics()
    
    return jsonify({
        "status": "running" if detection_system.is_running else "idle",
        "statistics": stats,
        "accidents": len(detection_system.accident_detector.get_accident_events())
    }), 200


@app.route("/api/start", methods=["POST"])
def start_detection():
    """Start accident detection."""
    global detection_system, detection_thread
    
    if detection_system and detection_system.is_running:
        return jsonify({"error": "System already running"}), 400
    
    try:
        data = request.json or {}
        video_source = data.get("video_source", 0)
        display = data.get("display", False)
        save_video = data.get("save_video", True)
        
        detection_system = AccidentDetectionSystem(video_source)
        
        # Run in thread
        detection_thread = threading.Thread(
            target=detection_system.run,
            kwargs={"display": display, "save_video": save_video}
        )
        detection_thread.daemon = True
        detection_thread.start()
        
        logger.info("Accident detection started")
        
        return jsonify({"status": "started"}), 200
        
    except Exception as e:
        logger.error(f"Failed to start detection: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/stop", methods=["POST"])
def stop_detection():
    """Stop accident detection."""
    global detection_system
    
    if detection_system and detection_system.is_running:
        detection_system.is_running = False
        logger.info("Accident detection stopped")
        return jsonify({"status": "stopped"}), 200
    
    return jsonify({"error": "System not running"}), 400


@app.route("/api/accidents", methods=["GET"])
def get_accidents():
    """Get detected accidents."""
    global detection_system
    
    if detection_system is None:
        return jsonify({"accidents": []}), 200
    
    events = detection_system.accident_detector.get_accident_events()
    
    accidents = []
    for event in events:
        accidents.append({
            "timestamp": event.timestamp.isoformat(),
            "frame_index": event.frame_index,
            "ensemble_score": float(event.ensemble_score),
            "yolo_score": float(event.yolo_score),
            "optical_flow_score": float(event.optical_flow_score),
            "frame_diff_score": float(event.frame_diff_score),
            "speed_analysis_score": float(event.speed_analysis_score),
            "vehicle_count": event.vehicle_count,
            "collision_count": event.collision_count,
            "description": event.description
        })
    
    return jsonify({"accidents": accidents}), 200


@app.route("/api/config", methods=["GET"])
def get_config():
    """Get current configuration."""
    try:
        config = ConfigLoader.load_config()
        return jsonify(config), 200
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/config", methods=["POST"])
def update_config():
    """Update configuration."""
    try:
        data = request.json or {}
        
        config_path = Path(__file__).parent / "config" / "config.yaml"
        
        # Load existing config
        import yaml
        with open(config_path) as f:
            config = yaml.safe_load(f)
        
        # Update with provided data
        def update_nested_dict(d, u):
            for k, v in u.items():
                if isinstance(v, dict):
                    d[k] = update_nested_dict(d.get(k, {}), v)
                else:
                    d[k] = v
            return d
        
        config = update_nested_dict(config, data)
        
        # Save updated config
        with open(config_path, "w") as f:
            yaml.dump(config, f)
        
        logger.info("Configuration updated")
        
        return jsonify({"status": "updated"}), 200
        
    except Exception as e:
        logger.error(f"Failed to update config: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/test-alert", methods=["POST"])
def test_alert():
    """Send test alert."""
    try:
        if detection_system is None:
            from src.alert_system import AlertSystem
            alert_system = AlertSystem()
        else:
            alert_system = detection_system.alert_system
        
        success = alert_system.send_test_alert()
        
        if success:
            return jsonify({"status": "sent"}), 200
        else:
            return jsonify({"error": "Failed to send alert"}), 500
            
    except Exception as e:
        logger.error(f"Failed to send test alert: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({"status": "healthy"}), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {error}")
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    logger.info("Starting Flask API Server...")
    app.run(host="0.0.0.0", port=5000, debug=False)
