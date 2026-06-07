# Shorts Maker Python (Local)

Local pipeline to generate Shorts/Reels from long-form videos, with no paid APIs.

## Project structure

```text
.
├── shorts_maker.py                 # Thin CLI entrypoint
├── shorts_pipeline/
│   ├── __init__.py
│   ├── cli.py                      # CLI flow: parse args -> build config -> run pipeline
│   ├── config.py                   # CLI arguments and PipelineConfig dataclass
│   ├── logging_config.py           # Logging setup
│   ├── models.py                   # Shared domain models (ClipSuggestion)
│   ├── ollama_client.py            # Prompt building + Ollama call + JSON validation
│   ├── pipeline.py                 # End-to-end orchestration of all stages
│   ├── system.py                   # ffmpeg checks and subprocess helper
│   ├── timecode.py                 # Timestamp conversion helpers
│   ├── transcription.py            # faster-whisper transcription stage
│   └── video_processing.py         # Audio extraction and vertical video rendering
├── requirements.txt
└── setup_macos.sh
```

## System requirements

- Python 3.9+
- ffmpeg and ffprobe installed on your system
- Ollama running locally with an available model (e.g., `llama3` or `mistral`)

On macOS, install ffmpeg with:

```bash
brew install ffmpeg
```

## Python dependencies installation

```bash
pip install -r requirements.txt
```

## Development dependencies

```bash
pip install -r requirements-dev.txt
```

## Automated setup on macOS

If you want to automate environment setup (Homebrew + ffmpeg + Ollama + Python deps):

```bash
./setup_macos.sh
```

Then pull a local model in Ollama:

```bash
ollama pull llama3
```

## Run

```bash
python shorts_maker.py /path/to/video.mp4 \
  --output-dir outputs \
  --whisper-model small \
  --whisper-device auto \
  --compute-type int8 \
  --ollama-model llama3 \
  --max-clips 5 \
  --save-transcription \
  --save-clips-json
```

## Examples

Ready-to-run examples are available in [examples/README.md](examples/README.md).

Notes for GPU example usage:

- `examples/run_pipeline_gpu.sh` prefers CUDA when an NVIDIA GPU is available.
- On macOS or non-CUDA environments, it automatically falls back to `--whisper-device auto` and `--compute-type int8`.

## Testing

```bash
pytest
```

## Lint and format

Lint:

```bash
ruff check .
```

Auto-fix lint issues:

```bash
ruff check . --fix
```

Format:

```bash
ruff format .
```

## Implemented flow

1. Extracts audio as 16kHz mono WAV
2. Transcribes with faster-whisper (PT)
3. Calls local Ollama requesting strict JSON highlights (30 to 60s)
4. Validates/filters suggested clips
5. Renders each clip to vertical 9:16 with centered 1080x1920 crop
6. Saves two MP4 versions per clip:
  - `short_01.mp4` (silent)
  - `short_01_with_audio.mp4` (with original audio segment)

## Notes

- Default Ollama endpoint is `http://localhost:11434/api/generate`.
- The script validates timestamps and discards clips outside 30-60 seconds.
- Console logs provide detailed step-by-step progress.
