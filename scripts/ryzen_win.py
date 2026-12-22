#!/usr/bin/env python3
"""Run pooled engine builds, island acceptance, worktree cleanup and disk overview on Windows Ryzen (ryzen-win).

Used by scripts/island.sh and scripts/ryzen.sh when RYZEN_HOST=ryzen-win or when the Linux
host `ryzen` is unreachable and `ryzen-win` responds over SSH.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import threading
import time
import uuid
from pathlib import Path, PureWindowsPath

WIN_HOST_DEFAULT = "ryzen-win"
WIN_ROOT_DEFAULT = r"D:\gothic-ai"
STORAGE = Path(__file__).with_name("windows") / "ryzen-storage.ps1"

SYNC_EXCLUDE_DIRS = {
    ".git",
    ".codex",
    "secrets",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    "node_modules",
}
SYNC_EXCLUDE_ROOT_DIRS = {
    ".bench",
    ".bench-out",
    ".shorts",
    ".ryzen",
    "game",
    "data",
    "tts-samples",
}
SYNC_EXCLUDE_SUBPATHS = {
    ".claude/worktrees",
    "site/_build",
}


def encode_ps(script: str) -> str:
    return base64.b64encode(script.encode("utf-16le")).decode("ascii")


def ps_quote(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def ssh_base(host: str, timeout: int = 10) -> list[str]:
    return ["ssh", "-T", "-o", "BatchMode=yes", "-o", f"ConnectTimeout={timeout}", host]


def run_ps(host: str, script: str, *, check: bool = False, capture: bool = True, timeout: int | None = None) -> subprocess.CompletedProcess:
    wrapped = "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8\n" + script
    # Windows OpenSSH via cmd.exe has an 8191 character command line limit.
    # A branch switch can remove hundreds of paths in a single sync.
    payload = None
    encoded = encode_ps(wrapped)
    if len(encoded) > 7500:
        payload = encoded
        wrapped = ("$src=[Convert]::FromBase64String([Console]::In.ReadToEnd()); "
                   "& ([scriptblock]::Create([Text.Encoding]::Unicode.GetString($src)))")
        encoded = encode_ps(wrapped)
    cmd = ssh_base(host) + [
        "powershell", "-NoProfile", "-NonInteractive", "-OutputFormat", "Text",
        "-EncodedCommand", encoded,
    ]
    return subprocess.run(
        cmd, input=payload, text=True, encoding="utf-8", errors="replace",
        capture_output=capture, check=check, timeout=timeout,
    )


def ssh_reachable(host: str, is_windows: bool = False, timeout: int = 5) -> bool:
    probe = "exit 0" if is_windows else "true"
    try:
        res = subprocess.run(
            ssh_base(host, timeout=timeout) + [probe],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            timeout=timeout + 3, check=False,
        )
        return res.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def resolve_host(requested: str | None, win_host: str = WIN_HOST_DEFAULT) -> tuple[str, str]:
    """Return (platform, host) where platform is 'linux' or 'windows'."""
    host = (requested or "ryzen").strip()
    if host == win_host:
        if ssh_reachable(win_host, is_windows=True):
            return ("windows", win_host)
        raise RuntimeError(f"Windows host {win_host} is unreachable")
    if host != "ryzen":
        return ("linux", host)
    if ssh_reachable("ryzen", is_windows=False):
        return ("linux", "ryzen")
    if ssh_reachable(win_host, is_windows=True):
        print(f"Ryzen: Linux host ryzen unreachable, using {win_host}", file=sys.stderr)
        return ("windows", win_host)
    raise RuntimeError(f"Neither ryzen nor {win_host} is reachable over SSH")


def perf_checkout_name(root: Path) -> str:
    resolved = root.resolve()
    name = resolved.parent.name if "worktrees" in resolved.parent.parts else resolved.name
    return name + "-" + hashlib.sha256(str(resolved).encode()).hexdigest()[:12]


def validate_worktree(name: str) -> str:
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", name):
        raise ValueError(f"Unsafe worktree name: {name}")
    return name


class RemoteWinLock:
    """Exclusive worktree lock on ryzen-win held by a live SSH session (exit 75 if busy)."""

    def __init__(self, host: str, lock_path: str):
        self.host = host
        self.lock_path = lock_path
        self.proc: subprocess.Popen | None = None
        self.stop = threading.Event()
        self.writer: threading.Thread | None = None

    def acquire(self) -> int:
        script = rf"""
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
# Windows PowerShell can stall an async console read issued before a byte
# arrives. Only read data known to be available on the redirected pipe.
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class RunnerPipe {{
 [DllImport("kernel32.dll")] public static extern IntPtr GetStdHandle(int n);
 [DllImport("kernel32.dll")] public static extern bool PeekNamedPipe(IntPtr h, IntPtr b, uint n, IntPtr r, out uint avail, IntPtr left);
}}
'@
$handle=[RunnerPipe]::GetStdHandle(-10)
$stream=[Console]::OpenStandardInput()
$lockPath = {ps_quote(self.lock_path)}
$parent = Split-Path -Parent $lockPath
if (-not (Test-Path -LiteralPath $parent)) {{ New-Item -ItemType Directory -Force -Path $parent | Out-Null }}
try {{
    $fs = [System.IO.File]::Open($lockPath, [System.IO.FileMode]::OpenOrCreate, [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None)
    # A previous controller may have disconnected during its build or run.
    # Both slot reuse and worktree clean must respect the surviving phase.
    $active = [IO.Path]::ChangeExtension($lockPath, '.active')
    if ($lockPath.EndsWith('.lock') -and [IO.File]::Exists($active)) {{
        [IO.File]::Open($active, 'Open', 'ReadWrite', 'None').Dispose()
    }}
}} catch [System.IO.IOException] {{
    Write-Output 'busy'
    exit 75
}}
try {{
    Write-Output 'locked'
    # Windows OpenSSH can leave stdin open after a disconnect. Never leave a
    # slot occupied forever, and never stop a remote process by a recycled PID.
    $timer = [Diagnostics.Stopwatch]::StartNew()
    while ($timer.ElapsedMilliseconds -lt 45000) {{
      $avail = [uint32]0
      if (![RunnerPipe]::PeekNamedPipe($handle,[IntPtr]::Zero,0,[IntPtr]::Zero,[ref]$avail,[IntPtr]::Zero)) {{ break }}
      if ($avail -gt 0) {{
        if ($stream.ReadByte() -ne 49) {{ break }}
        $timer.Restart()
      }}
      Start-Sleep -Milliseconds 250
    }}
}} finally {{
    $fs.Dispose()
}}
"""
        cmd = ssh_base(self.host) + [
            "powershell", "-NoProfile", "-NonInteractive", "-OutputFormat", "Text",
            "-EncodedCommand", encode_ps(script),
        ]
        self.proc = subprocess.Popen(
            cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", errors="replace",
        )
        assert self.proc.stdout is not None
        line = self.proc.stdout.readline().strip()
        if line == "locked":
            self.stop.clear()
            self.writer = threading.Thread(target=self.keep_alive, daemon=True)
            self.writer.start()
            return 0
        rc = self.release()
        return 75 if line == "busy" or rc == 75 else 76

    def keep_alive(self) -> None:
        assert self.proc and self.proc.stdin
        while not self.stop.wait(10):
            try:
                self.proc.stdin.write("1")
                self.proc.stdin.flush()
            except OSError:
                self.stop.set()

    def check(self) -> None:
        if self.stop.is_set() or self.proc is None or self.proc.poll() is not None:
            raise RuntimeError(f"Lost remote lock {self.lock_path}")

    def release(self) -> int:
        proc = self.proc
        if proc is None:
            return 0
        self.stop.set()
        if self.writer:
            self.writer.join()
            self.writer = None
            try:
                # Keep the pipe open until Windows has consumed the release.
                proc.stdin.write("0")
                proc.stdin.flush()
                proc.wait(timeout=5)
            except (OSError, subprocess.TimeoutExpired):
                pass
        self.proc = None
        try:
            proc.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()
        return proc.returncode


def collect_local_manifest(root: Path) -> dict[str, str]:
    manifest: dict[str, str] = {}
    root = root.resolve()
    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = Path(dirpath).relative_to(root)
        rel_posix = "" if rel_dir == Path(".") else rel_dir.as_posix()
        kept = []
        for d in sorted(dirnames):
            if d in SYNC_EXCLUDE_DIRS or d == "build" or d.startswith(("build-", "cmake-build-")):
                continue
            if not rel_posix and d in SYNC_EXCLUDE_ROOT_DIRS:
                continue
            sub = f"{rel_posix}/{d}" if rel_posix else d
            if sub in SYNC_EXCLUDE_SUBPATHS:
                continue
            kept.append(d)
        dirnames[:] = kept
        for fname in sorted(filenames):
            if fname == ".DS_Store" or fname.startswith(".env") or fname.endswith((".local.toml", ".sav")):
                continue
            fpath = Path(dirpath) / fname
            if fpath.is_symlink() or not fpath.is_file():
                continue
            rel_file = f"{rel_posix}/{fname}" if rel_posix else fname
            manifest[rel_file] = hashlib.sha256(fpath.read_bytes()).hexdigest()
    return manifest


def sync_source(host: str, root: Path, state_dir: str, *, slot_files: dict[str, str] | None = None) -> tuple[int, int]:
    """Incremental SHA-256 sync from Mac to ryzen-win preserving unchanged mtimes for Ninja."""
    source_dir = state_dir + r"\source"
    manifest_path = state_dir + r"\.sync-manifest.json"
    local_manifest = collect_local_manifest(root)
    # A previous worktree may predate the pool entirely. Use the controller's
    # matched PowerShell files without changing anything in the source checkout.
    controller = STORAGE.resolve().parents[2]
    overrides = {}
    if slot_files is not None and root.resolve() != controller:
        for name in ("common.ps1", "messages.ru.json", "ryzen-storage.ps1", "island-remote.ps1"):
            rel = f"scripts/windows/{name}"
            overrides[rel] = controller / rel
            local_manifest[rel] = hashlib.sha256(overrides[rel].read_bytes()).hexdigest()

    read_script = f"""
$src = {ps_quote(source_dir)}
$man = {ps_quote(manifest_path)}
if ((Test-Path -LiteralPath $src) -and (Test-Path -LiteralPath $man)) {{
    Get-Content -LiteralPath $man -Raw -Encoding UTF8
}} else {{
    Write-Output '{{}}'
}}
"""
    if slot_files is not None:
        remote_manifest = slot_files
    else:
        res = run_ps(host, read_script)
        if res.returncode != 0:
            raise RuntimeError(f"Failed to read remote sync manifest: {res.stderr.strip()}")
        remote_manifest = json.loads(res.stdout.strip() or "{}")
    if not isinstance(remote_manifest, dict):
        raise ValueError("Invalid source manifest")
    for rel in (*remote_manifest, *local_manifest):
        path = PureWindowsPath(rel)
        if path.anchor or ".." in path.parts or ":" in rel or not path.name:
            raise ValueError(f"Invalid source path: {rel!r}")

    to_upload = sorted(k for k, h in local_manifest.items() if remote_manifest.get(k) != h)
    to_delete = sorted(k for k in remote_manifest if k not in local_manifest)
    if slot_files is not None and not to_upload and not to_delete:
        return (0, 0)

    prep_script = f"""
$ErrorActionPreference = 'Stop'
$src = {ps_quote(source_dir)}
if (-not (Test-Path -LiteralPath $src)) {{ New-Item -ItemType Directory -Force -Path $src | Out-Null }}
"""
    if to_delete:
        del_json = json.dumps(to_delete)
        prep_script += f"""
$delList = {ps_quote(del_json)} | ConvertFrom-Json
foreach ($rel in $delList) {{
    $target = Join-Path $src ($rel -replace '/', '\\')
    if (Test-Path -LiteralPath $target -PathType Leaf) {{ Remove-Item -LiteralPath $target -Force }}
}}
"""
    prep = run_ps(host, prep_script)
    if prep.returncode != 0:
        raise RuntimeError(f"Failed to prepare remote source dir: {prep.stderr.strip()}")

    if to_upload or (slot_files is None and (to_delete or not remote_manifest)):
        sync_mtime = int(time.time())

        def stamp_mtime(info: tarfile.TarInfo) -> tarfile.TarInfo:
            # Stamp changed files with the sync time (like rsync --no-times on Linux) so Ninja
            # rebuilds sources edited before the previous build while unchanged files keep old mtimes.
            info.mtime = sync_mtime
            return info

        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz", compresslevel=3) as tf:
            for rel in to_upload:
                tf.add(overrides.get(rel, root / rel), arcname="source/" + rel, recursive=False, filter=stamp_mtime)
            if slot_files is None:
                manifest_bytes = (json.dumps(local_manifest, sort_keys=True) + "\n").encode("utf-8")
                info = tarfile.TarInfo(name=".sync-manifest.json")
                info.size = len(manifest_bytes)
                info.mtime = sync_mtime
                tf.addfile(info, io.BytesIO(manifest_bytes))
        payload = buf.getvalue()
        # Use the builder's clock for Ninja, including when the client clock lags.
        tar_cmd = ssh_base(host) + [f'tar -xmzf - -C "{state_dir}"']
        upload = subprocess.run(tar_cmd, input=payload, capture_output=True, check=False)
        if upload.returncode != 0:
            raise RuntimeError(f"Remote tar extract failed: {upload.stderr.decode(errors='replace').strip()}")
    return (len(to_upload), len(to_delete))


def storage_ps(host: str, command: str, *, timeout: int | None = None) -> str:
    script = "$ErrorActionPreference = 'Stop'\n" + STORAGE.read_text(encoding="ascii") + "\n" + command
    result = run_ps(host, script, timeout=timeout)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"Storage command failed ({result.returncode})")
    return result.stdout.strip()


def result_hashes(root: Path) -> dict[str, str]:
    def failed(error: OSError) -> None:
        raise error

    hashes = {}
    for directory, dirs, files in os.walk(root, onerror=failed):
        for name in dirs + files:
            path = Path(directory) / name
            if path.is_symlink() or name == ".keep" or not (path.is_dir() or path.is_file()):
                raise ValueError(f"Protected result entry: {path}")
            if path.is_file():
                with path.open("rb") as stream:
                    hashes[path.relative_to(root).as_posix()] = hashlib.file_digest(stream, "sha256").hexdigest()
    if not hashes:
        raise ValueError(f"Empty result directory: {root}")
    return hashes


def verify_archive(directory: Path, expected: dict[str, str]) -> None:
    actual = result_hashes(directory)
    # macOS on SMB writes AppleDouble metadata alongside regular files. Never
    # skip a source file, an orphan ._ file or an unrecognized sidecar.
    for extra in actual.keys() - expected.keys():
        path = Path(extra)
        if path.name.startswith("._") and path.name[2:] and path.with_name(path.name[2:]).as_posix() in expected:
            with (directory / path).open("rb") as stream:
                if stream.read(8) == bytes.fromhex("00051607 00020000"):
                    del actual[extra]
    if actual != expected:
        raise RuntimeError(f"NAS copy differs from source: {directory}")


def archive_results(local_out: Path, relative: Path) -> dict[str, str]:
    """Write to the controller's mounted NAS, not the Windows player's read-only share."""
    default = "/Volumes/shared/gothic-ai" if sys.platform == "darwin" else "/mnt/shared/gothic-ai"
    root = Path(os.environ.get("GOTHIC_NAS_ROOT", default)).expanduser().absolute()
    dest = root / "archive" / "ryzen-win" / relative
    if ".." in relative.parts or relative.is_absolute() or any(p.is_symlink() for p in (dest, *dest.parents)):
        raise ValueError(f"Unsafe NAS path: {dest}")
    if not root.is_dir() or not any(p.is_mount() for p in (root, *root.parents) if p.parent != p):
        raise RuntimeError(f"NAS is not mounted: {root}")
    source = result_hashes(local_out)
    staging = dest.with_name(f".{dest.name}-{uuid.uuid4().hex}.partial")
    if not dest.exists():
        shutil.copytree(local_out, staging, symlinks=True, copy_function=shutil.copyfile)
        verify_archive(staging, source)
        staging.rename(dest)
    else:
        verify_archive(dest, source)
    print(f"Ryzen: verified {len(source)} files at {dest}", flush=True)
    return source


def retire_results(host: str, root: str, remote: str, hashes: dict[str, str]) -> None:
    # A previous bench may have handed this path to another run. Compare the
    # actual bytes again immediately before removing the archived copy.
    storage_ps(host, f"""
$dir = {ps_quote(remote)}
Assert-RunnerPath $dir {ps_quote(root)}
$expected = {ps_quote(json.dumps(hashes))} | ConvertFrom-Json
$actual = Get-RunnerHashes $dir
if ($actual.Count -ne {len(hashes)}) {{ throw "Result file count changed: $dir" }}
foreach ($prop in $expected.PSObject.Properties) {{
    if ($actual[$prop.Name] -ne $prop.Value) {{ throw "Result changed: $($prop.Name)" }}
}}
Remove-Item -LiteralPath $dir -Recurse -Force
""")


def download_dir(host: str, remote_dir: str, local_out: Path) -> None:
    empty = not local_out.exists() or not any(local_out.iterdir())
    tar_cmd = ssh_base(host) + [f'tar -cf - -C "{remote_dir}" .']
    with subprocess.Popen(tar_cmd, stdout=subprocess.PIPE) as proc:
        assert proc.stdout is not None
        with tarfile.open(fileobj=proc.stdout, mode="r|*") as tf:
            for entry in tf:
                if not (entry.isfile() or entry.isdir()):
                    raise ValueError(f"Unsupported result entry: {entry.name}")
                tf.extract(entry, local_out, filter="data")
        while proc.stdout.read(65536):
            pass
        if proc.wait():
            raise RuntimeError(f"Failed to download {remote_dir}")

    # Only new, single-run output directories marked by run_perf_1440p.ps1
    # participate. Preserve legacy downloads and arbitrary user directories.
    meta = local_out / "run_meta.json"
    remote = PureWindowsPath(remote_dir)
    root = PureWindowsPath(os.environ.get("RYZEN_WIN_ROOT", WIN_ROOT_DEFAULT))
    if not empty or not meta.is_file() or not remote.is_relative_to(root) or ".." in remote.parts:
        return
    parts = remote.relative_to(root).parts
    if len(parts) != 4 or parts[1] != "runs":
        return
    try:
        record = json.loads(meta.read_text(encoding="utf-8-sig"))
        token = record.get("ryzen_archive_id") if isinstance(record, dict) else None
        if isinstance(token, str) and re.fullmatch("[0-9a-f]{32}", token) and record.get("out_dir") == str(remote):
            hashes = archive_results(local_out, Path("perf", *parts, token))
            retire_results(host, str(root), remote_dir, hashes)
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
        print(f"Ryzen: preserving {remote_dir}: {exc}", file=sys.stderr)


def island_phase(host: str, action: str, slot: str, worktree_state: str, run_dir: str,
                 target: str | None = None, benchmark: bool = False) -> int:
    remote_ps = rf"{slot}\source\scripts\windows\island-remote.ps1"
    options = f"-Target {ps_quote(target)}" if target else ""
    if benchmark:
        options += " -Benchmark"
    script = f"""
$ErrorActionPreference = 'Stop'
$guard = [IO.File]::Open({ps_quote(slot + '.active')}, 'OpenOrCreate', 'ReadWrite', 'None')
try {{
    $worktreeGuard = [IO.File]::Open({ps_quote(worktree_state + '.active')}, 'OpenOrCreate', 'ReadWrite', 'None')
    & powershell -NoProfile -ExecutionPolicy Bypass -File {ps_quote(remote_ps)} -Action {action} -StateDir {ps_quote(slot)} -RunDir {ps_quote(run_dir)} {options}
    exit $LASTEXITCODE
}} finally {{
    if ($worktreeGuard) {{ $worktreeGuard.Dispose() }}
    $guard.Dispose()
}}
"""
    return run_ps(host, script, capture=False).returncode


def cmd_island(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    target = getattr(args, "target", None)
    if target is None:
        out = Path(args.out).resolve()
        out.mkdir(parents=True, exist_ok=True)
        if any(out.iterdir()):
            print("island: result directory must be empty", file=sys.stderr)
            return 76

    worktree = validate_worktree(args.worktree)
    host = args.host
    win_root = args.win_root.rstrip("\\")
    worktree_state = rf"{win_root}\e2e\{worktree}"
    lock_path = rf"{worktree_state}.lock"
    run_id = time.strftime("run-%Y%m%dT%H%M%S", time.gmtime()) + f"-{uuid.uuid4().hex}"
    kind = "runtime" if target else "island"
    run_dir = rf"{worktree_state}\{kind}\{run_id}"
    started = time.monotonic()

    lock = RemoteWinLock(host, lock_path)
    lock_rc = lock.acquire()
    if lock_rc != 0:
        if lock_rc == 75:
            print(f"island: worktree {worktree} is busy on {host}", file=sys.stderr)
        else:
            print(f"island: failed to acquire lock on {host}", file=sys.stderr)
        return lock_rc

    slot_lock = None
    run_finished = False
    archived = False
    try:
        profile = "-Benchmark" if getattr(args, "benchmark", False) else ""
        order = storage_ps(host, f"Get-RunnerSlotOrder {ps_quote(win_root)} '' "
                           f"@(Get-RunnerOptions RelWithDebInfo {profile})").split()
        if sorted(order) != ["1", "2"]:
            raise RuntimeError(f"Invalid slot order: {order}")
        for index in order:
            slot = rf"{win_root}\island-pool\slot-{index}"
            candidate = RemoteWinLock(host, slot + ".lock")
            rc = candidate.acquire()
            if rc == 0:
                slot_lock = candidate
                break
            if rc != 75:
                raise RuntimeError(f"Cannot lock {slot}")
        if slot_lock is None:
            print(f"island ({host}): both build slots are busy", file=sys.stderr)
            return 75
        print(f"island ({host}): {worktree} using {slot}", flush=True)
        t0 = time.monotonic()
        files = json.loads(storage_ps(host, f"Initialize-IslandSlot {ps_quote(slot)}"))
        slot_lock.check()
        uploaded, deleted = sync_source(host, root, slot, slot_files=files)
        print(f"island ({host}): synced +{uploaded}/-{deleted} files in {time.monotonic() - t0:.1f}s", flush=True)

        t1 = time.monotonic()
        slot_lock.check()
        lock.check()
        rc = island_phase(host, "build", slot, worktree_state, run_dir, target, getattr(args, "benchmark", False))
        if target:
            return rc if rc in (0, 1, 75) else 76
        if rc:
            return rc if rc in (1, 75) else 76
        print(f"island ({host}): build + contract ok in {time.monotonic() - t1:.1f}s", flush=True)

        t2 = time.monotonic()
        slot_lock.check()
        lock.check()
        rc = island_phase(host, "run", slot, worktree_state, run_dir)
        if rc not in (0, 1):
            print(f"island ({host}): preserving interrupted run at {run_dir}", file=sys.stderr)
            return 75 if rc == 75 else 76
        run_finished = True
        slot_lock.release()
        slot_lock = None
        print(f"island ({host}): run finished (exit {rc}) in {time.monotonic() - t2:.1f}s", flush=True)

        remote_output = rf"{run_dir}\output"
        download_dir(host, remote_output, out)
        try:
            hashes = archive_results(out, Path("island", worktree, run_id))
            retire_results(host, win_root, remote_output, hashes)
            archived = True
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
            print(f"island ({host}): archive incomplete: {exc}", file=sys.stderr)

        report_path = out / "report.json"
        if report_path.is_file():
            report = json.loads(report_path.read_text(encoding="utf-8"))
            report["total_seconds"] = int(time.monotonic() - started)
            report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

        check_script = Path(__file__).with_name("island_check.py")
        chk = subprocess.run([sys.executable, str(check_script), str(out)], check=False)
        return chk.returncode
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError, tarfile.TarError) as exc:
        print(f"island ({host}): {exc}", file=sys.stderr)
        return 76
    finally:
        if slot_lock is not None:
            slot_lock.release()
        try:
            if run_finished:
                if not archived:
                    print(f"island ({host}): preserving remote output at {run_dir}\\output", file=sys.stderr)
                # Remove only known scratch data. Preserve any other files left in the run.
                storage_ps(host, f"""
$run = {ps_quote(run_dir)}
Assert-RunnerPath $run {ps_quote(win_root)}
foreach ($sub in 'frames', 'home', 'data') {{
    $p = Join-Path $run $sub
    if (Test-Path -LiteralPath $p) {{
        Get-RunnerFiles ([IO.DirectoryInfo]::new($p)) | Out-Null
        Remove-Item -LiteralPath $p -Recurse -Force
    }}
}}
if ({int(archived)}) {{
    [IO.File]::Delete((Join-Path $run 'route.txt'))
    [IO.Directory]::Delete($run, $false)
}}
""", timeout=30)
        except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
            print(f"island ({host}): cleanup failed for {run_dir}: {exc}", file=sys.stderr)
        finally:
            lock.release()


def cmd_clean(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    worktree = validate_worktree(args.worktree)
    host = args.host
    win_root = args.win_root.rstrip("\\")
    worktree_state = rf"{win_root}\e2e\{worktree}"
    perf_state = rf"{win_root}\perf-stand\{perf_checkout_name(root)}"
    lock_path = rf"{worktree_state}.lock"

    lock = RemoteWinLock(host, lock_path)
    lock_rc = lock.acquire()
    if lock_rc != 0:
        if lock_rc == 75:
            print(f"Ryzen ({host}): worktree {worktree} is busy", file=sys.stderr)
        return lock_rc

    try:
        clean_script = f"""
$ErrorActionPreference = 'Stop'
foreach ($p in @({ps_quote(worktree_state)}, {ps_quote(perf_state)})) {{
    if (Test-Path -LiteralPath $p) {{
        Remove-Item -LiteralPath $p -Recurse -Force
    }}
}}
"""
        res = run_ps(host, clean_script)
        if res.returncode != 0:
            print(res.stderr.strip() or res.stdout.strip(), file=sys.stderr)
            return 1
    finally:
        lock.release()

    # Best-effort removal of now-released lock file.
    rm_lock = f"Remove-Item -LiteralPath {ps_quote(lock_path)} -Force -ErrorAction SilentlyContinue"
    try:
        run_ps(host, rm_lock, timeout=15)
    except (OSError, subprocess.SubprocessError):
        print(f"Ryzen ({host}): warning: could not remove lock file {lock_path}", file=sys.stderr)
    print(f"Ryzen ({host}): removed {worktree_state} and {perf_state}")
    return 0


def cmd_du(args: argparse.Namespace) -> int:
    host = args.host
    win_root = args.win_root.rstrip("\\")
    drive = win_root[0].upper()
    du_script = f"""
$ProgressPreference = 'SilentlyContinue'
$drv = Get-PSDrive -Name {ps_quote(drive)} -ErrorAction SilentlyContinue
$freeGiB = if ($drv) {{ [math]::Round($drv.Free / 1GB, 1) }} else {{ '?' }}
$system = [IO.DriveInfo]::new($env:SystemDrive)
Write-Output "System $($system.Name) free $([math]::Round($system.AvailableFreeSpace / 1GB, 2))GiB (minimum 4GiB)"
$e2eRoot = {ps_quote(win_root + r'\e2e')}
$items = @()
if (Test-Path -LiteralPath $e2eRoot) {{
    foreach ($d in (Get-ChildItem -LiteralPath $e2eRoot -Directory -ErrorAction SilentlyContinue | Sort-Object Name)) {{
        $bytes = (Get-ChildItem -LiteralPath $d.FullName -Recurse -File -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum
        if ($null -eq $bytes) {{ $bytes = 0 }}
        $mib = [math]::Round($bytes / 1MB, 1)
        $items += "$($d.Name)=$($mib)MiB"
    }}
}}
$summary = if ($items.Count -gt 0) {{ $items -join ', ' }} else {{ 'none' }}
$root = {ps_quote(win_root)}
foreach ($name in 'island-pool\\slot-1', 'island-pool\\slot-2', 'island-pool\\sccache', 'base-cache', 'scratch') {{
    $dir = Join-Path $root $name
    if (Test-Path -LiteralPath $dir) {{
        $size = (Get-ChildItem -LiteralPath $dir -File -Recurse -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
        Write-Output "$name=$([math]::Round($size / 1MB, 1))MiB"
    }}
}}
Write-Output "Ryzen ({host}): disk {drive}: free ${{freeGiB}}GiB; e2e worktrees: $summary"
"""
    res = run_ps(host, du_script)
    if res.returncode != 0:
        print(res.stderr.strip() or res.stdout.strip(), file=sys.stderr)
        return 1
    print(res.stdout.strip())
    return 0


def cmd_resolve(args: argparse.Namespace) -> int:
    try:
        platform, host = resolve_host(args.requested, args.win_host)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 76
    print(f"{platform} {host}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_res = sub.add_parser("resolve-host")
    p_res.add_argument("--requested", default=os.environ.get("RYZEN_HOST", ""))
    p_res.add_argument("--win-host", default=os.environ.get("RYZEN_WIN_HOST", WIN_HOST_DEFAULT))
    p_res.set_defaults(func=cmd_resolve)

    p_isl = sub.add_parser("island")
    p_isl.add_argument("root")
    p_isl.add_argument("worktree")
    p_isl.add_argument("out")
    p_isl.add_argument("--host", default=os.environ.get("RYZEN_WIN_HOST", WIN_HOST_DEFAULT))
    p_isl.add_argument("--win-root", default=os.environ.get("RYZEN_WIN_ROOT", WIN_ROOT_DEFAULT))
    p_isl.set_defaults(func=cmd_island)

    build = sub.add_parser("build", help="Build one engine executable or run a check-* target in a shared slot")
    build.add_argument("root")
    build.add_argument("worktree")
    build.add_argument("target", type=validate_worktree)
    build.add_argument("--benchmark", action="store_true", help="Enable frame and cadence profiling")
    build.add_argument("--host", default=os.environ.get("RYZEN_WIN_HOST", WIN_HOST_DEFAULT))
    build.add_argument("--win-root", default=os.environ.get("RYZEN_WIN_ROOT", WIN_ROOT_DEFAULT))
    build.set_defaults(func=cmd_island)

    p_clean = sub.add_parser("clean")
    p_clean.add_argument("root")
    p_clean.add_argument("worktree")
    p_clean.add_argument("--host", default=os.environ.get("RYZEN_WIN_HOST", WIN_HOST_DEFAULT))
    p_clean.add_argument("--win-root", default=os.environ.get("RYZEN_WIN_ROOT", WIN_ROOT_DEFAULT))
    p_clean.set_defaults(func=cmd_clean)

    p_du = sub.add_parser("du")
    p_du.add_argument("--host", default=os.environ.get("RYZEN_WIN_HOST", WIN_HOST_DEFAULT))
    p_du.add_argument("--win-root", default=os.environ.get("RYZEN_WIN_ROOT", WIN_ROOT_DEFAULT))
    p_du.set_defaults(func=cmd_du)

    parsed = parser.parse_args(argv)
    return parsed.func(parsed)


if __name__ == "__main__":
    raise SystemExit(main())
