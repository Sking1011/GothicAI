"""Summarize three alternating, paired runs per path. Pass run folders in launch order."""
import argparse
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path


VIEWS = ("wide", "close", "side")


def load(path):
    info = json.loads((path / "run.json").read_text(encoding="utf-8-sig"))
    if info["capture"] or info["app"] not in ("native", "game") or info["scene"] not in ("empty", "falls"):
        raise ValueError(f"{path}: expected a timing run")
    with (path / "cadence.csv").open(encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    times = {}
    if len(rows) != len(VIEWS) * 960:
        raise ValueError(f"{path}: incomplete run")
    for i, view in enumerate(VIEWS):
        samples = []
        for k, row in enumerate(rows[i*960:(i+1)*960], 1):
            t = float(row["elapsed_ms"])
            if row["view"] != view or int(row["frame"]) != k or not math.isfinite(t) or t <= 0:
                raise ValueError(f"{path}: invalid sample {row}")
            samples.append(t)
        times[view] = (statistics.mean(samples), sorted(samples)[911])
    return info, times


def report(paths):
    versions = {}
    series = defaultdict(list)
    for path in paths:
        info, times = load(path)
        app = info["app"]
        if versions.setdefault(app, info["sha256"]) != info["sha256"]:
            raise ValueError(f"{path}: binary changed")
        series[app].append((info["scene"], times))
    print("app,view,off_ms,on_ms,off_fps,on_fps,paired_ms,paired_fps_loss,on_p95_ms,min_delta_ms,max_delta_ms")
    for app in ("native", "game"):
        runs = series[app]
        if len(runs) != 6:
            raise ValueError(f"{app}: require three pairs")
        pairs = [dict(runs[i:i+2]) for i in range(0, 6, 2)]
        if any(len(pair) != 2 for pair in pairs):
            raise ValueError(f"{app}: pair must include both modes")
        for view in VIEWS:
            off = [p["empty"][view][0] for p in pairs]
            on = [p["falls"][view][0] for p in pairs]
            deltas = [b-a for a, b in zip(off, on)]
            losses = [1000/a - 1000/b for a, b in zip(off, on)]
            med = statistics.median
            stats = (med(off), med(on), 1000/med(off), 1000/med(on), med(deltas), med(losses),
                     med(p["falls"][view][1] for p in pairs), min(deltas), max(deltas))
            print(app, view, *(f"{v:.4f}" for v in stats), sep=",")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", type=Path, nargs=12)
    args = parser.parse_args()
    if len({p.resolve() for p in args.paths}) != 12:
        parser.error("Pass twelve distinct timing folders")
    report(args.paths)
