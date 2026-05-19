import argparse
from video_generator.config import Config
from video_generator.text_pipeline import script_to_scenes
from video_generator.tts import synthesize_voiceover
from video_generator.visuals import render_scenes_to_clips
from video_generator.render import render_final_video





def main():
    parser = argparse.ArgumentParser(description="Generate a YouTube Short (MP4 + SRT) from a topic or script.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--topic", type=str, help="Topic for the short.")
    group.add_argument("--script", type=str, help="Full script to narrate.")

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

    args = parser.parse_args()

    cfg = Config(output_dir=args.output_dir)

    if args.voice_mode == "your_voice" and not args.voice_samples_dir:
        raise SystemExit("voice-mode your_voice selected but --voice-samples-dir not provided.")

    # 1) Build scenes + captions
    if args.topic:
        script = f"{args.topic}\n\n(Write a short YouTube Shorts script about this topic with a hook, 3 key points, and a strong ending CTA.)"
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

    # 3) Visuals (copyright-safe local generation)
    video_clips, captions = render_scenes_to_clips(scenes=scenes, cfg=cfg, aspect=args.aspect, lang=args.lang)

    # 4) Render final video + SRT + burn-in captions
    out_video, out_srt = render_final_video(
        video_clips=video_clips,
        audio_path=audio_path,
        captions=captions,
        cfg=cfg,
        fps=cfg.fps,
        aspect=args.aspect,
    )

    print("\nDONE")
    print(f"Video: {out_video}")
    print(f"Captions (SRT): {out_srt}")


if __name__ == "__main__":
    main()

