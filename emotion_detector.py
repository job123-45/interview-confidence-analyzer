"""
Emotion detection module using lightweight facial landmarks analysis.
Detects basic emotional states without heavy ML models.
"""

from typing import Dict, Optional


class EmotionDetector:
    """
    Lightweight emotion detection based on facial landmarks.
    Detects: Neutral, Confident, Anxious, Concentrated
    """

    def __init__(self) -> None:
        """Initialize emotion detector."""
        self.emotion_history = []

    def analyze_face(self, face, ear: float, head_pose: Optional[Dict[str, float]]) -> str:
        """
        Analyze facial landmarks and EAR to determine emotional state.
        
        Args:
            face: MediaPipe face landmarks
            ear: Eye Aspect Ratio
            head_pose: Head pose angles
            
        Returns:
            Emotion state string
        """
        if not head_pose or not face:
            return "Neutral"

        # High pitch (looking down) + low EAR = Concentrated/Thinking
        if head_pose["pitch"] > 10 and ear < 0.3:
            return "Concentrated"

        # High roll or yaw + normal EAR = Nervous
        if abs(head_pose["yaw"]) > 15 or abs(head_pose["roll"]) > 10:
            return "Anxious"

        # Low pitch (looking straight) + normal EAR = Confident
        if abs(head_pose["pitch"]) < 8 and abs(head_pose["yaw"]) < 10:
            return "Confident"

        return "Neutral"

    def get_emotion_level(self, emotion: str) -> int:
        """Map emotion to numeric confidence level (0-100)."""
        mapping = {
            "Confident": 80,
            "Neutral": 60,
            "Concentrated": 50,
            "Anxious": 30,
        }
        return mapping.get(emotion, 50)
