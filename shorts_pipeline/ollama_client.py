import json
import logging
import re
from typing import Any

import requests

from .models import ClipSuggestion
from .timecode import hhmmss_to_seconds


def build_prompt_for_ollama(transcription: dict[str, Any], max_clips: int = 5) -> str:
    """Builds a strict-JSON prompt requesting 30-60 second highlights."""
    compact_segments = [
        {
            "id": segment["id"],
            "start_time": segment["start_hhmmss"],
            "end_time": segment["end_hhmmss"],
            "text": segment["text"],
        }
        for segment in transcription.get("segments", [])
    ]

    instruction = f"""
You are a video editor specialized in Shorts/Reels.
Analyze the transcript with timestamps and select the {max_clips} best viral moments.

MANDATORY RULES:
1. Return ONLY valid JSON, with no markdown and no extra text.
2. Output format must be a JSON list of objects.
3. Each object must contain exactly these keys:
   - id (integer)
   - start_time (string HH:MM:SS)
   - end_time (string HH:MM:SS)
   - rationale (string)
4. Each highlight must be between 30 and 60 seconds.
5. Highlights must not overlap.
6. Use only timestamps that exist within the transcript.

Expected output example:
[
  {{"id": 1, "start_time": "00:02:10", "end_time": "00:02:50", "rationale": "strong hook at the beginning"}}
]

Transcript (JSON):
{json.dumps(compact_segments, ensure_ascii=False)}
""".strip()

    return instruction


def extract_json_from_text(text: str) -> Any:
    """Extracts JSON even if the model accidentally adds extra text."""
    clean_text = text.strip()
    if not clean_text:
        raise ValueError("Empty response from Ollama.")

    try:
        return json.loads(clean_text)
    except json.JSONDecodeError:
        pass

    match = re.search(r"(\[[\s\S]*\]|\{[\s\S]*\})", clean_text)
    if not match:
        raise ValueError("Could not find JSON in Ollama response.")

    return json.loads(match.group(1))


def identify_best_moments(
    transcription: dict[str, Any],
    ollama_url: str,
    ollama_model: str,
    timeout_sec: int,
    max_clips: int,
) -> list[ClipSuggestion]:
    """Calls local Ollama and validates JSON highlight suggestions."""
    logging.info("Calling Ollama (%s)...", ollama_model)
    try:
        prompt = build_prompt_for_ollama(transcription, max_clips=max_clips)
        payload = {
            "model": ollama_model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.2},
        }

        response = requests.post(ollama_url, json=payload, timeout=timeout_sec)
        response.raise_for_status()
        data = response.json()

        raw_response = data.get("response", "")
        parsed = extract_json_from_text(raw_response)

        if isinstance(parsed, dict):
            parsed = [parsed]
        if not isinstance(parsed, list):
            raise ValueError("Returned JSON is not a list of objects.")

        clips: list[ClipSuggestion] = []
        for item in parsed:
            if not isinstance(item, dict):
                logging.warning("Item ignored due to invalid format: %s", item)
                continue

            try:
                clip_id = int(item["id"])
                start_time = str(item["start_time"])
                end_time = str(item["end_time"])
                rationale = str(item["rationale"])

                start_seconds = hhmmss_to_seconds(start_time)
                end_seconds = hhmmss_to_seconds(end_time)
                duration = end_seconds - start_seconds

                if duration < 30 or duration > 60:
                    logging.warning(
                        "Clip id=%s ignored (duration outside 30-60s): %ss",
                        clip_id,
                        duration,
                    )
                    continue

                clips.append(
                    ClipSuggestion(
                        id=clip_id,
                        start_time=start_time,
                        end_time=end_time,
                        rationale=rationale,
                    )
                )
            except Exception as item_exc:
                logging.warning("Item ignored due to validation error: %s", item_exc)

        if not clips:
            raise RuntimeError(
                "Ollama did not return valid clips. Adjust prompt/model and try again."
            )

        clips.sort(key=lambda clip: hhmmss_to_seconds(clip.start_time))

        filtered: list[ClipSuggestion] = []
        last_end = -1
        for clip in clips:
            clip_start = hhmmss_to_seconds(clip.start_time)
            clip_end = hhmmss_to_seconds(clip.end_time)
            if clip_start < last_end:
                logging.warning("Clip id=%s ignored due to overlap.", clip.id)
                continue
            filtered.append(clip)
            last_end = clip_end

        if not filtered:
            raise RuntimeError("All clips were discarded due to overlap/validation.")

        logging.info("Ollama returned %d valid clips.", len(filtered))
        return filtered
    except requests.RequestException as exc:
        raise RuntimeError("Connection error with Ollama. Confirm it is running locally.") from exc
    except Exception as exc:
        raise RuntimeError(f"Error while identifying best moments: {exc}") from exc
