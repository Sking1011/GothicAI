#!/usr/bin/env python3
"""Compare warm return laps from scripts/bench/cluster-pages-return.bench."""

import argparse
import csv
from itertools import groupby, pairwise
import json
import math
from pathlib import Path
import statistics
import sys

from perf_report import describe, read_gpu_passes, read_profile


MIB = 1024**2
SEGMENTS = [f"streaming-flythrough/lap-{index}" for index in range(1, 4)]
POOL_COUNTERS = ("uploads", "reloads", "evictions")
SAMPLE_FIELDS = (
    "frame", "tex_device_usage_bytes", "tex_device_budget_bytes", "tex_device_measured",
    "tex_target_bytes", "tex_live_bytes", "tex_evicted", "tex_reloaded", "tex_visible_shortfall_n",
    "cluster_pool_resident_pages", "cluster_pool_root_pages", "cluster_pool_streaming_pages",
    "cluster_pool_pending_io", "cluster_pool_active_instances", "cluster_pool_budget_bytes",
    "cluster_pool_capacity_bytes", "cluster_pool_uploads", "cluster_pool_reloads", "cluster_pool_evictions",
)


def split_laps(rows, path):
    laps = {}
    for segment, group in groupby(rows, key=lambda row: row["segment"]):
        if not segment:
            continue
        if segment in laps:
            raise ValueError(f"{path}: split or duplicate segment {segment}")
        laps[segment] = list(group)
    if list(laps) != SEGMENTS:
        raise ValueError(f"{path}: expected lap-1 through lap-3 in order, got {list(laps)}")
    return laps


def read_streaming(path):
    with path.open(newline="", encoding="utf-8") as stream:
        laps = split_laps(csv.DictReader(stream), path)
    for segment, rows in laps.items():
        for index, row in enumerate(rows, 1):
            for field in SAMPLE_FIELDS:
                try:
                    row[field] = int(row[field])
                    if row[field] < 0:
                        raise ValueError
                except (KeyError, ValueError, TypeError) as exc:
                    raise ValueError(f"{path}: {segment} sample {index}: invalid {field}") from exc
            pages = row["cluster_pool_resident_pages"]
            capacity = row["cluster_pool_capacity_bytes"]
            if (not pages or pages != row["cluster_pool_root_pages"] + row["cluster_pool_streaming_pages"]
                    or not pages * 65536 <= capacity <= row["cluster_pool_budget_bytes"]):
                raise ValueError(f"{path}: {segment} sample {index}: inactive or inconsistent cluster pool")
            if row["frame"] != index or row["tex_device_measured"] not in (0, 1):
                raise ValueError(f"{path}: {segment} sample {index}: invalid frame or measurement flag")
        for field in ("tex_evicted", "tex_reloaded", *(f"cluster_pool_{k}" for k in POOL_COUNTERS)):
            if any(a[field] > b[field] for a, b in pairwise(rows)):
                raise ValueError(f"{path}: {segment}: counter reset in {field}")
    return laps


def read_events(path):
    lap = ["perf_segment", "route_end", "streaming_end", "streaming_ready"]
    expected = ["streaming_ready", "route_end", "streaming_ready"] + lap * len(SEGMENTS)
    events = []
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            event = json.loads(line)
            kind = event["kind"]
            if kind in ("ragdoll_error", "streaming_error") or (kind == "streaming_ready" and event["pass"] is not True):
                raise ValueError(f"{path}: {kind}: {event.get('reason', 'streaming failed')}")
            if kind in lap:
                events.append(event)
    if [event["kind"] for event in events] != expected:
        raise ValueError(f"{path}: expected warm-up and three complete laps with streaming waits")
    warmup = events[1]
    starts, routes, ends = events[3::4], events[4::4], events[5::4]
    for route in [warmup, *routes]:
        if (route["pass"] is not True or route["length_cm"] <= 0 or route["elapsed_ms"] <= 0
                or route["speed_cm_s"] != 500 or route["length_cm"] != warmup["length_cm"]):
            raise ValueError(f"{path}: failed route or inconsistent length/speed")
    camera = starts[0]["camera_cm"]
    if len(camera) != 3 or not all(map(math.isfinite, camera)):
        raise ValueError(f"{path}: invalid camera position")
    for segment, start, end in zip(SEGMENTS, starts, ends):
        if (start["segment"] != segment or end["segment"] != segment
                or start["camera_cm"] != camera):
            raise ValueError(f"{path}: unexpected segment or return camera for {segment}")
        for key in ("tex_visible_shortfall_seconds", "tex_visible_shortfall_duration_seconds"):
            if not math.isfinite(end[key]) or end[key] < 0:
                raise ValueError(f"{path}: invalid {key} for {segment}")
    return camera, routes, ends


