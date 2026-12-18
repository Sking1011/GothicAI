from __future__ import annotations

import os
from pathlib import Path

from gothic_common.env import load_env_file, read_env_file


def test_read_env_file_handles_bom_export_quotes_and_comments(tmp_path: Path) -> None:
    env = tmp_path / ".env"
    env.write_text(
        "# comment\n"
        "GAME_LANG=pl\n"
        "export GOTHIC_TTS_PROVIDER='inworld'\n"
        'INWORLD_API_KEY="secret-key"\n'
        "EMPTY_KEY=\n"
        "NO_EQUALS_LINE\n",
        encoding="utf-8-sig",
    )
    assert read_env_file(env) == {
        "GAME_LANG": "pl",
        "GOTHIC_TTS_PROVIDER": "inworld",
        "INWORLD_API_KEY": "secret-key",
        "EMPTY_KEY": "",
    }


def test_load_env_file_walks_parents_and_preserves_existing_env(tmp_path: Path, monkeypatch) -> None:
    nested = tmp_path / "a" / "b"
    nested.mkdir(parents=True)
    env = tmp_path / ".env"
    env.write_text("GAME_LANG=pl\nGOTHIC_TEST_FROM_FILE=from-file\n", encoding="utf-8-sig")

    monkeypatch.setenv("GAME_LANG", "ru")
    monkeypatch.delenv("GOTHIC_TEST_FROM_FILE", raising=False)

    found = load_env_file(nested)
    assert found == env
    assert os.environ["GAME_LANG"] == "ru"
    assert os.environ["GOTHIC_TEST_FROM_FILE"] == "from-file"


def test_load_env_file_returns_none_when_absent(tmp_path: Path) -> None:
    isolated = tmp_path / "no-env"
    isolated.mkdir()
    # Only guaranteed when no ancestor of tmp_path contains a `.env` file.
    if not any((parent / ".env").is_file() for parent in (isolated, *isolated.parents)):
        assert load_env_file(isolated) is None
