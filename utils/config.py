"""
config.py — central place for app-wide constants and settings.

Keeping these separate from app.py and detection.py means you can tweak
the model, defaults, or RTC settings without touching the UI or detection
logic.
"""

from pathlib import Path

from streamlit_webrtc import RTCConfiguration

# ---------- Model ----------
# Path/name of the YOLO model to load.
# - "yolo11n.pt" = nano, fastest, good for real-time on CPU
# - "yolo11s.pt" = small, better accuracy, still reasonably fast
# - "models/your_custom_model.pt" = a fine-tuned model you've trained yourself
MODEL_PATH = str(Path(__file__).resolve().parent.parent / "yolo11n.pt")

# ---------- Detection defaults ----------
DEFAULT_CONFIDENCE = 0.5
MIN_CONFIDENCE = 0.1
MAX_CONFIDENCE = 1.0
CONFIDENCE_STEP = 0.05

# ---------- WebRTC ----------
# STUN server used to help the browser and server find each other over the
# network. If you deploy and users on restrictive networks (corporate
# Wi-Fi, some VPNs) report the video not loading, you'll likely need to
# add a TURN server here as well.
RTC_CONFIGURATION = RTCConfiguration(
    {
        "iceServers": [
            {"urls": ["stun:stun.l.google.com:19302"]},
            {"urls": ["stun:stun1.l.google.com:19302"]},
            {"urls": ["stun:stun.cloudflare.com:3478"]},
        ]
    }
)

WEBRTC_KEY = "camsight"

# ---------- App metadata ----------
APP_TITLE = "CamSight"
APP_ICON = "🎯"
APP_DESCRIPTION = (
    "Detects 80 common object classes (people, cars, animals, etc.) "
    "live from your webcam using YOLO11."
)