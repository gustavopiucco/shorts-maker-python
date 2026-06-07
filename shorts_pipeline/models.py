from dataclasses import dataclass


@dataclass
class ClipSuggestion:
    """Represents a highlight suggestion returned by the LLM."""

    id: int
    start_time: str
    end_time: str
    rationale: str
