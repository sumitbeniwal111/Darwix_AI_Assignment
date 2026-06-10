"""Text-to-speech synthesis with prosody control via edge-tts."""

from __future__ import annotations

import asyncio
import uuid
from pathlib import Path

import edge_tts

from .detector import EmotionResult
from .mapper import VoiceProfile, map_emotion_to_voice
from .text_normalizer import normalize_for_speech


class Synthesizer:
  """Generates emotion-modulated audio files using edge-tts (free, no API key)."""

  def __init__(self, output_dir: str | Path = "output") -> None:
    self.output_dir = Path(output_dir)
    self.output_dir.mkdir(parents=True, exist_ok=True)

  async def synthesize_async(
    self,
    text: str,
    emotion_result: EmotionResult,
    profile: VoiceProfile | None = None,
    filename: str | None = None,
  ) -> Path:
    profile = profile or map_emotion_to_voice(emotion_result)
    speech_text = normalize_for_speech(text)

    if filename is None:
      filename = f"speech_{uuid.uuid4().hex[:8]}.mp3"

    output_path = self.output_dir / filename

    communicate = edge_tts.Communicate(
      speech_text,
      profile.voice,
      rate=profile.rate,
      pitch=profile.pitch,
      volume=profile.volume,
    )
    await communicate.save(str(output_path))

    return output_path

  def synthesize(
    self,
    text: str,
    emotion_result: EmotionResult,
    profile: VoiceProfile | None = None,
    filename: str | None = None,
  ) -> Path:
    """Synchronous wrapper around synthesize_async."""
    return asyncio.run(
      self.synthesize_async(text, emotion_result, profile, filename)
    )
