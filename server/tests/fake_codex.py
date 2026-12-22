"""Subprocess stand-in for codex exec in the feat art tests."""

import json
import shutil
import sys
import time
from pathlib import Path


def main() -> int:
    directory, image, fail_first, delay, *args = sys.argv[1:]
    root = Path(directory)
    calls = root / "calls"
    with calls.open("a") as stream:
        stream.write("x\n")
    attempt = len(calls.read_text().splitlines())
    (root / f"prompt-{attempt}.txt").write_bytes(sys.stdin.buffer.read())
    (root / f"args-{attempt}.json").write_text(json.dumps(args))
    if fail_first == "1" and attempt == 1:
        return 1
    if not image:
        time.sleep(float(delay))
        return 1
    if float(delay):
        busy = root / "busy"
        try:
            busy.touch(exist_ok=False)
        except FileExistsError:
            (root / "overlaps").touch()
            return 1
        time.sleep(float(delay))
        busy.unlink()
    out = Path("generated_images")
    out.mkdir()
    shutil.copyfile(image, out / "asset.png")
    print('{"type":"thread.started","thread_id":"a16f4a32-b437-4266-95a0-81d72e12f620"}')
    return 0


if __name__ == "__main__":
    sys.exit(main())
