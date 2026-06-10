"""The Empathy Engine — emotion-aware text-to-speech."""

from .detector import EmotionDetector, EmotionResult
from .mapper import VoiceProfile, map_emotion_to_voice
from .synthesizer import Synthesizer

__all__ = [
    "EmotionDetector",
    "EmotionResult",
    "VoiceProfile",
    "map_emotion_to_voice",
    "Synthesizer",
]
