from __future__ import annotations

from pathlib import Path
from typing import List, Optional

from video_generator.config import Config
from video_generator.text_pipeline import Scene


def synthesize_voiceover(
    scenes: List[Scene],
    cfg: Config,
    voice_mode: str = "fallback",
    voice_samples_dir: Optional[str] = None,
    lang: str = "en",
) -> str:
    """Create voiceover audio.

    Fallback mode uses a simple offline TTS engine (pyttsx3).

    your_voice mode is a plug point: you must provide/implement a voice cloning backend.
    Currently it will raise a clear error if not configured.
    """

    out_dir = Path(cfg.output_dir) / "tmp"
    out_dir.mkdir(parents=True, exist_ok=True)

    audio_path = out_dir / "voiceover.wav"

    full_text = " ".join([s.text for s in scenes]).strip()
    if not full_text:
        raise ValueError("No text to synthesize.")

    if voice_mode == "fallback":
        # pyttsx3 works offline on many Windows setups.
        try:
            import pyttsx3
        except Exception as e:
            raise RuntimeError(
                "pyttsx3 is required for fallback voice mode. Install dependencies with: pip install -r requirements.txt"
            ) from e

        engine = pyttsx3.init()
        # Best-effort: try to select a voice matching the language.
        try:
            voices = engine.getProperty('voices')
            # pick first voice; many systems don't expose stable lang tags.
            for v in voices:
                if hasattr(v, 'id') and lang.lower() in str(v.id).lower():
                    engine.setProperty('voice', v.id)
                    break
        except Exception:
            pass

        # Write to file
        engine.save_to_file(full_text, str(audio_path))
        engine.runAndWait()

        return str(audio_path)

    if voice_mode == "your_voice":

        # Plug-in point for voice cloning.
        # To keep this project runnable without extra paid services,
        # we require user to implement a backend.
        raise RuntimeError(
            "voice-mode your_voice is not implemented in this runnable template. "
            "Provide a cloning backend (e.g., ElevenLabs with API key, or a local voice-cloning model) and implement it in video_generator/tts.py. "
            "Fallback mode works immediately."
        )

    raise ValueError(f"Unknown voice_mode: {voice_mode}")

