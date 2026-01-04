#!/usr/bin/env python
"""
Quick test for voice alerts using AlertSystem.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.alert_system import AlertSystem

if __name__ == "__main__":
    a = AlertSystem()
    ok = a.send_voice_alert("This is a test alert from the AI Accident Detection system.", blocking=True)
    print("Voice alert sent:", ok)
