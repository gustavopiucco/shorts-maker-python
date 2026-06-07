import json
import logging
from pathlib import Path

from .config import PipelineConfig
from .ollama_client import identify_best_moments
from .system import ensure_ffmpeg
from .transcription import transcribe_video
from .video_processing import (
    crop_vertical_video,
    crop_vertical_video_with_audio,
    extract_audio,
)


def _validate_inputs(video_path: Path) -> None:
    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")


def run_pipeline(config: PipelineConfig) -> int:
    """Runs the complete shorts creation pipeline."""
    try:
        ensure_ffmpeg()
        _validate_inputs(config.video_path)

        extracted_audio = extract_audio(config.video_path, config.audio_path)

        transcription = transcribe_video(
            extracted_audio,
            model_size=config.whisper_model,
            device=config.whisper_device,
            compute_type=config.compute_type,
        )

        if config.save_transcription:
            transcription_file = config.output_dir / "transcription.json"
            transcription_file.write_text(
                json.dumps(transcription, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            logging.info("Transcription saved to: %s", transcription_file)

        clips = identify_best_moments(
            transcription,
            ollama_url=config.ollama_url,
            ollama_model=config.ollama_model,
            timeout_sec=config.timeout,
            max_clips=config.max_clips,
        )

        if config.save_clips_json:
            clips_file = config.output_dir / "clip_suggestions.json"
            clips_file.write_text(
                json.dumps([clip.__dict__ for clip in clips], ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            logging.info("Clip suggestions saved to: %s", clips_file)

        for idx, clip in enumerate(clips, start=1):
            output_file = config.output_dir / f"short_{idx:02d}.mp4"
            output_file_with_audio = config.output_dir / f"short_{idx:02d}_with_audio.mp4"
            logging.info("Clip %d rationale: %s", idx, clip.rationale)
            crop_vertical_video(
                video_path=config.video_path,
                start_time=clip.start_time,
                end_time=clip.end_time,
                output_name=output_file,
            )
            crop_vertical_video_with_audio(
                video_path=config.video_path,
                start_time=clip.start_time,
                end_time=clip.end_time,
                output_name=output_file_with_audio,
            )

        logging.info(
            "Pipeline finished successfully. Shorts generated in: %s",
            config.output_dir,
        )
        return 0
    except Exception as exc:
        logging.exception("Execution failed: %s", exc)
        return 1
