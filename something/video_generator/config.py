from dataclasses import dataclass
from pathlib import Path
import os


@dataclass
class Config:
    fps: int = 30
    size: tuple[int, int] = (1080, 1920)  # 9:16
    font_path: str | None = None

    output_dir: str = "outputs"

    # TTS fallback defaults
    tts_model: str = "tts_fallback"

    def __init__(self, output_dir: str | None = None):
        base = Path(__file__).resolve().parent.parent
        out_base = base / (output_dir if output_dir else "outputs")
        out_base.mkdir(parents=True, exist_ok=True)
        self.output_dir = str(out_base)

        # Try a couple of common Windows fonts if not specified
        if self.font_path is None:
            # Defer resolution to visuals.py; keep placeholder here.
            pass

        # Ensure MoviePy/FFmpeg can find ffmpeg in PATH; we don't enforce here.

