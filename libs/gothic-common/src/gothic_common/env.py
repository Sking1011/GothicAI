"""Minimal `.env` reader shared by the launcher and services (handles UTF-8 BOM, quotes and `export`)."""

from __future__ import annotations

import os
from pathlib import Path


def read_env_file(path: Path) -> dict[str, str]:
    """Parse `KEY=value` lines from `path`, stripping UTF-8 BOM, `export `, comments and outer quotes."""
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        key, sep, value = line.strip().removeprefix("export ").partition("=")
        if sep and key and not key.startswith("#"):
            out[key.strip()] = value.strip().strip("'\"")
    return out


def load_env_file(start: Path | None = None) -> Path | None:
    """Read the nearest `.env` at or above `start`. Variables already set in the environment win."""
    here = start or Path.cwd()
    for directory in (here, *here.parents):
        path = directory / ".env"
        if path.is_file():
            for key, value in read_env_file(path).items():
                os.environ.setdefault(key, value)
            return path
    return None
