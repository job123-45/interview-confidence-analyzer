"""
AI Interview Coach - Main Entry Point

Real-time gaze tracking, confidence scoring, and interview performance analysis.
Features: blink detection, emotion analysis, video recording, session export.

Controls:
  ESC - Quit
  s   - Show summary
  e   - Export session
  r   - Reset calibration
  v   - Toggle video recording
"""

import time
from typing import Dict, List, Optional

import cv2
import numpy as np

from gaze_tracking import GazeTracker
from scoring import PerformanceScorer
from emotion_detector import EmotionDetector
from utils import (
    VideoRecorder,
    draw_text,
    draw_confidence_bar,
    draw_warning_prompt,
    create_summary_canvas,
    save_session_csv,
    build_export_path,
)


def get_emotion_color(emotion: str) -> tuple:
    """Return RGB color for emotion display."""
    colors = {
        "Confident": (0, 255, 0),
        "Neutral": (255, 255, 255),
        "Concentrated": (255, 255, 0),
        "Anxious": (0, 0, 255),
    }
    return colors.get(emotion, (255, 255, 255))


def should_show_warning(metrics: Dict, gaze_info: Dict) -> Optional[tuple]:
    """Determine if a warning should be shown. Returns (message, color) or None."""
    if not gaze_info.get("face_detected"):
        return ("LOOK AT CAMERA", (0, 0, 255))

    if metrics.get("nervous_events", 0) > 5:
        return ("TOO MANY GAZE BREAKS - MAINTAIN EYE CONTACT", (0, 0, 255))

    if metrics.get("blink_count", 0) > 50:
        return ("HIGH BLINK RATE - RELAX", (0, 165, 255))

    if metrics.get("confidence", 0) < 30:
        return ("LOW CONFIDENCE - BREATHE & FOCUS", (0, 0, 255))

    return None


def draw_live_ui(
    frame: np.ndarray,
    gaze_info: Dict,
    metrics: Dict,
    scorer: PerformanceScorer,
    recording: bool,
) -> None:
    """Draw comprehensive live UI overlay."""
    h, w = frame.shape[:2]

    draw_text(frame, "AI INTERVIEW COACH - LIVE", (10, 30), color=(0, 255, 255), scale=0.9, thickness=2)

    if recording:
        draw_text(frame, "● REC", (w - 100, 30), color=(0, 0, 255), scale=0.8, thickness=2)

    y_offset = 70
    status = gaze_info.get("status", "N/A")
    draw_text(frame, f"Status: {status}", (10, y_offset), scale=0.7)

    y_offset += 35
    draw_text(
        frame,
        f"Direction: {metrics['direction']}",
        (10, y_offset),
        color=(0, 255, 255),
        scale=0.7,
    )

    y_offset += 35
    emotion = metrics.get("emotion", "Neutral")
    emotion_color = get_emotion_color(emotion)
    draw_text(frame, f"Emotion: {emotion}", (10, y_offset), color=emotion_color, scale=0.7)

    y_offset += 35
    draw_text(frame, f"Focus: {metrics['focus_score']}/100", (10, y_offset), scale=0.7)

    y_offset += 35
    draw_text(
        frame,
        f"Blinks: {metrics['blink_count']} (Rate: {scorer.get_blink_rate():.1f}/min)",
        (10, y_offset),
        scale=0.7,
    )

    y_offset += 35
    draw_text(
        frame,
        f"Nervous Events: {metrics['nervous_events']}",
        (10, y_offset),
        color=(0, 165, 255) if metrics["nervous_events"] > 3 else (255, 255, 255),
        scale=0.7,
    )

    y_offset += 35
    draw_text(frame, f"Trend: {metrics['trend']}", (10, y_offset), scale=0.7)

    y_offset += 35
    draw_text(frame, f"FPS: {metrics.get('fps', 0)}", (10, y_offset), scale=0.7)

    if gaze_info.get("head_pose"):
        pose = gaze_info["head_pose"]
        y_offset += 35
        draw_text(
            frame,
            f"Yaw: {pose['yaw']:+.1f}° Pitch: {pose['pitch']:+.1f}° Roll: {pose['roll']:+.1f}°",
            (10, y_offset),
            scale=0.65,
            color=(200, 200, 200),
        )

    draw_confidence_bar(frame, metrics["confidence"], position=(10, h - 60), width=250, height=25)

    warning = should_show_warning(metrics, gaze_info)
    if warning:
        draw_warning_prompt(frame, warning[0], color=warning[1])

    draw_text(
        frame,
        "ESC=quit | s=summary | e=export | r=reset | v=record",
        (10, h - 10),
        scale=0.5,
        color=(150, 150, 150),
    )


