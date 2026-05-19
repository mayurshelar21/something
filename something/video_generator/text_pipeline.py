from __future__ import annotations

from dataclasses import dataclass
from typing import List
import re

from video_generator.utils import clean_text


@dataclass
class Scene:
    index: int
    text: str
    start: float
    end: float


def _split_into_sentences(text: str) -> List[str]:
    text = clean_text(text)
    # Simple sentence split that works for English.
    parts = re.split(r"(?<=[.!?])\s+", text)
    parts = [p.strip() for p in parts if p.strip()]
    return parts


def script_to_scenes(script: str, target_duration_s: int = 45, lang: str = "en") -> List[Scene]:
    """Heuristic scene planning.

    We split into sentences, then assign durations proportional to sentence length.
    """
    script = clean_text(script)
    sentences = _split_into_sentences(script)
    if not sentences:
        sentences = [script]

    # Keep it short for Shorts
    max_scenes = 7
    sentences = sentences[:max_scenes]

    total_chars = sum(len(s) for s in sentences) or 1
    remaining = float(target_duration_s)

    durations: List[float] = []
    for s in sentences:
        dur = max(3.0, (len(s) / total_chars) * target_duration_s)
        durations.append(dur)

    # normalize to target_duration_s
    sum_dur = sum(durations) or 1
    durations = [d * target_duration_s / sum_dur for d in durations]

    t = 0.0
    scenes: List[Scene] = []
    for i, (s, d) in enumerate(zip(sentences, durations)):
        start = t
        end = t + d
        t = end
        scenes.append(Scene(index=i, text=s, start=start, end=end))

    return scenes

