import re


def seconds_to_hhmmss(seconds: float) -> str:
    total = int(max(seconds, 0))
    hh = total // 3600
    mm = (total % 3600) // 60
    ss = total % 60
    return f"{hh:02d}:{mm:02d}:{ss:02d}"


def hhmmss_to_seconds(value: str) -> int:
    match = re.fullmatch(r"(\d{2}):(\d{2}):(\d{2})", value.strip())
    if not match:
        raise ValueError(f"Invalid timestamp: {value}. Expected HH:MM:SS")

    hh, mm, ss = map(int, match.groups())
    if mm >= 60 or ss >= 60:
        raise ValueError(f"Invalid timestamp: {value}")

    return hh * 3600 + mm * 60 + ss
