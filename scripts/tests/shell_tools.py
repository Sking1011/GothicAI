"""Shell tools for testing Bash scripts from native Python."""

import os
from pathlib import Path
import shlex
import shutil
import sys


def bash_executable() -> str:
    if os.name == "nt" and (git := shutil.which("git")):
        # Git for Windows typically puts only its cmd directory on PATH.
        bash = Path(git).resolve().parent.parent / "bin/bash.exe"
        if bash.is_file():
            return str(bash)
    return "bash"


def path_with_python3(directory: Path) -> str:
    if os.name == "nt":
        # The WindowsApps python3 alias may launch the Store instead of Python.
        python = shlex.quote(Path(sys.executable).as_posix())
        (directory / "python3").write_text(f'#!/bin/sh\nexec {python} "$@"\n', encoding="utf-8", newline="\n")
    return os.pathsep.join((str(directory), os.environ["PATH"]))
