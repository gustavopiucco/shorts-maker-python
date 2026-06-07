import argparse
from dataclasses import dataclass
from pathlib import Path


@dataclass
class PipelineConfig:
    video_path: Path
    output_dir: Path
    audio_path: Path
    whisper_model: str
    whisper_device: str
    compute_type: str
    ollama_url: str
    ollama_model: str
    max_clips: int
    timeout: int
    save_transcription: bool
    save_clips_json: bool
    verbose: bool


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Automates Shorts/Reels creation from long-form videos."
    )
    parser.add_argument("video_path", type=str, help="Path to the source video")
    parser.add_argument(
        "--output-dir",
        type=str,
        default="outputs",
        help="Output directory for generated shorts",
    )
    parser.add_argument(
        "--audio-path",
        type=str,
        default="",
        help="(Optional) extracted audio path. If empty, uses output_dir/audio.wav",
    )
    parser.add_argument(
        "--whisper-model",
        type=str,
        default="small",
        choices=["small", "medium"],
        help="faster-whisper model for transcription",
    )
    parser.add_argument(
        "--whisper-device",
        type=str,
        default="auto",
        choices=["auto", "cpu", "cuda"],
        help="Device for faster-whisper",
    )
    parser.add_argument(
        "--compute-type",
        type=str,
        default="int8",
        help="faster-whisper compute_type (e.g., int8, float16)",
    )
    parser.add_argument(
        "--ollama-url",
        type=str,
        default="http://localhost:11434/api/generate",
        help="Local Ollama endpoint",
    )
    parser.add_argument(
        "--ollama-model",
        type=str,
        default="llama3",
        help="Local Ollama model (e.g., llama3, mistral)",
    )
    parser.add_argument(
        "--max-clips",
        type=int,
        default=5,
        help="Maximum number of requested clips",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=180,
        help="Timeout (s) for Ollama request",
    )
    parser.add_argument(
        "--save-transcription",
        action="store_true",
        help="Save structured transcription JSON to output_dir",
    )
    parser.add_argument(
        "--save-clips-json",
        action="store_true",
        help="Save clip suggestions JSON to output_dir",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable DEBUG-level logs",
    )
    return parser.parse_args()


def build_config(args: argparse.Namespace) -> PipelineConfig:
    video_path = Path(args.video_path).expanduser().resolve()
    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    audio_path = (
        Path(args.audio_path).expanduser().resolve()
        if args.audio_path
        else output_dir / "audio.wav"
    )

    return PipelineConfig(
        video_path=video_path,
        output_dir=output_dir,
        audio_path=audio_path,
        whisper_model=args.whisper_model,
        whisper_device=args.whisper_device,
        compute_type=args.compute_type,
        ollama_url=args.ollama_url,
        ollama_model=args.ollama_model,
        max_clips=args.max_clips,
        timeout=args.timeout,
        save_transcription=args.save_transcription,
        save_clips_json=args.save_clips_json,
        verbose=args.verbose,
    )
