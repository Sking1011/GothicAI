"""Audio2Face v3.0 emotion vocabulary and validation rules shared by the AI server and launcher."""

from __future__ import annotations

# Emotions accepted by Audio2Face v3.0
A2F_EMOTIONS: frozenset[str] = frozenset(
    ("amazement", "anger", "cheekiness", "disgust", "fear", "grief", "joy", "outofbreath", "pain", "sadness")
)

# Line moods mapped to Audio2Face emotion labels; empty string means neutral (no label).
A2F_MOODS: tuple[str, ...] = ("neutral", "friendly", "angry", "hostile", "afraid", "pain")

A2F_DEFAULT_EMOTIONS: dict[str, str] = {
    "neutral": "",
    "friendly": "joy:0.6",
    "angry": "anger:0.8",
    "hostile": "anger:0.8,disgust:0.4",
    "afraid": "fear:0.8",
    "pain": "pain:0.8",
}


def check_a2f_emotion(label: str) -> str:
    """Validate `anger:0.8,disgust:0.3` as accepted by Audio2Face; empty string means neutral."""
    label = label.strip()
    if not label:
        return ""
    parts: list[str] = []
    for raw in label.split(","):
        item = raw.strip()
        name, sep, value = item.partition(":")
        if not sep or name not in A2F_EMOTIONS:
            raise ValueError(f"unknown emotion {item!r} (one of {', '.join(sorted(A2F_EMOTIONS))})")
        try:
            strength = float(value)
        except ValueError:
            raise ValueError(f"{item!r} needs a strength 0..1") from None
        if not 0.0 <= strength <= 1.0:
            raise ValueError(f"emotion strength out of 0..1: {item!r}")
        parts.append(item)
    return ",".join(parts)


def check_a2f_emotions(table: dict[str, str]) -> dict[str, str]:
    """Validate a `mood -> label` override table for launcher settings."""
    for mood, label in table.items():
        if mood not in A2F_MOODS:
            raise ValueError(f"{mood!r} is not a mood ({', '.join(A2F_MOODS)})")
        try:
            check_a2f_emotion(label)
        except ValueError as err:
            raise ValueError(f"{mood}: {err}") from None
    return table
