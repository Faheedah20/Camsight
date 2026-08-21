"""Model loading and video-frame inference helpers."""

from typing import Callable

import av
import streamlit as st
from ultralytics import YOLO

from utils.config import MODEL_PATH


@st.cache_resource
def load_model() -> YOLO:
    """Load the configured YOLO model once per Streamlit process."""
    return YOLO(MODEL_PATH)


def make_video_frame_callback(
    model: YOLO,
    confidence: float,
    selected_ids: list[int] | None = None,
) -> Callable[[av.VideoFrame], av.VideoFrame]:
    """Create a WebRTC callback that annotates each incoming video frame."""
    def video_frame_callback(frame: av.VideoFrame) -> av.VideoFrame:
        image = frame.to_ndarray(format="bgr24")
        results = model.predict(
            source=image,
            conf=confidence,
            classes=selected_ids,
            imgsz=320,
            max_det=30,
            device="cpu",
            verbose=False,
        )
        annotated = results[0].plot()
        return av.VideoFrame.from_ndarray(annotated, format="bgr24")

    return video_frame_callback
