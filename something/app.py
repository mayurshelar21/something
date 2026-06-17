import argparse
from pathlib import Path

from video_generator.config import Config
from video_generator.render import render_final_video
from video_generator.text_pipeline import script_to_scenes
from video_generator.tts import synthesize_voiceover
from video_generator.visuals import render_scenes_to_clips


def main():
    parser = argparse.ArgumentParser(
        description="Generate a YouTube Short (MP4 + SRT) from a topic or script. Visuals are generated locally (copyright-safe)."
    )

    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--topic", type=str, help="Topic for the short.")
    group.add_argument("--script", type=str, help="Full script to narrate (text in command line).")
    group.add_argument("--script-file", type=str, help="Path to a text file containing the script.")


    parser.add_argument("--duration", type=int, default=45, help="Target duration in seconds (best-effort).")
    parser.add_argument("--aspect", type=str, default="9:16", help="Aspect ratio, default 9:16.")
    parser.add_argument("--lang", type=str, default="en", help="Language code for TTS/captions.")

    voice_group = parser.add_argument_group("voice")
    voice_group.add_argument(
        "--voice-mode",
        type=str,
        choices=["fallback", "your_voice"],
        default="fallback",
        help="fallback works immediately; your_voice requires you to configure voice cloning.",
    )
    voice_group.add_argument("--voice-samples-dir", type=str, default=None, help="Directory with your voice samples (your_voice mode).")
    voice_group.add_argument("--output-dir", type=str, default=None, help="Base output directory.")

    media_group = parser.add_argument_group("media")
    media_group.add_argument("--images-dir", type=str, default=None, help="Folder containing images to use as visuals.")
    media_group.add_argument("--background-video", type=str, default=None, help="Path to a local background video (optional).")
    media_group.add_argument("--sfx", action="store_true", help="Add generated sound effects (copyright-safe tones) during scene cuts.")

    args = parser.parse_args()

    cfg = Config(output_dir=args.output_dir)

    if args.voice_mode == "your_voice" and not args.voice_samples_dir:
        raise SystemExit("voice-mode your_voice selected but --voice-samples-dir not provided.")

    # 1) Build scenes + captions
    if args.topic:
        script = (
            f"{args.topic}\n\n"
            "(Write a short YouTube Shorts script about this topic with a hook, 3 key points, and a strong ending CTA.)"
        )
    elif args.script_file:
        script = Path(args.script_file).read_text(encoding="utf-8")
    else:
        script = args.script

    scenes = script_to_scenes(script=script, target_duration_s=args.duration, lang=args.lang)

    # 2) Voiceover audio
    audio_path = synthesize_voiceover(
        scenes=scenes,
        cfg=cfg,
        voice_mode=args.voice_mode,
        voice_samples_dir=args.voice_samples_dir,
        lang=args.lang,
    )

    # 3) Visuals (copyright-safe local generation + optional user media)
    video_clips, captions = render_scenes_to_clips(
        scenes=scenes,
        cfg=cfg,
        aspect=args.aspect,
        lang=args.lang,
        images_dir=args.images_dir,
        background_video=args.background_video,
    )

    # 4) Render final video + SRT + burned-in captions + optional SFX
    out_video, out_srt = render_final_video(
        video_clips=video_clips,
        audio_path=audio_path,
        captions=captions,
        cfg=cfg,
        fps=cfg.fps,
        aspect=args.aspect,
        sfx_enabled=args.sfx,
    )

    print("\nDONE")
    print(f"Video: {out_video}")
    print(f"Captions (SRT): {out_srt}")


if __name__ == "__main__":
    main()

