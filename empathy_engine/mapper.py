"""Maps detected emotions to vocal parameters for TTS synthesis."""

from __future__ import annotations

from dataclasses import dataclass

from .detector import Emotion, EmotionResult


@dataclass(frozen=True)
class VoiceProfile:
  """Vocal parameters for edge-tts SSML prosody."""

  rate: str  # e.g. "+20%", "-10%"
  pitch: str  # e.g. "+5Hz", "-8Hz"
  volume: str  # e.g. "+10%", "-5%"
  voice: str  # edge-tts voice name
  description: str


# Base profiles per emotion — intensity scales the deviation from neutral.
_BASE_PROFILES: dict[Emotion, VoiceProfile] = {
  Emotion.HAPPY: VoiceProfile(
    rate="+15%",
    pitch="+8Hz",
    volume="+10%",
    voice="en-US-JennyNeural",
    description="Warm, upbeat delivery with slightly faster pace and higher pitch.",
  ),
  Emotion.FRUSTRATED: VoiceProfile(
    rate="-12%",
    pitch="-6Hz",
    volume="+5%",
    voice="en-US-GuyNeural",
    description="Slower, lower-pitched tone conveying patience and understanding.",
  ),
  Emotion.NEUTRAL: VoiceProfile(
    rate="+0%",
    pitch="+0Hz",
    volume="+0%",
    voice="en-US-AriaNeural",
    description="Balanced, clear delivery at a natural conversational pace.",
  ),
  Emotion.SURPRISED: VoiceProfile(
    rate="+25%",
    pitch="+15Hz",
    volume="+15%",
    voice="en-US-JennyNeural",
    description="Energetic, elevated pitch reflecting excitement and wonder.",
  ),
  Emotion.CONCERNED: VoiceProfile(
    rate="-8%",
    pitch="-4Hz",
    volume="-5%",
    voice="en-US-AriaNeural",
    description="Gentle, measured pace with softer volume for empathy.",
  ),
  Emotion.INQUISITIVE: VoiceProfile(
    rate="+5%",
    pitch="+6Hz",
    volume="+0%",
    voice="en-US-AriaNeural",
    description="Engaged, slightly rising intonation for curious questioning.",
  ),
}


def _scale_percent(base: str, intensity: float) -> str:
  """Scale a percentage string by intensity (0–1)."""
  if base.endswith("%"):
    value = int(base.replace("%", "").replace("+", ""))
    scaled = int(value * intensity)
    return f"{'+' if scaled >= 0 else ''}{scaled}%"
  return base


def _scale_hz(base: str, intensity: float) -> str:
  """Scale a Hz string by intensity (0–1)."""
  if base.endswith("Hz"):
    value = int(base.replace("Hz", "").replace("+", ""))
    scaled = int(value * intensity)
    return f"{'+' if scaled >= 0 else ''}{scaled}Hz"
  return base


def map_emotion_to_voice(result: EmotionResult) -> VoiceProfile:
  """
  Map an EmotionResult to a VoiceProfile.

  Intensity scaling: a mild "happy" (intensity 0.2) gets subtle modulation,
  while "This is the best news ever!" (intensity ~1.0) gets full modulation.
  """
  base = _BASE_PROFILES[result.emotion]
  intensity = max(0.15, result.intensity)  # floor so even mild emotions are audible

  return VoiceProfile(
    rate=_scale_percent(base.rate, intensity),
    pitch=_scale_hz(base.pitch, intensity),
    volume=_scale_percent(base.volume, intensity),
    voice=base.voice,
    description=base.description,
  )
