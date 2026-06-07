import logging
from pathlib import Path
from typing import Any

from faster_whisper import WhisperModel

from .timecode import seconds_to_hhmmss


def _load_model(
    model_size: str,
    device: str,
    compute_type: str,
) -> tuple[WhisperModel, str, str]:
    """Loads WhisperModel and falls back to CPU when CUDA is unavailable."""
    try:
        model = WhisperModel(model_size, device=device, compute_type=compute_type)
        return model, device, compute_type
    except ValueError as exc:
        message = str(exc).lower()
        cuda_unavailable = "not compiled with cuda support" in message
        if device == "cuda" and cuda_unavailable:
            fallback_device = "cpu"
            fallback_compute_type = "int8"
            logging.warning(
                "CUDA requested, but current CTranslate2 build has no CUDA support. "
                "Falling back to %s/%s.",
                fallback_device,
                fallback_compute_type,
            )
            model = WhisperModel(
                model_size,
                device=fallback_device,
                compute_type=fallback_compute_type,
            )
            return model, fallback_device, fallback_compute_type
        raise


def transcribe_video(
    audio_path: Path,
    model_size: str = "small",
    device: str = "auto",
    compute_type: str = "int8",
) -> dict[str, Any]:
    """Transcribes audio with faster-whisper and returns timestamped structure."""
    logging.info("Transcribing with faster-whisper (%s)...", model_size)
    try:
        model, selected_device, selected_compute_type = _load_model(
            model_size=model_size,
            device=device,
            compute_type=compute_type,
        )
        logging.info(
            "Using faster-whisper device=%s compute_type=%s",
            selected_device,
            selected_compute_type,
        )
        segments, info = model.transcribe(
            str(audio_path),
            language="pt",
            beam_size=5,
            word_timestamps=True,
            vad_filter=True,
        )

        structured_segments: list[dict[str, Any]] = []
        full_text_parts: list[str] = []

        for idx, segment in enumerate(segments, start=1):
            segment_text = (segment.text or "").strip()
            if not segment_text:
                continue

            words = []
            if segment.words:
                for word in segment.words:
                    words.append(
                        {
                            "word": word.word,
                            "start": round(word.start, 3),
                            "end": round(word.end, 3),
                        }
                    )

            structured_segments.append(
                {
                    "id": idx,
                    "start": round(segment.start, 3),
                    "end": round(segment.end, 3),
                    "start_hhmmss": seconds_to_hhmmss(segment.start),
                    "end_hhmmss": seconds_to_hhmmss(segment.end),
                    "text": segment_text,
                    "words": words,
                }
            )
            full_text_parts.append(segment_text)

        transcription = {
            "language": info.language,
            "language_probability": info.language_probability,
            "text": " ".join(full_text_parts),
            "segments": structured_segments,
        }
        logging.info("Transcription completed with %d segments.", len(structured_segments))
        return transcription
    except Exception as exc:
        raise RuntimeError(f"Transcription error: {exc}") from exc