def draw_summary_ui(summary: np.ndarray, summary_data: Dict, filepath: Optional[str] = None) -> None:
    """Draw comprehensive summary screen."""
    h, w = summary.shape[:2]
    y_offset = 40

    draw_text(summary, "INTERVIEW PERFORMANCE REPORT", (40, y_offset), color=(0, 255, 255), scale=1.2, thickness=3)

    y_offset += 60
    draw_text(
        summary,
        f"Confidence: {int(summary_data['average_confidence'])} ({summary_data['confidence_state']})",
        (40, y_offset),
        scale=0.9,
        thickness=2,
    )

    y_offset += 40
    draw_text(summary, f"Peak Confidence: {int(summary_data['peak_confidence'])}", (40, y_offset), scale=0.85)

    y_offset += 35
    draw_text(summary, f"Lowest Confidence: {int(summary_data['lowest_confidence'])}", (40, y_offset), scale=0.85)

    y_offset += 35
    draw_text(summary, f"Focus Score: {summary_data['focus_score']}/100", (40, y_offset), scale=0.85)

    y_offset += 35
    draw_text(summary, f"Nervous Events: {summary_data['nervous_events']}", (40, y_offset), scale=0.85)

    y_offset += 35
    draw_text(summary, f"Total Blinks: {summary_data['blink_count']}", (40, y_offset), scale=0.85)

    y_offset += 35
    draw_text(summary, f"Blink Rate: {summary_data['blink_rate']:.1f} blinks/min", (40, y_offset), scale=0.85)

    y_offset += 35
    duration = int(summary_data["session_duration"])
    draw_text(summary, f"Session Duration: {duration // 60}m {duration % 60}s", (40, y_offset), scale=0.85)

    y_offset += 35
    draw_text(summary, f"Average FPS: {summary_data['avg_fps']}", (40, y_offset), scale=0.85)

    y_offset += 35
    draw_text(summary, f"Trend: {summary_data['trend']}", (40, y_offset), scale=0.85)

    y_offset += 35
    draw_text(
        summary,
        f"Dominant Emotion: {summary_data['dominant_emotion']}",
        (40, y_offset),
        color=get_emotion_color(summary_data["dominant_emotion"]),
        scale=0.85,
    )

    y_offset += 50
    suggestion = _get_coaching_suggestion(summary_data)
    draw_text(summary, f"AI Coaching: {suggestion}", (40, y_offset), color=(0, 255, 0), scale=0.95, thickness=2)

    if filepath:
        y_offset += 50
        draw_text(summary, f"Data exported to: {filepath}", (40, y_offset), color=(100, 200, 255), scale=0.7)

    y_offset = h - 30
    draw_text(summary, "Press ESC to close or e to export", (40, y_offset), scale=0.7, color=(150, 150, 150))


def _get_coaching_suggestion(summary_data: Dict) -> str:
    """Generate personalized coaching suggestion."""
    confidence = summary_data["average_confidence"]
    nervous = summary_data["nervous_events"]
    blink_rate = summary_data["blink_rate"]
    emotion = summary_data["dominant_emotion"]

    if confidence >= 75 and nervous <= 2:
        return "Strong performance! Maintain this confidence level."

    if nervous > 5:
        return "Reduce gaze breaks - maintain steady eye contact."

    if blink_rate > 25:
        return "Relax shoulders - your blink rate is high."

    if emotion == "Anxious":
        return "Take deep breaths to calm nerves before speaking."

    if confidence < 50:
        return "Focus on maintaining eye contact and slow down."

    return "Good overall performance. Practice more interviews!"


