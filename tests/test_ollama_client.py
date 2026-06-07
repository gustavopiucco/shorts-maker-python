import pytest

from shorts_pipeline.ollama_client import (
    build_prompt_for_ollama,
    extract_json_from_text,
)


def test_extract_json_from_text_list() -> None:
    payload = '[{"id":1,"start_time":"00:00:10","end_time":"00:00:45","rationale":"hook"}]'
    parsed = extract_json_from_text(payload)
    assert isinstance(parsed, list)
    assert parsed[0]["id"] == 1


def test_extract_json_from_text_with_noise() -> None:
    payload = (
        "Here is your answer:\n"
        '[{"id":1,"start_time":"00:00:10","end_time":"00:00:45","rationale":"hook"}]'
    )
    parsed = extract_json_from_text(payload)
    assert isinstance(parsed, list)
    assert parsed[0]["rationale"] == "hook"


def test_extract_json_from_text_empty() -> None:
    with pytest.raises(ValueError):
        extract_json_from_text("   ")


def test_build_prompt_contains_constraints() -> None:
    transcription = {
        "segments": [
            {
                "id": 1,
                "start_hhmmss": "00:00:10",
                "end_hhmmss": "00:00:20",
                "text": "Sample transcript",
            }
        ]
    }
    prompt = build_prompt_for_ollama(transcription, max_clips=3)
    assert "Return ONLY valid JSON" in prompt
    assert "between 30 and 60 seconds" in prompt
    assert "rationale" in prompt
