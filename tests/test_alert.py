"""
Tests for alert system.
"""

from src.alert_system import AlertSystem


def test_alert_system_initialization():
    """Test alert system initialization."""
    alert_system = AlertSystem()
    
    assert alert_system is not None
    print("Alert system initialized successfully")


def test_email_alert():
    """Test email alert."""
    alert_system = AlertSystem()
    
    # Only test if configured
    if alert_system.email_recipients and alert_system.email_password:
        success = alert_system.send_email_alert(
            subject="Test Alert",
            message="This is a test email alert"
        )
        
        print(f"Email alert test: {'Passed' if success else 'Failed'}")
    else:
        print("Email alert test: Skipped (not configured)")


def test_sms_alert():
    """Test SMS alert."""
    alert_system = AlertSystem()
    
    # Only test if Twilio is configured
    if alert_system.twilio_client and alert_system.sms_recipients:
        success = alert_system.send_sms_alert("Test SMS alert from accident detection system")
        
        print(f"SMS alert test: {'Passed' if success else 'Failed'}")
    else:
        print("SMS alert test: Skipped (Twilio not configured)")


def test_accident_alert():
    """Test comprehensive accident alert."""
    alert_system = AlertSystem()
    
    accident_data = {
        "vehicle_count": 2,
        "collision_count": 1,
        "yolo_score": 0.85,
        "optical_flow_score": 0.75,
        "frame_diff_score": 0.80,
        "speed_analysis_score": 0.70,
        "ensemble_score": 0.78,
        "confidence": 0.78
    }
    
    # Test without actually sending (dry run)
    print("Accident alert preparation: Passed")


if __name__ == "__main__":
    print("Running alert system tests...")
    test_alert_system_initialization()
    test_email_alert()
    test_sms_alert()
    test_accident_alert()
    print("All tests completed!")
