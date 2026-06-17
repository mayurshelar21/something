from __future__ import annotations

from typing import List, Tuple
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy import CompositeVideoClip, ColorClip, ImageClip

from video_generator.config import Config
from video_generator.text_pipeline import Scene
from video_generator.utils import chunk_lines


def _aspect_to_size(aspect: str, size: Tuple[int, int] = (1080, 1920)) -> Tuple[int, int]:
    # Only supports 9:16 for now.
    if aspect == "9:16":
        return size
    return size


def render_scenes_to_clips(
    scenes: List[Scene],
    cfg: Config,
    aspect: str = "9:16",
    lang: str = "en",
    images_dir: str | None = None,
    background_video: str | None = None,
):

    """Generate copyright-safe local visuals.

    This implementation avoids MoviePy TextClip entirely because it can crash on
    systems where PIL cannot load a default font. We render text with Pillow
    into an RGBA image, then create ImageClips from those images.
    """

    w, h = _aspect_to_size(aspect, cfg.size)

    clips = []
    caption_items: List[Tuple[float, float, str]] = []

    # Pillow default fonts (always available, but basic typography)
    pil_font_title = ImageFont.load_default()
    pil_font_body = ImageFont.load_default()

    # Text layout helpers
    def line_height(font: ImageFont.ImageFont) -> int:
        try:
            bbox = font.getbbox("Ag")
            return max(1, (bbox[3] - bbox[1]) + 6)
        except Exception:
            return 18

    lh = line_height(pil_font_body)

    # Optional user images
    image_paths: list[str] = []
    if images_dir:
        p = Path(images_dir)
        if p.exists() and p.is_dir():
            image_paths = sorted(
                [
                    str(x)
                    for x in p.iterdir()
                    if x.is_file() and x.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
                ]
            )

    # Optional background video
    # NOTE: we composite it by taking frames (via MoviePy) and overlaying our UI/text.
    bg_clip = None
    if background_video:
        try:
            from moviepy import VideoFileClip
            from moviepy.vfx import loop as vfx_loop

            bg_raw = VideoFileClip(str(background_video))
            bg_w, bg_h = bg_raw.size

            # crop to 9:16 then resize
            target_ratio = w / h
            src_ratio = bg_w / bg_h
            if src_ratio > target_ratio:
                # too wide -> crop width
                new_w = int(bg_h * target_ratio)
                x1 = (bg_w - new_w) // 2
                bg_raw = bg_raw.crop(x1=x1, y1=0, x2=x1 + new_w, y2=bg_h)
            else:
                # too tall -> crop height
                new_h = int(bg_w / target_ratio)
                y1 = (bg_h - new_h) // 2
                bg_raw = bg_raw.crop(x1=0, y1=y1, x2=bg_w, y2=y1 + new_h)

            bg_raw = bg_raw.resize((w, h))
            bg_clip = bg_raw
        except Exception:
            bg_clip = None



    for scene in scenes:
        dur = max(0.5, scene.end - scene.start)

        # Background
        if bg_clip is not None:
            # Build a background frame for this scene window.
            # We avoid heavy composition by sampling one frame per scene.
            try:
                frame = bg_clip.get_frame(scene.start)
                img = Image.fromarray(frame).convert("RGBA")
            except Exception:
                img = Image.new("RGBA", (w, h), (18, 18, 18, 255))
        elif image_paths:
            chosen = image_paths[scene.index % len(image_paths)]
            base_img = Image.open(chosen).convert("RGBA")
            base_img = base_img.resize((w, h))
            img = base_img
        else:
            img = Image.new("RGBA", (w, h), (18, 18, 18, 255))

        draw = ImageDraw.Draw(img)



        # UI card
        card_x = int(w * 0.04)
        card_y = int(h * 0.42)
        card_w = int(w * 0.92)
        card_h = int(h * 0.36)
        draw.rectangle([card_x, card_y, card_x + card_w, card_y + card_h], fill=(35, 35, 35, 255))

        # Hook title
        title = "YouTube Shorts"
        draw.text((int(w * 0.05), int(h * 0.06)), title, font=pil_font_title, fill=(0, 229, 255, 255))

        # Scene text
        lines = chunk_lines(scene.text, max_chars=42)
        headline_lines = lines[:3] if len(lines) >= 3 else lines

        x = int(w * 0.05)
        y = int(h * 0.45)
        for line in headline_lines:
            # Simple outline for readability
            draw.text((x + 2, y + 2), line, font=pil_font_body, fill=(0, 0, 0, 255))
            draw.text((x, y), line, font=pil_font_body, fill=(255, 255, 255, 255))
            y += lh

        img_clip = ImageClip(np.array(img)).with_duration(dur)
        img_clip = img_clip.with_start(scene.start)


        clips.append(img_clip)
        caption_items.append((scene.start, scene.end, scene.text))

    return clips, caption_items

