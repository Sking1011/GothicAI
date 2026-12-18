from __future__ import annotations

import pytest

from gothic_common.constants import (
    A2F_DEFAULT_EMOTIONS,
    A2F_EMOTIONS,
    A2F_MOODS,
    check_a2f_emotion,
    check_a2f_emotions,
)


def test_default_emotions_cover_all_moods_and_pass_validation() -> None:
    assert tuple(A2F_DEFAULT_EMOTIONS) == A2F_MOODS
    assert check_a2f_emotions(dict(A2F_DEFAULT_EMOTIONS)) == A2F_DEFAULT_EMOTIONS
    assert check_a2f_emotion("pain:1, grief:0.2") == "pain:1,grief:0.2"
    assert check_a2f_emotion("   ") == ""
    assert "joy" in A2F_EMOTIONS


@pytest.mark.parametrize(
    "label",
    ["sorrow:0.5", "pain:1.5", "pain", "pain:0.8,", "pain:-0.1", "pain:much", "pain:nan"],
)
def test_check_a2f_emotion_rejects_invalid_labels(label: str) -> None:
    with pytest.raises(ValueError):
        check_a2f_emotion(label)
    with pytest.raises(ValueError, match="^pain: "):
        check_a2f_emotions({"pain": label})


def test_check_a2f_emotions_rejects_unknown_mood() -> None:
    with pytest.raises(ValueError, match="is not a mood"):
        check_a2f_emotions({"calm": "joy:0.5"})
