"""
Utility functions for UI rendering, video recording, and data export.
"""

import csv
import os
import time
from typing import Dict, List, Optional

import cv2
import numpy as np


class VideoRecorder:
    """Handle video recording of sessions."""

    def __init__(self, output_path: str = "exports", fps: int = 30, frame_size: tuple = (640, 480)) -> None:
        """Initialize video recorder."""
        self.output_path = output_path
        self.fps = fps
        self.frame_size = frame_size
        self.video_writer: Optional[cv2.VideoWriter] = None
        self.is_recording = False
        self.filepath: Optional[str] = None

    def start(self, prefix: str = "session") -> str:
        """Start recording."""
        os.makedirs(self.output_path, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        self.filepath = os.path.join(self.output_path, f"{prefix}_{timestamp}.mp4")

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        self.video_writer = cv2.VideoWriter(self.filepath, fourcc, self.fps, self.frame_size)

        if self.video_writer.isOpened():
            self.is_recording = True
            return self.filepath
        return ""

    def write(self, frame: np.ndarray) -> None:
        """Write frame to video."""
        if self.is_recording and self.video_writer:
            resized = cv2.resize(frame, self.frame_size)
            self.video_writer.write(resized)

    def stop(self) -> Optional[str]:
        """Stop recording and return filepath."""
        if self.video_writer:
            self.video_writer.release()
            self.is_recording = False
        return self.filepath


def draw_text(
    frame: np.ndarray,
    text: str,
    position: tuple,
    color: tuple = (255, 255, 255),
    scale: float = 0.7,
    thickness: int = 2,
) -> None:
    """Draw text on frame with consistent styling."""
    cv2.putText(
        frame,
        text,
        position,
        cv2.FONT_HERSHEY_SIMPLEX,
        scale,
        color,
        thickness,
        cv2.LINE_AA,
    )


def draw_confidence_bar(
    frame: np.ndarray,
    confidence: float,
    position: tuple = (20, 450),
    width: int = 300,
    height: int = 30,
) -> None:
    """Draw a visual confidence progress bar."""
    x, y = position
    percentage = min(100, max(0, confidence))
    filled_width = int((percentage / 100.0) * width)

    # Background
    cv2.rectangle(frame, (x, y), (x + width, y + height), (50, 50, 50), -1)

    # Filled portion (color based on confidence)
    if percentage >= 75:
        color = (0, 255, 0)  # Green
    elif percentage >= 50:
        color = (0, 255, 255)  # Yellow
    else:
        color = (0, 0, 255)  # Red

    cv2.rectangle(frame, (x, y), (x + filled_width, y + height), color, -1)

    # Border
    cv2.rectangle(frame, (x, y), (x + width, y + height), (255, 255, 255), 2)

    # Percentage text
    text = f"{int(percentage)}%"
    draw_text(frame, text, (x + width + 10, y + height - 5), scale=0.6)


def draw_warning_prompt(frame: np.ndarray, message: str, color: tuple = (0, 0, 255)) -> None:
    """Draw a warning message at the top of the frame."""
    h, w = frame.shape[:2]
    draw_text(frame, message, (w // 2 - 100, 40), color=color, scale=1.0, thickness=2)


def create_summary_canvas(width: int = 1100, height: int = 700, color: tuple = (30, 30, 30)) -> np.ndarray:
    """Create a blank canvas for summary screen."""
    return np.full((height, width, 3), color, dtype=np.uint8)


def save_session_csv(filepath: str, rows: List[Dict[str, object]]) -> str:
    """Save session data to CSV with all metrics."""
    folder = os.path.dirname(filepath)
    if folder:
        os.makedirs(folder, exist_ok=True)

    fieldnames = [
        "timestamp",
        "direction",
        "confidence",
        "focus_score",
        "nervous_events",
        "blink_count",
        "emotion",
        "fps",
        "yaw",
        "pitch",
        "roll",
    ]

    with open(filepath, mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})

    return filepath


def build_export_path(prefix: str = "interview_session") -> str:
    """Generate timestamped export path."""
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    return os.path.join("exports", f"{prefix}_{timestamp}.csv")
