"""Synthetic telemetry for the three measured cluster-pages-return laps."""

import csv
import json
from pathlib import Path
import shutil
import sys

from PIL import Image
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cluster_pages_report as report


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


@pytest.fixture
def run(tmp_path):
    route = {"kind": "route_end", "length_cm": 1000, "elapsed_ms": 2000, "speed_cm_s": 500, "pass": True}
    ready = {"kind": "streaming_ready", "pass": True}
    events = [ready, route, ready]
    samples, frames = [], []
    for lap in range(1, 4):
        segment = f"streaming-flythrough/lap-{lap}"
        events.extend([
            {"kind": "perf_segment", "segment": segment, "camera_cm": [1, 2, 3]},
            route.copy(),
            {"kind": "streaming_end", "segment": segment, "gpu_mb": 3050.5,
             "cluster_pool_uploads": 6, "cluster_pool_reloads": 3, "cluster_pool_evictions": 4,
             "tex_visible_shortfall_seconds": 0.0000238, "tex_visible_shortfall_duration_seconds": 0.0000119,
             "tex_loads_started": 1, "tex_promoted": 0, "tex_demoted": 1},
            ready.copy(),
        ])
        for i in range(4):
            samples.append({
                "segment": segment, "frame": i + 1,
                "tex_device_usage_bytes": (3000, 3050, 3010, 3020)[i] * report.MIB,
                "tex_device_budget_bytes": 15000 * report.MIB, "tex_device_measured": 1,
                "tex_target_bytes": 3750 * report.MIB, "tex_live_bytes": 4000 + i,
                "tex_peak_bytes": 9999, "tex_evicted": 2 + i, "tex_reloaded": 1 + i,
                "tex_visible_shortfall_n": i % 3, "cluster_pool_resident_pages": 40 + i,
                "cluster_pool_root_pages": 10, "cluster_pool_streaming_pages": 30 + i,
                "cluster_pool_active_instances": 12, "cluster_pool_pending_io": (0, 4, 2, 1)[i],
                "cluster_pool_uploads": 100 + i, "cluster_pool_reloads": 20 + i,
                "cluster_pool_evictions": 30 + i, "cluster_pool_capacity_bytes": 8 * report.MIB,
                "cluster_pool_budget_bytes": 80 * report.MIB,
            })
        for frame, start_ms, outcome in ((0, 0, 1), (1, 4, 2), (1, 10, 1), (2, 30, 1), (3, 100, 3)):
            start = (lap * 200 + start_ms) * 1_000_000
            frames.append({"segment": segment, "frame": frame, "attempt": len(frames),
                           "begin_ns": start, "end_ns": start + 1, "encode_record_ns": 5_000_000,
                           "encode_shadows_first_ns": start + 4_000_000, "gbuffer_record_last_ns": start + 1_000_000,
                           "outcome": outcome, "overflow": 0, "gpu_done": 1,
                           "fence_poll_ns": 2_000_000 if outcome == 1 else 0,
                           "gpu_ns": 10_000_000 if outcome == 1 else 80_000_000})
        Image.new("RGB", (2, 1)).save(tmp_path / f"return-lap-{lap}.png")
        settled = Image.new("RGB", (2, 1))
        settled.putpixel((0, 0), (255, 255, 255))
        settled.save(tmp_path / f"return-lap-{lap}-settled.png")
    return tmp_path, events, samples, frames


