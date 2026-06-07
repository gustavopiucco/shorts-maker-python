#!/usr/bin/env bash
set -euo pipefail

# Example: run the full pipeline preferring CUDA GPU.

VIDEO_PATH="${1:-}"
if [[ -z "$VIDEO_PATH" ]]; then
  echo "Usage: $0 /path/to/video.mp4"
  exit 1
fi

WHISPER_DEVICE="auto"
COMPUTE_TYPE="int8"

if command -v nvidia-smi >/dev/null 2>&1 && nvidia-smi -L >/dev/null 2>&1; then
  WHISPER_DEVICE="cuda"
  COMPUTE_TYPE="float16"
  echo "CUDA GPU detected. Running with --whisper-device cuda --compute-type float16"
else
  echo "CUDA GPU not detected. Falling back to --whisper-device auto --compute-type int8"
fi

python shorts_maker.py "$VIDEO_PATH" \
  --output-dir outputs \
  --whisper-model medium \
  --whisper-device "$WHISPER_DEVICE" \
  --compute-type "$COMPUTE_TYPE" \
  --ollama-model llama3 \
  --max-clips 5 \
  --save-transcription \
  --save-clips-json \
  --verbose
