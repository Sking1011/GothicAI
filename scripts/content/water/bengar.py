"""Reconstruct the Bengar plunge directly from native ST-FLIP markers."""
import argparse
import json
from pathlib import Path
import numpy as np
import stflip_streams as streams


def bake(site_dir, cache, out, first, last, overlap):
    site = json.loads((site_dir / "site.json").read_text())
    run = json.loads((cache.parent / "run_meta.json").read_text())
    meta = json.loads((cache / "stflip_meta.json").read_text())
    if (meta["frame_start"] > first or meta["frame_end_baked"] < last
            or not np.isclose(meta["dx"], run["dx_m"])
            or not np.allclose(meta["origin"], run["domain_min"])):
        raise ValueError("Incomplete or mismatched ST-FLIP cache")
    if site["site_id"] != "bengar" or [v["lip"] for v in run["inflows"]] != [1,1,1,2,3,3,3]:
        raise ValueError("Expected the three Bengar feeds")
    origin = np.asarray(site["origin_blender_m"])
    top = max(v["z"][1] for v in run["inflows"])
    with np.load(cache / f"stflip_{first:06}.npz") as data:
        p, ids, v = streams.stream_particles(data, None, run)
    guides = streams.extract_streams(p, v, ids, origin, top, run["fps"])
    guides["pool"], guides["mask"] = streams.pool_grid(site_dir/"orig_pool.obj", (-1.5,-4.6), 17., origin)
    meta = dict(origin_blender_m=origin.tolist(), site={"site_id":"bengar"},
                sheet_bounds={"z_max_m":top}, flow_dir_blender_xy=site["flow_dir_blender_xy"])
    out.mkdir(exist_ok=True, parents=True)
    (out/"streams.json").write_text(json.dumps(guides, allow_nan=False))
    (out/"hotspots.json").write_text(json.dumps(meta))
    streams.refresh_profiles(cache, out, first, last, overlap)
    streams.write_surface(None, out, first, overlap, cache, None, run["dx_m"], run)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    cli.add_argument("cache", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    bake(args.site, args.cache, args.output, 99, 146, 6)
