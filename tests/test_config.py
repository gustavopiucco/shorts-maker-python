from argparse import Namespace

from shorts_pipeline.config import build_config


def test_build_config_with_defaults(tmp_path) -> None:
    video_file = tmp_path / "input.mp4"
    video_file.write_text("fake")

    args = Namespace(
        video_path=str(video_file),
        output_dir=str(tmp_path / "out"),
        audio_path="",
        whisper_model="small",
        whisper_device="auto",
        compute_type="int8",
        ollama_url="http://localhost:11434/api/generate",
        ollama_model="llama3",
        max_clips=5,
        timeout=180,
        save_transcription=False,
        save_clips_json=False,
        verbose=False,
    )

    cfg = build_config(args)
    assert cfg.video_path.exists()
    assert cfg.output_dir.exists()
    assert cfg.audio_path.name == "audio.wav"
    assert cfg.ollama_model == "llama3"