def first_wet_frame(submitted, times, samples, passes):
    """Correlate the first wet-surface marker with CPU time, without assigning it the full stall."""
    for i, frame_ms in enumerate(times):
        row = submitted[i]
        labels = passes.get(row["attempt"], {})
        if "WetSurfaces" not in labels:
            continue
        # sampleStreaming runs before prepareFrame, so installs appear at the next sample.
        return {
            "frame": row["frame"], "frame_ms": frame_ms,
            "encode_record_ms": row["encode_record_ns"] / 1e6,
            "after_gbuffer_to_shadows_ms": (row["encode_shadows_first_ns"] - row["gbuffer_record_last_ns"]) / 1e6,
            "reloads": samples[i+1]["cluster_pool_reloads"] - samples[i]["cluster_pool_reloads"],
            "passes_ms": {key: value / 1e6 for key, value in labels.items()
                          if key == "WetSurfaces" or key.startswith("SurfaceRefl-")},
        }
    return None


def frame_metrics(rows, samples, passes, series):
    name = rows[0]["segment"]
    if any(r["outcome"] not in (1, 2, 3) or r["overflow"] for r in rows):
        raise ValueError(f"{name}: failed or incomplete attempt")
    # TestBench increments perfFrame after FrameProfile::sample, before recording streaming.csv.
    rendered = [r for r in rows if r["outcome"] != 2]
    captures = [r["frame"] for r in rendered if r["outcome"] == 3]
    if len(captures) != 1 or [r["frame"] for r in rendered] != list(range(len(samples))):
        raise ValueError(f"{name}: missing return capture or frame/sample mismatch")
    # As in perf_report, include intervening FenceBusy time. Omit the capture and the hold after it.
    submitted = rendered[:captures[0]]
    times = [(b["begin_ns"] - a["begin_ns"]) / 1e6 for a, b in pairwise(submitted)]
    if not times or min(times) <= 0:
        raise ValueError(f"{name}: missing or invalid submitted intervals")
    # Pool complete intervals, never the gap between laps or the time spent taking a screenshot.
    series["frame_ms"].extend(times)
    for i, elapsed in enumerate(times):
        if "fence_poll_ns" in submitted[i]:
            series["fence_poll_ms"].append(submitted[i]["fence_poll_ns"] / 1e6)
        reloads = samples[i+1]["cluster_pool_reloads"] - samples[i]["cluster_pool_reloads"]
        series["with_reloads_ms" if reloads else "without_reloads_ms"].append(elapsed)
    gpu = [r["gpu_ns"] / 1e6 for r in submitted[:-1] if r.get("gpu_done") and r["gpu_ns"] > 0]
    return {"frames": len(submitted), "capture_frames": captures,
            "frame_ms": describe(times), "gpu_ms": describe(gpu) if gpu else None,
            "first_wet_frame": first_wet_frame(submitted, times, samples, passes) if passes else None}


def compare_frames(directory, name):
    from PIL import Image, ImageChops, ImageStat

    with (Image.open(directory / f"return-{name}.png") as first,
          Image.open(directory / f"return-{name}-settled.png") as settled):
        if first.size != settled.size:
            raise ValueError(f"{name}: return frame sizes differ")
        diff = ImageChops.difference(first.convert("RGB"), settled.convert("RGB"))
    return {"width": diff.width, "height": diff.height,
            "mean_abs_diff": statistics.fmean(ImageStat.Stat(diff).mean),
            "max_abs_diff": max(high for low, high in diff.getextrema())}


