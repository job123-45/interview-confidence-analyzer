"""
Gaze tracking and head pose estimation module using MediaPipe Face Mesh.
Includes blink detection and calibration management.
"""

import cv2
import mediapipe as mp
import numpy as np
from collections import deque
from typing import Deque, Dict, Optional


class GazeTracker:
    """
    Real-time gaze direction tracking and head pose estimation.
    
    Features:
    - Calibration-based gaze direction detection (LEFT/CENTER/RIGHT)
    - Head pose estimation (yaw, pitch, roll)
    - Blink detection using Eye Aspect Ratio (EAR)
    - Smoothing for stable real-time tracking
    """

    # MediaPipe face mesh landmark indices
    LEFT_IRIS = 473
    RIGHT_IRIS = 468
    LEFT_EYE_LEFT = 33
    LEFT_EYE_RIGHT = 133
    RIGHT_EYE_LEFT = 362
    RIGHT_EYE_RIGHT = 263
    NOSE_TIP = 1

    # Blink detection thresholds
    EAR_THRESHOLD = 0.2
    CONSECUTIVE_FRAMES = 2

    def __init__(
        self,
        camera_index: int = 0,
        calibration_frames: int = 30,
        smoothing_window: int = 10,
        horizontal_threshold: float = 0.02,
    ) -> None:
        """Initialize the gaze tracker."""
        self.camera_index = camera_index
        self.calibration_frames = calibration_frames
        self.smoothing_window = smoothing_window
        self.horizontal_threshold = horizontal_threshold

        self.cap: Optional[cv2.VideoCapture] = None
        self.face_mesh = mp.solutions.face_mesh.FaceMesh(
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

        self.calibrated = False
        self.calibration_data: Deque[np.ndarray] = deque(maxlen=calibration_frames)
        self.baseline: Optional[np.ndarray] = None
        self.gaze_history: Deque[np.ndarray] = deque(maxlen=smoothing_window)

        self.blink_count = 0
        self.ear_history: Deque[float] = deque(maxlen=5)
        self.eyes_closed_frames = 0

    def open_camera(self) -> None:
        """Open camera and validate stream availability."""
        self.cap = cv2.VideoCapture(self.camera_index)
        if not self.cap.isOpened():
            raise RuntimeError(f"Unable to open camera at index {self.camera_index}")

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)

    def release(self) -> None:
        """Release camera and MediaPipe resources."""
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        self.face_mesh.close()

    def read_frame(self) -> Optional[np.ndarray]:
        """Read single frame from camera."""
        if self.cap is None:
            return None
        success, frame = self.cap.read()
        return frame if success else None

    def reset_calibration(self) -> None:
        """Reset calibration state."""
        self.calibrated = False
        self.calibration_data.clear()
        self.baseline = None
        self.gaze_history.clear()

    def process_frame(self, frame: np.ndarray) -> Dict:
        """Process a frame for gaze, head pose, and blink detection."""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)

        if not results.multi_face_landmarks:
            return {
                "face_detected": False,
                "calibrated": self.calibrated,
                "direction": "CENTER",
                "head_pose": None,
                "blink_detected": False,
                "ear": 0.0,
                "status": "No face detected",
            }

        face = results.multi_face_landmarks[0].landmark
        h, w = frame.shape[:2]

        right_iris = self._landmark_to_pixel(face[self.RIGHT_IRIS], w, h)
        right_left = self._landmark_to_pixel(face[self.LEFT_EYE_LEFT], w, h)
        right_right = self._landmark_to_pixel(face[self.LEFT_EYE_RIGHT], w, h)

        left_iris = self._landmark_to_pixel(face[self.LEFT_IRIS], w, h)
        left_left = self._landmark_to_pixel(face[self.RIGHT_EYE_LEFT], w, h)
        left_right = self._landmark_to_pixel(face[self.RIGHT_EYE_RIGHT], w, h)

        right_eye_center = (right_left + right_right) / 2
        left_eye_center = (left_left + left_right) / 2

        gaze_vector = ((right_iris - right_eye_center) + (left_iris - left_eye_center)) / 2
        eye_width = (
            np.linalg.norm(right_right - right_left)
            + np.linalg.norm(left_right - left_left)
        ) / 2

        normalized_gaze = gaze_vector / max(eye_width, 1e-6)
        self.gaze_history.append(normalized_gaze)
        smoothed_gaze = np.mean(self.gaze_history, axis=0)

        ear = self._compute_ear(right_left, right_right, right_iris,
                                 left_left, left_right, left_iris)
        blink_detected = self._detect_blink(ear)

        if not self.calibrated:
            self.calibration_data.append(smoothed_gaze)
            if len(self.calibration_data) >= self.calibration_frames:
                self.baseline = np.mean(np.vstack(self.calibration_data), axis=0)
                self.calibrated = True
            return {
                "face_detected": True,
                "calibrated": False,
                "direction": "CENTER",
                "head_pose": self._estimate_head_pose(face, w, h),
                "blink_detected": False,
                "ear": ear,
                "status": "Calibrating gaze",
            }

        direction = self._map_gaze_to_direction(smoothed_gaze)
        return {
            "face_detected": True,
            "calibrated": True,
            "direction": direction,
            "head_pose": self._estimate_head_pose(face, w, h),
            "blink_detected": blink_detected,
            "ear": ear,
            "status": "Tracking",
            "gaze_vector": smoothed_gaze,
        }

    def _landmark_to_pixel(self, landmark: object, width: int, height: int) -> np.ndarray:
        """Convert normalized landmark to pixel coordinates."""
        return np.array([landmark.x * width, landmark.y * height], dtype=np.float32)

    def _compute_ear(self, eye_left: np.ndarray, eye_right: np.ndarray, iris: np.ndarray,
                      other_left: np.ndarray, other_right: np.ndarray, other_iris: np.ndarray) -> float:
        """Compute Eye Aspect Ratio (EAR) for blink detection."""
        d_vertical_1 = np.linalg.norm(eye_left - iris)
        d_vertical_2 = np.linalg.norm(eye_right - iris)
        d_horizontal = np.linalg.norm(eye_left - eye_right)
        ear_1 = (d_vertical_1 + d_vertical_2) / (2.0 * d_horizontal) if d_horizontal > 0 else 0

        d_vertical_3 = np.linalg.norm(other_left - other_iris)
        d_vertical_4 = np.linalg.norm(other_right - other_iris)
        d_horizontal_2 = np.linalg.norm(other_left - other_right)
        ear_2 = (d_vertical_3 + d_vertical_4) / (2.0 * d_horizontal_2) if d_horizontal_2 > 0 else 0

        return (ear_1 + ear_2) / 2.0

    def _detect_blink(self, ear: float) -> bool:
        """Detect blink based on EAR threshold."""
        self.ear_history.append(ear)

        if ear < self.EAR_THRESHOLD:
            self.eyes_closed_frames += 1
        else:
            if self.eyes_closed_frames >= self.CONSECUTIVE_FRAMES:
                self.blink_count += 1
                self.eyes_closed_frames = 0
                return True
            self.eyes_closed_frames = 0

        return False

    def _map_gaze_to_direction(self, gaze_vector: np.ndarray) -> str:
        """Map gaze vector to direction (LEFT/CENTER/RIGHT)."""
        if self.baseline is None:
            return "CENTER"

        dx = gaze_vector[0] - self.baseline[0]
        if abs(dx) <= self.horizontal_threshold:
            return "CENTER"
        return "LEFT" if dx < 0 else "RIGHT"

    def _estimate_head_pose(self, face, width: int, height: int) -> Dict[str, float]:
        """Estimate head pose angles from facial landmarks."""
        nose = self._landmark_to_pixel(face[self.NOSE_TIP], width, height)
        left_eye = self._landmark_to_pixel(face[self.LEFT_EYE_LEFT], width, height)
        right_eye = self._landmark_to_pixel(face[self.RIGHT_EYE_RIGHT], width, height)

        eye_center = (left_eye + right_eye) / 2
        eye_vector = right_eye - left_eye
        base_distance = max(np.linalg.norm(eye_vector), 1e-6)

        yaw = float(np.clip((nose[0] - eye_center[0]) / base_distance * 20, -30, 30))
        pitch = float(np.clip((nose[1] - eye_center[1]) / base_distance * 20, -30, 30))
        roll = float(np.clip((right_eye[1] - left_eye[1]) / base_distance * 120, -30, 30))

        return {"yaw": yaw, "pitch": pitch, "roll": roll}