def main() -> None:
    """Main application loop."""
    gaze_tracker = GazeTracker()
    scorer = PerformanceScorer()
    emotion_detector = EmotionDetector()
    video_recorder = VideoRecorder()
    session_records: List[Dict[str, object]] = []
    export_message = ""
    show_summary = False
    recording = False
    last_frame_time = time.time()
    fps = 0.0

    try:
        gaze_tracker.open_camera()
    except RuntimeError as error:
        print(f"❌ Camera error: {error}")
        return

    print("✅ AI Interview Coach Started")
    print("📹 Recording not started (press 'v' to start)")
    print("💡 Controls: ESC=quit | s=summary | e=export | r=reset | v=record")

    while True:
        if not show_summary:
            frame = gaze_tracker.read_frame()
            if frame is None:
                print("Camera stream ended.")
                break

            current_time = time.time()
            fps = 1.0 / (current_time - last_frame_time + 1e-6)
            last_frame_time = current_time

            gaze_info = gaze_tracker.process_frame(frame)
            emotion = emotion_detector.analyze_face(
                None,
                gaze_info.get("ear", 0),
                gaze_info.get("head_pose"),
            ) if gaze_info.get("head_pose") else "Neutral"

            metrics = scorer.update(
                gaze_info["direction"],
                current_time,
                gaze_info["face_detected"],
                blink_detected=gaze_info.get("blink_detected", False),
                fps=fps,
                emotion=emotion,
            )

            head_pose = gaze_info.get("head_pose", {})
            session_records.append(
                {
                    "timestamp": time.strftime("%H:%M:%S"),
                    "direction": metrics["direction"],
                    "confidence": round(metrics["confidence"], 1),
                    "focus_score": metrics["focus_score"],
                    "nervous_events": metrics["nervous_events"],
                    "blink_count": metrics["blink_count"],
                    "emotion": emotion,
                    "fps": int(fps),
                    "yaw": round(head_pose.get("yaw", 0), 1),
                    "pitch": round(head_pose.get("pitch", 0), 1),
                    "roll": round(head_pose.get("roll", 0), 1),
                }
            )

            draw_live_ui(frame, gaze_info, metrics, scorer, recording)

            if recording:
                video_recorder.write(frame)

            cv2.imshow("AI Interview Coach", frame)

        else:
            summary_data = scorer.get_summary()
            summary_canvas = create_summary_canvas(height=700)
            draw_summary_ui(summary_canvas, summary_data, export_message)
            cv2.imshow("AI Interview Coach", summary_canvas)

        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            if recording:
                filepath = video_recorder.stop()
                recording = False
                print(f"✅ Video saved to: {filepath}")
            break

        if key == ord("s"):
            show_summary = True
            export_message = ""

        if key == ord("e"):
            if session_records:
                export_path = build_export_path()
                save_session_csv(export_path, session_records)
                export_message = f"✅ Exported to {export_path}"
                print(export_message)
            else:
                export_message = "No data to export yet."

        if key == ord("r"):
            gaze_tracker.reset_calibration()
            print("🔄 Calibration reset. Look straight ahead.")

        if key == ord("v"):
            if not recording:
                filepath = video_recorder.start("interview")
                if filepath:
                    recording = True
                    print(f"🎥 Recording started: {filepath}")
                else:
                    print("❌ Failed to start recording.")
            else:
                filepath = video_recorder.stop()
                recording = False
                print(f"✅ Recording saved: {filepath}")

    if recording:
        video_recorder.stop()

    gaze_tracker.release()
    cv2.destroyAllWindows()
    print("✅ Application closed.")


if __name__ == "__main__":
    main()

