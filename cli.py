#!/usr/bin/env python3
"""CLI for The Empathy Engine."""

from __future__ import annotations

import argparse
import sys

from empathy_engine import EmotionDetector, Synthesizer, map_emotion_to_voice


def main() -> None:
  parser = argparse.ArgumentParser(
    description="The Empathy Engine — emotion-aware text-to-speech",
  )
  parser.add_argument(
    "text",
    nargs="?",
    help="Text to synthesize (or omit to enter interactively)",
  )
  parser.add_argument(
    "-o", "--output",
    help="Output filename (default: auto-generated in output/)",
  )
  parser.add_argument(
    "--show-mapping",
    action="store_true",
    help="Print emotion detection and voice mapping details",
  )
  args = parser.parse_args()

  text = args.text
  if not text:
    text = input("Enter text to synthesize: ").strip()
    if not text:
      print("Error: No text provided.", file=sys.stderr)
      sys.exit(1)

  detector = EmotionDetector()
  result = detector.detect(text)
  profile = map_emotion_to_voice(result)

  if args.show_mapping:
    print(f"\n{'='*50}")
    print("  EMOTION DETECTION RESULT")
    print(f"{'='*50}")
    print(f"  Emotion:    {result.emotion.value}")
    print(f"  Intensity:  {result.intensity:.2f}")
    print(f"  Confidence: {result.confidence:.2f}")
    print(f"  Scores:     {result.sentiment_scores}")
    print(f"\n{'='*50}")
    print("  VOICE PARAMETER MAPPING")
    print(f"{'='*50}")
    print(f"  Voice:      {profile.voice}")
    print(f"  Rate:       {profile.rate}")
    print(f"  Pitch:      {profile.pitch}")
    print(f"  Volume:     {profile.volume}")
    print(f"  Style:      {profile.description}")
    print(f"{'='*50}\n")

  print(f"Detected emotion: {result.emotion.value} (intensity: {result.intensity:.2f})")
  print("Synthesizing speech...")

  synthesizer = Synthesizer()
  output_path = synthesizer.synthesize(text, result, profile, args.output)

  print(f"Audio saved to: {output_path}")


if __name__ == "__main__":
  main()
