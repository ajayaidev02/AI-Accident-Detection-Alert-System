"""
Alert system for sending notifications via email and SMS.
"""

import os
import smtplib
try:
    import pyttsx3
except Exception:
    pyttsx3 = None
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Optional
from twilio.rest import Client
from src.logger import get_logger

logger = get_logger()


class AlertSystem:
    """Alert system for email and SMS notifications."""
    
    def __init__(self):
        """Initialize alert system."""
        # Twilio configuration
        self.twilio_account_sid = os.getenv("TWILIO_ACCOUNT_SID", "")
        self.twilio_auth_token = os.getenv("TWILIO_AUTH_TOKEN", "")
        self.twilio_phone = os.getenv("TWILIO_PHONE_NUMBER", "+1234567890")
        
        self.twilio_client = None
        if self.twilio_account_sid and self.twilio_auth_token:
            try:
                self.twilio_client = Client(self.twilio_account_sid, self.twilio_auth_token)
                logger.info("Twilio client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Twilio: {e}")
        
        # Email configuration
        self.email_sender = os.getenv("EMAIL_SENDER", "accident_alert@system.com")
        self.email_password = os.getenv("EMAIL_PASSWORD", "")
        self.email_recipients = os.getenv("EMAIL_RECIPIENTS", "").split(",")
        self.email_recipients = [e.strip() for e in self.email_recipients if e.strip()]
        
        self.sms_recipients = os.getenv("SMS_RECIPIENTS", "").split(",")
        self.sms_recipients = [p.strip() for p in self.sms_recipients if p.strip()]
        
        logger.info(f"Alert System initialized. Email: {len(self.email_recipients)} recipients, "
                   f"SMS: {len(self.sms_recipients)} recipients")

        # Voice alert (offline TTS)
        self.voice_enabled = os.getenv("VOICE_ALERT_ENABLED", "1") not in ("0", "False", "false")
        self.tts_engine = None
        if self.voice_enabled and pyttsx3 is not None:
            try:
                self.tts_engine = pyttsx3.init()
                # optional: tweak rate and volume
                try:
                    self.tts_engine.setProperty('rate', int(os.getenv('VOICE_RATE', '150')))
                    self.tts_engine.setProperty('volume', float(os.getenv('VOICE_VOLUME', '0.9')))
                except Exception:
                    pass
                logger.info("Voice alert (pyttsx3) initialized")
            except Exception as e:
                logger.error(f"Failed to initialize TTS engine: {e}")
                self.tts_engine = None
        else:
            if self.voice_enabled:
                logger.warning("pyttsx3 not installed; voice alerts disabled")
            self.voice_enabled = False
    
    def send_email_alert(self, subject: str, message: str, 
                        recipients: Optional[List[str]] = None) -> bool:
        """
        Send email alert.
        
        Args:
            subject: Email subject
            message: Email body
            recipients: List of email addresses (uses configured if None)
            
        Returns:
            True if successful
        """
        if recipients is None:
            recipients = self.email_recipients
        
        if not recipients or not self.email_password:
            logger.warning("Email alert skipped: no recipients or password configured")
            return False
        
        try:
            msg = MIMEMultipart()
            msg["From"] = self.email_sender
            msg["To"] = ", ".join(recipients)
            msg["Subject"] = subject
            
            body = f"""
            ACCIDENT ALERT - AUTOMATED DETECTION SYSTEM
            =============================================
            
            Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            
            {message}
            
            Please respond immediately and verify the situation.
            
            ---
            AI Accident Detection & Alert System
            """
            
            msg.attach(MIMEText(body, "plain"))
            
            # Send email (Gmail example)
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(self.email_sender, self.email_password)
                server.send_message(msg)
            
            logger.info(f"Email alert sent to {len(recipients)} recipients")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email alert: {e}")
            return False
    
    def send_sms_alert(self, message: str, recipients: Optional[List[str]] = None) -> bool:
        """
        Send SMS alert using Twilio.
        
        Args:
            message: SMS message
            recipients: List of phone numbers (uses configured if None)
            
        Returns:
            True if successful
        """
        if recipients is None:
            recipients = self.sms_recipients
        
        if not recipients or not self.twilio_client:
            logger.warning("SMS alert skipped: no recipients or Twilio not configured")
            return False
        
        try:
            alert_message = f"""
            [ACCIDENT ALERT] {datetime.now().strftime('%H:%M:%S')}
            {message}
            """
            
            for recipient in recipients:
                self.twilio_client.messages.create(
                    body=alert_message,
                    from_=self.twilio_phone,
                    to=recipient
                )
            
            logger.info(f"SMS alert sent to {len(recipients)} recipients")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send SMS alert: {e}")
            return False
    
    def send_accident_alert(self, accident_data: Dict, 
                           send_email: bool = True, 
                           send_sms: bool = True) -> bool:
        """
        Send comprehensive accident alert.
        
        Args:
            accident_data: Accident detection data
            send_email: Whether to send email
            send_sms: Whether to send SMS
            
        Returns:
            True if at least one notification was sent
        """
        subject = "🚨 VEHICLE ACCIDENT DETECTED - URGENT"
        
        message = f"""
        Location: Highway/Road Location
        Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        Vehicles Involved: {accident_data.get('vehicle_count', '?')}
        Collision Count: {accident_data.get('collision_count', '?')}
        Detection Confidence: {accident_data.get('confidence', 0):.2%}
        
        Algorithm Scores:
        - YOLO Detection: {accident_data.get('yolo_score', 0):.3f}
        - Optical Flow: {accident_data.get('optical_flow_score', 0):.3f}
        - Frame Differencing: {accident_data.get('frame_diff_score', 0):.3f}
        - Speed Analysis: {accident_data.get('speed_analysis_score', 0):.3f}
        - Ensemble Score: {accident_data.get('ensemble_score', 0):.3f}
        
        IMMEDIATE ACTION REQUIRED:
        - Contact emergency services
        - Verify accident location
        - Check for injuries
        """
        
        results = []
        
        if send_email:
            results.append(self.send_email_alert(subject, message))
        
        if send_sms:
            sms_msg = f"ACCIDENT ALERT: {accident_data.get('vehicle_count', '?')} vehicles, " \
                     f"Confidence: {accident_data.get('confidence', 0):.0%}. Emergency response initiated."
            results.append(self.send_sms_alert(sms_msg))

        # Optional voice alert
        if self.voice_enabled and self.tts_engine:
            try:
                short_msg = f"Accident detected. {accident_data.get('vehicle_count', 'multiple')} vehicles. Please check immediately."
                self.send_voice_alert(short_msg)
            except Exception as e:
                logger.error(f"Voice alert failed: {e}")
        
        return any(results)

    def send_voice_alert(self, message: str, blocking: bool = True) -> bool:
        """
        Play a voice alert locally using pyttsx3.

        Args:
            message: The text message to speak.
            blocking: Whether to block until speech finishes.

        Returns:
            True if spoken (or queued) successfully.
        """
        if not self.voice_enabled or not self.tts_engine:
            logger.warning("Voice alert skipped: TTS engine not available")
            return False

        try:
            self.tts_engine.say(message)
            if blocking:
                self.tts_engine.runAndWait()
            else:
                # run in non-blocking mode: start a thread
                import threading
                threading.Thread(target=self.tts_engine.runAndWait, daemon=True).start()
            logger.info("Voice alert played")
            return True
        except Exception as e:
            logger.error(f"Failed to play voice alert: {e}")
            return False
    
    def send_test_alert(self) -> bool:
        """Send test alert to verify configuration."""
        logger.info("Sending test alerts...")
        
        test_subject = "🧪 TEST ALERT - Accident Detection System"
        test_message = "This is a test message from the AI Accident Detection System. All systems operational."
        
        email_ok = self.send_email_alert(test_subject, test_message) if self.email_recipients else True
        sms_ok = self.send_sms_alert("TEST: AI Accident Detection System is operational.") if self.sms_recipients else True
        
        if email_ok and sms_ok:
            logger.info("Test alerts sent successfully")
        
        return email_ok or sms_ok
