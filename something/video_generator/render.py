from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

from moviepy import CompositeVideoClip, AudioFileClip

from video_generator.config import Config


def _write_srt(captions: List[Tuple[float, float, str]], srt_path: Path):
    def fmt(t: float) -> str:
        ms = int(round(t * 1000))
        hh = ms // 3600000
        ms %= 3600000
        mm = ms // 60000
        ms %= 60000
        ss = ms // 1000
        mmm = ms % 1000
        return f"{hh:02d}:{mm:02d}:{ss:02d},{mmm:03d}"

    lines = []
    for i, (start, end, text) in enumerate(captions, start=1):
        text = text.strip().replace("\n", " ")
        lines.append(str(i))
        lines.append(f"{fmt(start)} --> {fmt(end)}")
        lines.append(text)
        lines.append("")

    srt_path.write_text("\n".join(lines), encoding="utf-8")


def render_final_video(
    video_clips,
    audio_path: str,
    captions: List[Tuple[float, float, str]],
    cfg: Config,
    fps: int = 30,
    aspect: str = "9:16",
    sfx_enabled: bool = False,
):
    base = Path(cfg.output_dir)
    base.mkdir(parents=True, exist_ok=True)

    import datetime

    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out_dir = base / stamp
    out_dir.mkdir(parents=True, exist_ok=True)

    out_video = out_dir / "video.mp4"
    out_srt = out_dir / "captions.srt"

    _write_srt(captions=captions, srt_path=out_srt)

    final = CompositeVideoClip(video_clips, size=cfg.size)

    # Base voice audio
    audio = AudioFileClip(audio_path)

    # Optional SFX overlay (tones). Implemented by timing short clips at scene boundaries.
    if sfx_enabled:
        try:
            from moviepy.audio.AudioClip import CompositeAudioClip
            from video_generator.sfx import synthesize_click_sounds

            # synthesize_click_sounds needs captions (start times)
            sfx_segments = synthesize_click_sounds(captions=captions)
            sfx_clips = [clip.with_start(st) for (st, clip) in sfx_segments]
            # Mix: voice + all SFX
            audio = CompositeAudioClip([audio] + sfx_clips)
        except Exception:
            # Keep runnable: if SFX fails, proceed without it.
            pass

    final = final.with_audio(audio)

    # Safer settings to avoid Windows x264 crashes
    final.write_videofile(
        str(out_video),
        fps=fps,
        codec="libx264",
        audio_codec="aac",
        threads=2,
        preset="ultrafast",
        ffmpeg_params=["-crf", "28", "-pix_fmt", "yuv420p"],
        bitrate=None,
    )

    return str(out_video), str(out_srt)

