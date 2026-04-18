from collections import Counter, deque
from dataclasses import dataclass, field
from typing import Deque, Dict, Optional


@dataclass
class PerformanceScorer:
    """
    Comprehensive interview performance metrics tracker.
    
    Tracks: Focus & confidence, blink rate, nervous gaze breaks,
    session duration, FPS, emotional states.
    """

    focus_score: int = 100
    nervous_events: int = 0
    blink_count: int = 0
    peak_confidence: float = 0.0
    lowest_confidence: float = 100.0
    direction_history: Deque[str] = field(default_factory=lambda: deque(maxlen=5))
    confidence_history: Deque[float] = field(default_factory=lambda: deque(maxlen=120))
    fps_history: Deque[float] = field(default_factory=lambda: deque(maxlen=30))
    emotion_history: Deque[str] = field(default_factory=lambda: deque(maxlen=60))
    gaze_break_start: Optional[float] = None
    break_counted: bool = False
    session_start_time: float = field(default_factory=__import__('time').time)

    CONF_HIGH: int = 75
    CONF_MODERATE: int = 50
    BREAK_DURATION_SECONDS: float = 2.5

    def update(
        self,
        direction: str,
        current_time: float,
        face_detected: bool,
        blink_detected: bool = False,
        fps: float = 0.0,
        emotion: str = "Neutral",
    ) -> Dict[str, object]:
        """Update metrics for current frame."""
        if not face_detected:
            self._decay_focus_when_missing_face()
            return self._build_metrics(direction, fps, emotion)

        if blink_detected:
            self.blink_count += 1

        self.direction_history.append(direction)
        stable_direction = Counter(self.direction_history).most_common(1)[0][0] if self.direction_history else "CENTER"

        if stable_direction == "CENTER":
            self.focus_score = min(100, self.focus_score + 2)
            self._register_gaze_return(current_time)
        else:
            self.focus_score = max(0, self.focus_score - 2)
            self._track_gaze_break(current_time)

        confidence = self._compute_confidence()
        self.confidence_history.append(confidence)
        self.peak_confidence = max(self.peak_confidence, confidence)
        self.lowest_confidence = min(self.lowest_confidence, confidence)

        if fps > 0:
            self.fps_history.append(fps)

        self.emotion_history.append(emotion)

        return self._build_metrics(stable_direction, fps, emotion)

    def _compute_confidence(self) -> float:
        return 0.6 * self.focus_score + 0.4 * 80

    def _decay_focus_when_missing_face(self) -> None:
        self.focus_score = max(0, self.focus_score - 1)
        self._clear_current_break()

    def _track_gaze_break(self, current_time: float) -> None:
        if self.gaze_break_start is None:
            self.gaze_break_start = current_time
            self.break_counted = False

    def _register_gaze_return(self, current_time: float) -> None:
        if self.gaze_break_start is None:
            return

        if (
            current_time - self.gaze_break_start > self.BREAK_DURATION_SECONDS
            and not self.break_counted
        ):
            self.nervous_events += 1
            self.break_counted = True

        if current_time - self.gaze_break_start > self.BREAK_DURATION_SECONDS:
            self.gaze_break_start = None

    def _clear_current_break(self) -> None:
        self.gaze_break_start = None
        self.break_counted = False

    def _build_metrics(self, direction: str, fps: float = 0.0, emotion: str = "Neutral") -> Dict[str, object]:
        return {
            "focus_score": self.focus_score,
            "confidence": (
                self.confidence_history[-1]
                if self.confidence_history
                else self._compute_confidence()
            ),
            "confidence_state": self.get_confidence_state(),
            "trend": self.get_confidence_trend(),
            "direction": direction,
            "nervous_events": self.nervous_events,
            "blink_count": self.blink_count,
            "fps": int(fps) if fps > 0 else 0,
            "emotion": emotion,
        }

    def get_confidence_state(self) -> str:
        if not self.confidence_history:
            return "LOW"
        current = self.confidence_history[-1]
        if current >= self.CONF_HIGH:
            return "HIGH"
        if current >= self.CONF_MODERATE:
            return "MODERATE"
        return "LOW"

    def get_confidence_trend(self) -> str:
        if len(self.confidence_history) < 2:
            return "STABLE"

        delta = self.confidence_history[-1] - self.confidence_history[0]
        if delta > 5:
            return "IMPROVING ↑"
        if delta < -5:
            return "DECLINING ↓"
        return "STABLE →"

    def get_session_duration(self) -> float:
        """Get session duration in seconds."""
        import time
        return time.time() - self.session_start_time

    def get_blink_rate(self) -> float:
        """Get blink rate (blinks per minute)."""
        duration_minutes = self.get_session_duration() / 60.0
        if duration_minutes < 0.1:
            return 0.0
        return self.blink_count / duration_minutes

    def get_summary(self) -> Dict[str, object]:
        return {
            "average_confidence": self._average_confidence(),
            "peak_confidence": self.peak_confidence,
            "lowest_confidence": self.lowest_confidence,
            "focus_score": self.focus_score,
            "nervous_events": self.nervous_events,
            "blink_count": self.blink_count,
            "blink_rate": self.get_blink_rate(),
            "session_duration": self.get_session_duration(),
            "avg_fps": int(sum(self.fps_history) / len(self.fps_history)) if self.fps_history else 0,
            "confidence_state": self.get_confidence_state(),
            "trend": self.get_confidence_trend(),
            "dominant_emotion": self._get_dominant_emotion(),
        }

    def _average_confidence(self) -> float:
        if not self.confidence_history:
            return self._compute_confidence()
        return sum(self.confidence_history) / len(self.confidence_history)

    def get_session_duration(self) -> float:
        """Get session duration in seconds."""
        import time
        return time.time() - getattr(self, 'session_start_time', time.time())

    def get_blink_rate(self) -> float:
        """Get blink rate (blinks per minute)."""
        duration_minutes = self.get_session_duration() / 60.0
        if duration_minutes < 0.1:
            return 0.0
        return self.blink_count / duration_minutes

    def _get_dominant_emotion(self) -> str:
        """Get most common emotion in session."""
        if not hasattr(self, 'emotion_history') or not self.emotion_history:
            return "Neutral"
        return Counter(self.emotion_history).most_common(1)[0][0]

