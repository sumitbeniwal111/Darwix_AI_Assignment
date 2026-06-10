"""Emotion detection from text using VADER sentiment + keyword heuristics."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


class Emotion(str, Enum):
  HAPPY = "happy"
  FRUSTRATED = "frustrated"
  NEUTRAL = "neutral"
  SURPRISED = "surprised"
  CONCERNED = "concerned"
  INQUISITIVE = "inquisitive"


@dataclass(frozen=True)
class EmotionResult:
  emotion: Emotion
  intensity: float  # 0.0 (mild) to 1.0 (strong)
  confidence: float
  sentiment_scores: dict[str, float]


_SURPRISE_KEYWORDS = frozenset(
  {"wow", "amazing", "incredible", "unbelievable", "shocking", "astonishing", "whoa"}
)
_CONCERN_KEYWORDS = frozenset(
  {"worried", "concerned", "anxious", "nervous", "afraid", "scared", "trouble", "issue", "problem"}
)
_INQUISITIVE_KEYWORDS = frozenset(
  {"how", "what", "why", "when", "where", "which", "could you", "can you", "would you", "?"}
)


class EmotionDetector:
  """Classifies text into emotional categories with intensity scaling."""

  def __init__(self) -> None:
    self._analyzer = SentimentIntensityAnalyzer()

  def detect(self, text: str) -> EmotionResult:
    text_lower = text.lower().strip()
    scores = self._analyzer.polarity_scores(text)
    compound = scores["compound"]

    # Granular keyword overrides (checked before broad sentiment buckets).
    if "?" in text and any(kw in text_lower for kw in _INQUISITIVE_KEYWORDS):
      intensity = min(1.0, 0.4 + text.count("?") * 0.15)
      return EmotionResult(Emotion.INQUISITIVE, intensity, 0.75, scores)

    if any(kw in text_lower for kw in _SURPRISE_KEYWORDS):
      intensity = min(1.0, abs(compound) + 0.3)
      return EmotionResult(Emotion.SURPRISED, intensity, 0.8, scores)

    if any(kw in text_lower for kw in _CONCERN_KEYWORDS):
      intensity = min(1.0, abs(compound) + scores["neg"] * 0.5)
      return EmotionResult(Emotion.CONCERNED, intensity, 0.78, scores)

    if compound >= 0.05:
      emotion = Emotion.HAPPY
      intensity = min(1.0, compound)
      confidence = 0.6 + compound * 0.4
    elif compound <= -0.05:
      emotion = Emotion.FRUSTRATED
      intensity = min(1.0, abs(compound))
      confidence = 0.6 + abs(compound) * 0.4
    else:
      emotion = Emotion.NEUTRAL
      intensity = scores["neu"]
      confidence = 0.7

    return EmotionResult(emotion, intensity, confidence, scores)
