#!/usr/bin/env bash
set -euo pipefail

# Example: run the full pipeline on CPU.

VIDEO_PATH="${1:-}"
if [[ -z "$VIDEO_PATH" ]]; then
  echo "Usage: $0 /path/to/video.mp4"
  exit 1
fi

python shorts_maker.py "$VIDEO_PATH" \
  --output-dir outputs \
  --whisper-model small \
  --whisper-device cpu \
  --compute-type int8 \
  --ollama-model llama3 \
  --max-clips 5 \
  --save-transcription \
  --save-clips-json
