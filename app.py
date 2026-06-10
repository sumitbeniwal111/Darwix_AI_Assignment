"""FastAPI web interface for The Empathy Engine."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from empathy_engine import EmotionDetector, Synthesizer, map_emotion_to_voice

app = FastAPI(
  title="The Empathy Engine",
  description="Emotion-aware text-to-speech that gives AI a human voice.",
)

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

app.mount("/audio", StaticFiles(directory=str(OUTPUT_DIR)), name="audio")
templates = Jinja2Templates(directory="templates")

detector = EmotionDetector()
synthesizer = Synthesizer(output_dir=OUTPUT_DIR)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
  return templates.TemplateResponse(request, "index.html", {"result": None})


@app.post("/synthesize", response_class=HTMLResponse)
async def synthesize(request: Request, text: str = Form(...)) -> HTMLResponse:
  text = text.strip()
  if not text:
    return templates.TemplateResponse(
      request,
      "index.html",
      {"result": None, "error": "Please enter some text."},
    )

  emotion_result = detector.detect(text)
  profile = map_emotion_to_voice(emotion_result)
  output_path = await synthesizer.synthesize_async(text, emotion_result, profile)

  result = {
    "text": text,
    "emotion": emotion_result.emotion.value,
    "intensity": round(emotion_result.intensity, 2),
    "confidence": round(emotion_result.confidence, 2),
    "sentiment_scores": emotion_result.sentiment_scores,
    "voice": profile.voice,
    "rate": profile.rate,
    "pitch": profile.pitch,
    "volume": profile.volume,
    "description": profile.description,
    "audio_url": f"/audio/{output_path.name}",
  }

  return templates.TemplateResponse(
    request,
    "index.html",
    {"result": result, "error": None},
  )
