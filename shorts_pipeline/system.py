import logging
import shutil
import subprocess


def ensure_ffmpeg() -> None:
    """Ensures ffmpeg/ffprobe are available on PATH."""
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not found on PATH. Install it before running.")
    if not shutil.which("ffprobe"):
        raise RuntimeError("ffprobe not found on PATH. Install it before running.")


def run_subprocess(cmd: list[str], step_name: str) -> None:
    """Runs a system command with detailed error handling."""
    logging.debug("Command (%s): %s", step_name, " ".join(cmd))
    try:
        completed = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
        )
        if completed.stdout.strip():
            logging.debug("stdout (%s): %s", step_name, completed.stdout.strip())
        if completed.stderr.strip():
            logging.debug("stderr (%s): %s", step_name, completed.stderr.strip())
    except subprocess.CalledProcessError as exc:
        message = exc.stderr.strip() or exc.stdout.strip() or str(exc)
        raise RuntimeError(f"Failed at '{step_name}': {message}") from exc