def pool_metrics(rows, event):
    last = rows[-1]
    pool = {key + "_end": last["cluster_pool_" + key]
            for key in ("resident_pages", "root_pages", "streaming_pages", "active_instances", "pending_io")}
    for key in ("resident_pages", "streaming_pages", "pending_io"):
        pool[key + "_peak"] = max(row["cluster_pool_" + key] for row in rows)
    for key in ("capacity_bytes", "budget_bytes"):
        pool[key] = last["cluster_pool_" + key]
    # The event brackets the full segment, including work before the first sample.
    for key in POOL_COUNTERS:
        field = "cluster_pool_" + key
        pool[key] = event[field]
        if not isinstance(pool[key], int) or pool[key] < last[field] - rows[0][field]:
            raise ValueError(f"{last['segment']}: inconsistent {field} delta")
    if pool["reloads"] > pool["uploads"]:
        raise ValueError(f"{last['segment']}: more reloads than uploads")
    return pool


def analyze_run(directory, label=None):
    meta_path = directory / "run_meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8-sig")) if meta_path.exists() else None
    if meta is not None and (not meta["bench_done"] or meta["oom_detected"] or meta["timed_out"]
                             or not meta["drawable_verified"]
                             or (meta["exit_code"] != 0 and meta.get("post_bench_exit_allowed") is not True)):
        raise ValueError(f"{directory}: incomplete run or unverified drawable")
    samples = read_streaming(directory / "streaming.csv")
    profile = directory / "frameprofile.csv"
    frames = split_laps(read_profile(profile)[0], profile)
    passes = read_gpu_passes(profile)
    camera, routes, ends = read_events(directory / "events.jsonl")
    laps = []
    series = {key: [] for key in ("frame_ms", "fence_poll_ms", "with_reloads_ms", "without_reloads_ms")}
    for segment, route, event in zip(SEGMENTS, routes, ends):
        name = segment.split("/")[-1]
        rows = samples[segment]
        last = rows[-1]
        measured = [r["tex_device_usage_bytes"] for r in rows if r["tex_device_measured"]]
        diff = compare_frames(directory, name)
        if meta and (diff["width"], diff["height"]) != (meta["width"], meta["height"]):
            raise ValueError(f"{directory}: unexpected return frame resolution")
        laps.append({
            "lap": name, "route_length_cm": route["length_cm"], "route_elapsed_ms": route["elapsed_ms"],
            **frame_metrics(frames[segment], rows, passes, series),
            "tempest_end_mib": event["gpu_mb"],
            "vram_measured_frames": len(measured),
            "vram_usage_peak_bytes": max(measured, default=None),
            "vram_usage_end_bytes": last["tex_device_usage_bytes"] if last["tex_device_measured"] else None,
            "vram_budget_end_bytes": last["tex_device_budget_bytes"],
            "texture_target_bytes": last["tex_target_bytes"],
            "texture_peak_bytes": max(r["tex_live_bytes"] for r in rows),
            "texture_live_end_bytes": last["tex_live_bytes"],
            "texture_reloaded_delta": last["tex_reloaded"] - rows[0]["tex_reloaded"],
            "texture_evicted_delta": last["tex_evicted"] - rows[0]["tex_evicted"],
            "texture_loads_started": event["tex_loads_started"],
            "texture_promoted": event["tex_promoted"], "texture_demoted": event["tex_demoted"],
            "texture_visible_shortfall": {
                "duration_seconds": event["tex_visible_shortfall_duration_seconds"],
                "texture_seconds": event["tex_visible_shortfall_seconds"],
                "peak_textures": max(r["tex_visible_shortfall_n"] for r in rows),
            },
            "cluster_pool": pool_metrics(rows, event),
            "return_frame": diff,
        })
    log = directory / "log.txt"
    if not log.exists():
        log = directory / "game.log"
    fallback_count = (log.read_text(encoding="utf-8", errors="replace").count("root budget exhausted")
                      if log.exists() else None)
    timings = {key: {"count": len(values), **describe(values)} if values else None
               for key, values in series.items()}
    return {"label": label or directory.name, "camera_cm": camera, "laps": laps, "root_budget_warnings": fallback_count,
            "timings": timings, "fps": 1000 / timings["frame_ms"]["mean"],
            "device_peak_mib": meta.get("nvidia_smi_peak_used_mib") if meta else None}