def save(run):
    root, events, samples, frames = run
    write_csv(root / "streaming.csv", samples)
    write_csv(root / "frameprofile.csv", frames)
    (root / "events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events), encoding="utf-8")
    return root


def test_lap_metrics_and_return_frames(run):
    root = save(run)
    (root / "log.txt").write_text("root budget exhausted\n", encoding="utf-8")
    out = root / "summary.json"
    md = root / "summary.md"
    assert report.main([str(root), "--label", "pool80", "--json", str(out), "--md", str(md)]) == 0
    data = json.loads(out.read_text(encoding="utf-8"))["runs"][0]
    assert data["root_budget_warnings"] == 1
    assert data["fps"] == pytest.approx(1000 / 15)
    assert data["timings"]["frame_ms"]["count"] == 6
    assert data["timings"]["with_reloads_ms"]["p99"] == 20
    assert data["timings"]["without_reloads_ms"] is None
    assert data["timings"]["fence_poll_ms"]["p50"] == 2
    assert len(data["laps"]) == 3
    lap = data["laps"][1]
    assert lap["frames"] == 3 and lap["capture_frames"] == [3]
    assert lap["frame_ms"]["p50"] == 15 and lap["frame_ms"]["p99"] == pytest.approx(19.9)
    assert lap["gpu_ms"]["max"] == 10
    assert lap["texture_peak_bytes"] == 4003
    assert lap["texture_target_bytes"] == 3750 * report.MIB
    assert lap["texture_visible_shortfall"] == {
        "duration_seconds": 0.0000119, "texture_seconds": 0.0000238, "peak_textures": 2}
    assert lap["return_frame"]["mean_abs_diff"] == 127.5
    assert lap["return_frame"]["max_abs_diff"] == 255
    assert lap["cluster_pool"]["streaming_pages_peak"] == 33
    assert "| pool80 | lap-2 | 80 | 3050.000 / 3020.000 | 43 / 10 / 33 | 6 / 3 / 4 | 4 / 1 | 11.9 |" in (
        md.read_text(encoding="utf-8"))


def test_no_stale_or_zero_vram_for_unmeasured_return(run):
    _, _, samples, _ = run
    for row in samples[:5]:
        row["tex_device_measured"] = 0
    samples[7]["tex_device_measured"] = 0
    report_data = report.analyze_run(save(run))
    first, second, _ = report_data["laps"]
    assert first["vram_usage_end_bytes"] is None and first["vram_usage_peak_bytes"] is None
    assert second["vram_usage_end_bytes"] is None and second["vram_usage_peak_bytes"] == 3050 * report.MIB
    assert "| - / - |" in report.format_markdown({"runs": [report_data]})


def test_wet_onset_matches_attempt_and_next_streaming_sample(run):
    root = save(run)
    (root / "frameprofile.csv.gpu.csv").write_text(
        "attempt,labels,gpu_ns,valid\n0,WetSurfaces,1000,0\n2,WetSurfaces,50000,1\n"
        "2,SurfaceRefl-apply,25000,1\n2,UI,1000,1\n3,WetSurfaces,30000,1\n", encoding="utf-8")
    data = report.analyze_run(root, "wet")
    laps = data["laps"]
    assert laps[0]["first_wet_frame"] == {
        "frame": 1, "frame_ms": 20, "encode_record_ms": 5, "after_gbuffer_to_shadows_ms": 3,
        "reloads": 1, "passes_ms": {"WetSurfaces": 0.05, "SurfaceRefl-apply": 0.025}}
    assert laps[1]["first_wet_frame"] is None
    table = report.format_markdown({"runs": [data]})
    assert "| G-buffer to shadows CPU ms |" in table
    assert "| wet | lap-1 | 1 | 20.000 | 5.000 | 3.000 | 1 |" in table


def test_different_cameras_across_runs_are_rejected(run, tmp_path_factory, capsys):
    first = shutil.copytree(save(run), tmp_path_factory.mktemp("comparison") / "first")
    for event in run[1]:
        if event["kind"] == "perf_segment":
            event["camera_cm"][0] += 2000
    assert report.main([str(first), str(save(run))]) == 2
    assert "camera positions differ" in capsys.readouterr().err


@pytest.mark.parametrize("allowed", [False, True])
def test_post_bench_exit_requires_explicit_allowance(run, allowed):
    root = save(run)
    meta = {"bench_done": True, "oom_detected": False, "timed_out": False, "drawable_verified": True,
            "width": 2, "height": 1, "exit_code": -1073741819, "post_bench_exit_allowed": allowed}
    (root / "run_meta.json").write_text(json.dumps(meta), encoding="utf-8")
    assert report.main([str(root)]) == (0 if allowed else 2)


@pytest.mark.parametrize("damage", [
    "warmup", "route", "camera", "lap", "split", "capture", "overflow", "frame", "truncated",
    "counter", "reset", "malformed", "inactive", "pages", "shot", "resolution", "duration", "timeout",
    "missing_ready", "failed_ready", "abort",
])
def test_bad_input_fails_without_writing_summary(run, damage, capsys):
    root, events, samples, frames = run
    if damage == "warmup":
        events.pop(1)
    elif damage == "route":
        events[4]["pass"] = False
    elif damage == "camera":
        events[7]["camera_cm"] = [5, 6, 7]
    elif damage == "lap":
        del events[7:]
        del samples[4:]
        del frames[5:]
    elif damage == "split":
        frames.insert(2, dict(frames[1], segment=""))
    elif damage == "capture":
        frames[-1]["outcome"] = 1
    elif damage == "overflow":
        frames[1]["overflow"] = 1
    elif damage == "frame":
        samples[-1]["frame"] = 3
    elif damage == "truncated":
        samples.pop()
    elif damage == "counter":
        events[5]["cluster_pool_reloads"] = 7
    elif damage == "reset":
        samples[2]["cluster_pool_evictions"] = 1
    elif damage == "malformed":
        samples[1]["cluster_pool_pending_io"] = ""
    elif damage == "inactive":
        for key in ("resident_pages", "root_pages", "streaming_pages"):
            samples[0]["cluster_pool_" + key] = 0
    elif damage == "pages":
        samples[3]["cluster_pool_root_pages"] += 1
    elif damage == "shot":
        (root / "return-lap-3-settled.png").unlink()
    elif damage == "resolution":
        for suffix in ("", "-settled"):
            Image.new("RGB", (3, 2)).save(root / f"return-lap-3{suffix}.png")
    elif damage == "duration":
        del events[5]["tex_visible_shortfall_duration_seconds"]
    elif damage == "missing_ready":
        events.pop()  # The settled PNG from an earlier run still exists.
    elif damage == "failed_ready":
        events[-1]["pass"] = False
    elif damage == "abort":
        events.append({"kind": "ragdoll_error", "reason": "streaming wait timed out"})
    elif damage == "timeout":
        (root / "run_meta.json").write_text('{"bench_done":false}', encoding="utf-8")
    out = root / "summary.json"
    assert report.main([str(save(run)), "--json", str(out)]) == 2
    assert "cluster_pages_report:" in capsys.readouterr().err
    assert not out.exists()
