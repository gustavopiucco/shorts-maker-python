from pathlib import Path

import pytest

from shorts_pipeline.transcription import transcribe_video


class _FakeSegment:
    def __init__(self, text: str, start: float, end: float) -> None:
        self.text = text
        self.start = start
        self.end = end
        self.words = None


class _FakeInfo:
    language = "pt"
    language_probability = 0.99


def test_transcribe_video_falls_back_from_cuda_to_cpu(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[str, str]] = []

    class FakeWhisperModel:
        def __init__(self, model_size: str, device: str, compute_type: str) -> None:
            calls.append((device, compute_type))
            if device == "cuda":
                raise ValueError("This CTranslate2 package was not compiled with CUDA support")

        def transcribe(self, *_args, **_kwargs):
            return [
                _FakeSegment("Trecho de teste", 0.0, 10.0),
            ], _FakeInfo()

    monkeypatch.setattr("shorts_pipeline.transcription.WhisperModel", FakeWhisperModel)

    transcription = transcribe_video(
        Path("/tmp/audio.wav"),
        model_size="small",
        device="cuda",
        compute_type="float16",
    )

    assert calls == [("cuda", "float16"), ("cpu", "int8")]
    assert transcription["language"] == "pt"
    assert transcription["segments"][0]["text"] == "Trecho de teste"


def test_transcribe_video_wraps_non_fallback_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeWhisperModel:
        def __init__(self, *_args, **_kwargs) -> None:
            raise ValueError("unexpected model init error")

    monkeypatch.setattr("shorts_pipeline.transcription.WhisperModel", FakeWhisperModel)

    with pytest.raises(RuntimeError, match="unexpected model init error"):
        transcribe_video(
            Path("/tmp/audio.wav"),
            model_size="small",
            device="cpu",
            compute_type="int8",
        )
