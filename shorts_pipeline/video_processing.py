import logging
from pathlib import Path

from .system import run_subprocess


def extract_audio(video_path: Path, audio_path: Path) -> Path:
    """Extracts WAV mono/16kHz audio from the source video for ASR."""
    logging.info("Extracting audio...")
    try:
        audio_path.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "ffmpeg",
            "-y",
            "-i",
            str(video_path),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "16000",
            "-c:a",
            "pcm_s16le",
            str(audio_path),
        ]
        run_subprocess(cmd, "extract_audio")
        return audio_path
    except Exception as exc:
        raise RuntimeError(f"Error while extracting audio: {exc}") from exc


def crop_vertical_video(
    video_path: Path,
    start_time: str,
    end_time: str,
    output_name: Path,
) -> Path:
    """Cuts a segment and renders a silent vertical 9:16 1080x1920 clip."""
    logging.info(
        "Rendering silent %s (from %s to %s)...",
        output_name.name,
        start_time,
        end_time,
    )
    try:
        output_name.parent.mkdir(parents=True, exist_ok=True)
        temp_output = output_name.with_name(f".{output_name.stem}.tmp{output_name.suffix}")
        if temp_output.exists():
            temp_output.unlink()
        cmd = [
            "ffmpeg",
            "-y",
            "-ss",
            start_time,
            "-to",
            end_time,
            "-i",
            str(video_path),
            "-vf",
            "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "20",
            "-an",
            "-movflags",
            "+faststart",
            str(temp_output),
        ]
        run_subprocess(cmd, f"crop_vertical_video:{output_name.name}")
        temp_output.replace(output_name)
        return output_name
    except Exception as exc:
        raise RuntimeError(f"Error while cutting video: {exc}") from exc


def crop_vertical_video_with_audio(
    video_path: Path,
    start_time: str,
    end_time: str,
    output_name: Path,
) -> Path:
    """Cuts a segment and renders a vertical 9:16 1080x1920 clip with original audio."""
    logging.info(
        "Rendering with audio %s (from %s to %s)...",
        output_name.name,
        start_time,
        end_time,
    )
    try:
        output_name.parent.mkdir(parents=True, exist_ok=True)
        temp_output = output_name.with_name(f".{output_name.stem}.tmp{output_name.suffix}")
        if temp_output.exists():
            temp_output.unlink()
        cmd = [
            "ffmpeg",
            "-y",
            "-ss",
            start_time,
            "-to",
            end_time,
            "-i",
            str(video_path),
            "-vf",
            "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "20",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(temp_output),
        ]
        run_subprocess(cmd, f"crop_vertical_video_with_audio:{output_name.name}")
        temp_output.replace(output_name)
        return output_name
    except Exception as exc:
        raise RuntimeError(f"Error while cutting video with audio: {exc}") from exc
