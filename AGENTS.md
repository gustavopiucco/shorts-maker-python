# AGENTS.md

Guidelines for coding agents working on this repository.

## 1. Project Purpose

This project generates vertical short clips from long videos using a fully local pipeline:

1. Extract audio from source video.
2. Transcribe with faster-whisper.
3. Ask Ollama for best clip suggestions.
4. Render vertical clips (9:16).
5. Export two variants per clip:
   - `short_01.mp4`: silent variant
   - `short_01_with_audio.mp4`: with audio (default final output)

## 2. Core Files

- `shorts_maker.py`: thin CLI entrypoint.
- `shorts_pipeline/cli.py`: argument parsing and config build.
- `shorts_pipeline/pipeline.py`: end-to-end orchestration.
- `shorts_pipeline/video_processing.py`: ffmpeg rendering and audio extraction.
- `shorts_pipeline/transcription.py`: faster-whisper stage.
- `shorts_pipeline/ollama_client.py`: LLM prompt + response parsing.
- `shorts_pipeline/config.py`: runtime config dataclass.

## 3. Local Commands

Run pipeline (example):

```bash
bash examples/run_pipeline_gpu.sh /path/to/video.mp4
```

Run tests:

```bash
source .venv/bin/activate && python -m pytest -q
```

## 4. Output Rules

- Outputs are written to `outputs/` by default.
- The expected final clip with sound is `short_XX_with_audio.mp4`.
- `short_XX.mp4` is the silent variant.
- Rendering is atomic in `video_processing.py` (temporary file then replace) to avoid corrupted MP4 files.

## 5. Change Policy For Agents

- Keep changes minimal and focused.
- Do not refactor unrelated modules.
- Preserve CLI flags and current defaults unless explicitly requested.
- When changing ffmpeg commands, validate with:
  - stream check (`ffprobe`)
  - audible signal check (`ffmpeg -af volumedetect`)

## 6. Validation Checklist

After editing pipeline or rendering logic:

1. Run tests.
2. Execute one real clip render.
3. Confirm output streams:
   - `short_XX_with_audio.mp4` has video + audio
   - `short_XX.mp4` has video only
4. Confirm the MP4 is readable (no `moov atom not found`).

## 7. Safety Notes

- Never delete user media files.
- Never run destructive Git commands unless explicitly requested.
- If external tools are missing (ffmpeg, Ollama), report clearly and stop with actionable guidance.
