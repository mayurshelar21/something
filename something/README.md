# YouTube Short Generator (Python)

Generates a **YouTube Shorts MP4** (9:16) + **SRT captions** from a **topic or script**.

## What it supports
- **Topic → script placeholder** (heuristic). You can also pass your own `--script`.
- **Voice-over**
  - `--voice-mode fallback` uses **pyttsx3** (offline-ish, works on many Windows setups).
  - `--voice-mode your_voice` is a plug-in point (voice cloning backend not implemented in this runnable template).
- **Visuals**: generated locally (background + text overlays). This avoids copyright issues from third-party stock footage.

## Requirements
- Python 3.10+
- **FFmpeg** installed and available in PATH (required by MoviePy for MP4 rendering).

## Install
```bat
pip install -r requirements.txt
```

## Run (fallback voice)
```bat
python app.py --topic "learn python in 30 days" --voice-mode fallback
```

Or with your script:
```bat
python app.py --script "Write a strong hook..." --voice-mode fallback
```

Output will be created under:
- `outputs/<timestamp>/video.mp4`
- `outputs/<timestamp>/captions.srt`

## Notes on “use my own voice”
True voice cloning requires either:
- a local voice-cloning model + your voice samples, or
- an API (e.g., ElevenLabs / similar) plus an API key.

This repo provides a clear place to implement that in `video_generator/tts.py`.

## Next upgrade ideas (not required)
- Add OpenAI/LLM to generate a real Shorts script from `--topic`.
- Add SSML-friendly splitting.
- Add real voice cloning integration once you choose a backend.

