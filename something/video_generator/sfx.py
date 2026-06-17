from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple


# Simple, copyright-safe synthetic sound effects.
# Generates short tones (no external assets).

def synthesize_click_sounds(
    captions: List[Tuple[float, float, str]],
    sr: int = 44100,
    freq: float = 880.0,
    duration: float = 0.12,
    volume: float = 0.15,
):
    """Return a list of (start_time, audio_samples) tuples.

    We keep this lightweight; MoviePy will accept raw arrays via AudioArrayClip.
    """

    import numpy as np
    from moviepy.audio.AudioClip import AudioArrayClip

    audio_segments = []

    # One click per scene change (use each caption start except the first)
    starts = [start for (start, _, _) in captions]
    if len(starts) > 1:
        starts = starts[1:]

    t = np.linspace(0, duration, int(sr * duration), endpoint=False)

    # A short decaying sine
    envelope = np.exp(-t * 30.0)
    base = np.sin(2 * np.pi * freq * t) * envelope
    samples = (base * (32767 * volume)).astype(np.int16)

    for st in starts:
        seg_clip = AudioArrayClip(samples, fps=sr)
        # attach timing via with_start when composing (MoviePy 2 style)
        audio_segments.append((st, seg_clip))

    return audio_segments

