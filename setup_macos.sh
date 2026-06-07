#!/usr/bin/env bash
set -euo pipefail

# Full macOS setup: Homebrew + ffmpeg + Ollama + Python dependencies.

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON_BIN="$ROOT_DIR/.venv/bin/python"

echo "[1/5] Checking Homebrew..."
if ! command -v brew >/dev/null 2>&1; then
  echo "Homebrew not found. Installing..."
  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

  if [[ -x /opt/homebrew/bin/brew ]]; then
    eval "$(/opt/homebrew/bin/brew shellenv)"
  elif [[ -x /usr/local/bin/brew ]]; then
    eval "$(/usr/local/bin/brew shellenv)"
  fi
fi

echo "[2/5] Installing ffmpeg..."
brew install ffmpeg

echo "[3/5] Installing Ollama..."
brew install --cask ollama

echo "[4/5] Starting Ollama in background (if needed)..."
if ! pgrep -x "Ollama" >/dev/null 2>&1; then
  open -a Ollama || true
fi

echo "[5/5] Installing Python dependencies..."
if [[ -x "$PYTHON_BIN" ]]; then
  "$PYTHON_BIN" -m pip install -r "$ROOT_DIR/requirements.txt"
else
  python3 -m pip install -r "$ROOT_DIR/requirements.txt"
fi

echo "Setup completed."
echo "Tip: pull a model with: ollama pull llama3"