def format_markdown(report):
    def mib(value):
        return "-" if value is None else f"{value / MIB:.3f}"

    lines = ["| Run | Lap | Pool MiB | VRAM peak / end MiB | Resident / root / streaming | "
             "Uploads / reloads / evictions | Pending IO peak / end | Visible shortfall µs | "
             "Frame p99 ms | Return frame / RGB MAE |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for run in report["runs"]:
        for lap in run["laps"]:
            pool = lap["cluster_pool"]
            duration = lap["texture_visible_shortfall"]["duration_seconds"]
            lines.append(
                f"| {run['label']} | {lap['lap']} | {pool['budget_bytes'] / MIB:g} | "
                f"{mib(lap['vram_usage_peak_bytes'])} / {mib(lap['vram_usage_end_bytes'])} | "
                f"{pool['resident_pages_end']} / {pool['root_pages_end']} / {pool['streaming_pages_end']} | "
                f"{pool['uploads']} / {pool['reloads']} / {pool['evictions']} | "
                f"{pool['pending_io_peak']} / {pool['pending_io_end']} | {duration * 1e6:g} | "
                f"{lap['frame_ms']['p99']:.3f} | {lap['capture_frames'][0]} / {lap['return_frame']['mean_abs_diff']:.2f} |")
    lines.extend(["", "| Run | Intervals | FPS | Frame p50 / p99 ms | Fence wait p50 ms |",
                  "|---|---:|---:|---:|---:|"])
    for run in report["runs"]:
        frame = run["timings"]["frame_ms"]
        wait = run["timings"]["fence_poll_ms"]
        median = f"{wait['p50']:.3f}" if wait else "-"
        lines.append(f"| {run['label']} | {frame['count']} | {run['fps']:.2f} | "
                     f"{frame['p50']:.3f} / {frame['p99']:.3f} | {median} |")
    wet = [(run["label"], lap["lap"], lap["first_wet_frame"])
           for run in report["runs"] for lap in run["laps"] if lap["first_wet_frame"]]
    if wet:
        lines.extend(["", "| Run | Lap | First WetSurfaces frame | Frame ms | Record ms | "
                      "G-buffer to shadows CPU ms | Page reloads |",
                      "|---|---|---:|---:|---:|---:|---:|"])
        for label, lap, row in wet:
            lines.append(f"| {label} | {lap} | {row['frame']} | {row['frame_ms']:.3f} | "
                         f"{row['encode_record_ms']:.3f} | {row['after_gbuffer_to_shadows_ms']:.3f} | "
                         f"{row['reloads']} |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", type=Path, nargs="+", help="run directories")
    parser.add_argument("--label", action="append", help="one per run directory")
    parser.add_argument("--json", type=Path, help="write JSON report")
    parser.add_argument("--md", type=Path, help="write Markdown table")
    args = parser.parse_args(argv)
    labels = args.label or [None] * len(args.runs)
    if len(labels) != len(args.runs):
        parser.error("--label must be repeated once per run directory")
    try:
        runs = [analyze_run(path, label) for path, label in zip(args.runs, labels)]
        if len({run["laps"][0]["route_length_cm"] for run in runs}) != 1:
            raise ValueError("route lengths differ across runs")
        if any(run["camera_cm"] != runs[0]["camera_cm"] for run in runs):
            raise ValueError("camera positions differ across runs")
        sizes = {(lap["return_frame"]["width"], lap["return_frame"]["height"])
                 for run in runs for lap in run["laps"]}
        if len(sizes) != 1:
            raise ValueError("return frame resolutions differ across laps or runs")
        report = {"runs": runs}
        table = format_markdown(report)
        data = json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        for path, content in ((args.json, data), (args.md, table)):
            if path:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
        print(table if args.json else data, end="")
    except (OSError, ValueError, TypeError, KeyError, ImportError) as exc:
        print(f"cluster_pages_report: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
