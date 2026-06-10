# The Empathy Engine

> **Challenge 1: Giving AI a Human Voice**

A Python service that detects emotion in text and dynamically adjusts speech synthesis — rate, pitch, and volume — to produce expressive, human-like audio instead of flat, robotic TTS.

---

## Quick Start

```bash
# 1. Clone and enter the project
git clone <your-repo-url>
cd ai-agent

# 2. Create a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the web UI
uvicorn app:app --reload
```

Open **http://127.0.0.1:8000**, paste your text, and click **Synthesize Speech**.

No API keys or `.env` file required.

---

## What It Does

```
User Text  →  Emotion Detection  →  Voice Mapping  →  Text Normalization  →  Audio (.mp3)
                  (VADER)           (rate/pitch/       (abbreviations,
                                     volume)            symbols, etc.)
```

1. **Analyze** the input text and classify its emotional tone.
2. **Map** the detected emotion to vocal parameters (speed, pitch, loudness).
3. **Normalize** abbreviations and symbols so speech sounds natural.
4. **Synthesize** neural-voice audio and return a playable `.mp3` file.

---

## Requirements Coverage

| Requirement | Status | How |
|---|---|---|
| Text input | Done | CLI or web UI |
| Emotion detection (3+ categories) | Done | 6 categories via VADER + keyword heuristics |
| Vocal parameter modulation (2+) | Done | Rate, pitch, and volume |
| Emotion-to-voice mapping | Done | Configurable profiles in `mapper.py` |
| Audio output | Done | `.mp3` saved to `output/` |

### Bonus Features

| Feature | Status |
|---|---|
| Granular emotions (surprised, concerned, inquisitive) | Done |
| Intensity scaling | Done |
| Web interface with audio player | Done |
| Text normalization for natural speech | Done |

---

## Usage

### Web Interface (recommended)

```bash
uvicorn app:app --reload
```

- Paste or type text in the textarea
- Use the example buttons to try different emotions
- View detected emotion, intensity, and voice parameters
- Play the generated audio inline

### Command Line

```bash
# Interactive — prompts for text
python cli.py

# Direct input
python cli.py "I am so happy about this amazing news!"

# Show full detection + mapping details
python cli.py "I am frustrated with this service." --show-mapping

# Custom output filename
python cli.py "Hello, how can I help you?" -o greeting.mp3
```

---

## Tech Stack

| Layer | Tool | Cost |
|---|---|---|
| Emotion detection | [VADER Sentiment](https://github.com/cjhutto/vader_sentiment) | Free, runs offline |
| Text-to-speech | [edge-tts](https://github.com/rany2/edge-tts) (Microsoft neural voices) | Free, no API key |
| Web framework | FastAPI + Uvicorn + Jinja2 | Free |

**No paid APIs.** VADER runs locally. edge-tts uses Microsoft's free neural TTS endpoint and only needs an internet connection — no account or billing.

---

## Design Choices

### 1. Emotion Detection

A two-layer approach in `empathy_engine/detector.py`:

**Layer 1 — VADER Sentiment Analyzer**

Lexicon and rule-based model tuned for social media text. Uses the compound score for primary classification:

| Compound Score | Emotion |
|---|---|
| `>= 0.05` | Happy |
| `<= -0.05` | Frustrated |
| Otherwise | Neutral |

**Layer 2 — Keyword Heuristics**

Overrides broad sentiment when specific patterns appear:

| Pattern | Emotion |
|---|---|
| `?` + interrogative words (how, what, why…) | Inquisitive |
| wow, incredible, unbelievable… | Surprised |
| worried, concerned, anxious… | Concerned |

**Intensity** (0.0–1.0) comes from the magnitude of the compound score or keyword relevance. Stronger emotion → stronger vocal changes.

### 2. Emotion-to-Voice Mapping

Defined in `empathy_engine/mapper.py`. Each emotion has a base profile:

| Emotion | Rate | Pitch | Volume | Voice | Why |
|---|---|---|---|---|---|
| Happy | +15% | +8Hz | +10% | JennyNeural | Faster, brighter — enthusiasm |
| Frustrated | -12% | -6Hz | +5% | GuyNeural | Slower, lower — calm patience |
| Neutral | +0% | +0Hz | +0% | AriaNeural | Natural baseline |
| Surprised | +25% | +15Hz | +15% | JennyNeural | Rapid, elevated — excitement |
| Concerned | -8% | -4Hz | -5% | AriaNeural | Soft, gentle — empathy |
| Inquisitive | +5% | +6Hz | +0% | AriaNeural | Rising intonation — curiosity |

**Intensity scaling** multiplies each parameter. Example: mild happy (`intensity = 0.3`) → `rate = +4%`; ecstatic happy (`intensity = 1.0`) → `rate = +15%`.

### 3. Text Normalization

Before synthesis, `empathy_engine/text_normalizer.py` cleans the input so TTS does not read symbols or abbreviations literally:

| Input | Spoken as |
|---|---|
| `comms` | communications |
| `ASAP` | as soon as possible |
| `&` | and |
| `%` | percent |
| `!!!` | ! (collapsed) |
| `(note)` | note (parentheses removed) |
| `*`, `_`, `` ` `` | stripped |

Emotion is conveyed through prosody (rate, pitch, volume) — not inline markup tags — which keeps output natural and avoids TTS reading XML aloud.

---

## Try These Examples

| Text | Expected Emotion | What You'll Hear |
|---|---|---|
| "This is the best news ever!" | Happy (high) | Fast, bright, energetic |
| "I am frustrated with this terrible service." | Frustrated | Slow, low, steady |
| "Your order will arrive in 3-5 days." | Neutral | Natural conversational pace |
| "Wow! That is absolutely incredible!" | Surprised | Rapid, high-pitched |
| "I am worried about my account security." | Concerned | Soft, gentle, measured |
| "How can I reset my password?" | Inquisitive | Engaged, curious tone |
| "Check the comms team ASAP!" | Happy | Abbreviations expanded naturally |

---

## Project Structure

```
ai-agent/
├── app.py                        # FastAPI web application
├── cli.py                        # Command-line interface
├── requirements.txt
├── README.md
├── empathy_engine/
│   ├── __init__.py
│   ├── detector.py               # Emotion detection (VADER + heuristics)
│   ├── mapper.py                 # Emotion → voice parameter mapping
│   ├── synthesizer.py            # edge-tts audio generation
│   └── text_normalizer.py        # Abbreviation & symbol cleanup
├── templates/
│   └── index.html                # Web UI
└── output/                       # Generated audio (gitignored)
```

---

## Troubleshooting

| Problem | Solution |
|---|---|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| Port 8000 in use | Use `uvicorn app:app --reload --port 8001` |
| No audio generated | Check internet connection (edge-tts needs network) |
| Page shows 500 error | Make sure you run `uvicorn` from the project root (`ai-agent/`) |
| TTS sounds weird on symbols | Text normalizer handles most cases; add more abbreviations in `text_normalizer.py` |

---

## Prerequisites

- Python 3.10+
- Internet connection (for edge-tts synthesis only)
- No API keys, no `.env` file

---

## License

MIT
