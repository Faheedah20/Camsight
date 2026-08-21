from pathlib import Path
import tempfile

import streamlit as st
from aiortc.contrib.media import MediaRecorder
from streamlit_webrtc import webrtc_streamer, WebRtcMode

from utils.config import (
    APP_TITLE,
    APP_ICON,
    APP_DESCRIPTION,
    DEFAULT_CONFIDENCE,
    MIN_CONFIDENCE,
    MAX_CONFIDENCE,
    CONFIDENCE_STEP,
    RTC_CONFIGURATION,
    WEBRTC_KEY,
)
from utils.detection import load_model, make_video_frame_callback

# ---------- Page config ----------
st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout="wide")

st.title(f"{APP_ICON} {APP_TITLE} — Real-Time Object Detection")
st.write(APP_DESCRIPTION)

# ---------- Load model (cached so it only loads once) ----------
model = load_model()

# ---------- Sidebar controls ----------
st.sidebar.header("Settings")

confidence = st.sidebar.slider(
    "Confidence threshold",
    MIN_CONFIDENCE,
    MAX_CONFIDENCE,
    DEFAULT_CONFIDENCE,
    CONFIDENCE_STEP,
)

all_classes = model.names  # dict {id: name}
class_names = list(all_classes.values())

selected_classes = st.sidebar.multiselect(
    "Filter classes (leave empty = detect all)",
    options=class_names,
    default=[],
)

# Map selected names back to class IDs for the model
selected_ids = None
if selected_classes:
    selected_ids = [k for k, v in all_classes.items() if v in selected_classes]

st.sidebar.markdown("---")
st.sidebar.caption("Model: YOLO11n (nano) — pretrained on COCO dataset, 80 classes.")

# ---------- WebRTC video stream ----------
video_frame_callback = make_video_frame_callback(model, confidence, selected_ids)
recording_path = Path(tempfile.gettempdir()) / "camsight-recording.mp4"


def create_recorder() -> MediaRecorder:
    return MediaRecorder(str(recording_path))

streamer_context = webrtc_streamer(
    key=WEBRTC_KEY,
    mode=WebRtcMode.SENDRECV,
    rtc_configuration=RTC_CONFIGURATION,
    video_frame_callback=video_frame_callback,
    out_recorder_factory=create_recorder,
    media_stream_constraints={
        "video": {"facingMode": {"ideal": "user"}},
        "audio": False,
    },
    video_html_attrs={"controls": True, "playsinline": True},
    async_processing=True,
)

if recording_path.exists() and not streamer_context.state.playing:
    st.download_button(
        "Download recording",
        data=recording_path.read_bytes(),
        file_name="camsight-recording.mp4",
        mime="video/mp4",
    )

st.markdown("---")
st.caption(
    "Click START to use the front camera. Stop the stream when finished, then download the processed recording."
)