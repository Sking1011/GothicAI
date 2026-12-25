"""Reconstruct local ST-FLIP particles for the Cycles waterfall reference."""
import argparse
import json
from pathlib import Path
import sys
import time

import numpy as np


def particles_from(raw):
    """Read native ST-FLIP or millimetre-quantized analysis frames."""
    if 'positions_mm' in raw:
        return raw['positions_mm'].astype(np.float32)*.001
    return raw['positions']


def tiled_field(positions, dx, reconstruct, xp, limit=24_000_000):
    """Assemble density samples before polygonization so tiles share one isosurface."""
    h = dx * .5
    iterations = 16
    # ST-FLIP 0.24: Gaussian radius 16, two central differences per MCF
    # iteration, sphere support 1.5 samples. The world grid stays fixed.
    halo = 16 + 2 * iterations + 2
    low = np.floor(positions.min(0).astype(float)/h - 1.5).astype(int) - 5
    high = np.ceil(positions.max(0).astype(float)/h + 1.5).astype(int) + 6
    if np.prod(high-low) > 160_000_000:
        raise MemoryError("Use a smaller physical domain for this voxel size")
    values = np.zeros(tuple(high-low), np.float32)

    # Integer voxel coordinates make the float32 splat independent of crop origin.
    # An explicit stack releases each dense frame immediately after polygonization.
    pending = [(positions/h, low, high)]
    while pending:
        points, lo, hi = pending.pop()
        if not len(points):
            continue
        try:
            field = reconstruct(xp.asarray(points), dx=2.0, iterations=iterations,
                                grid_anchor=(0., 0., 0.), max_voxels=limit)
        except MemoryError:
            axis = int(np.argmax(hi-lo))
            if hi[axis]-lo[axis] <= halo:
                raise
            mid = (lo[axis]+hi[axis])//2
            left, right = hi.copy(), lo.copy()
            left[axis] = right[axis] = mid
            pending.append((points[points[:, axis] >= mid-halo], right, hi))
            pending.append((points[points[:, axis] <= mid+halo], lo, left))
            continue
        base = np.rint(field.origin).astype(int)
        a = np.maximum(lo, base)
        b = np.minimum(hi, base+field.density.shape)
        if np.all(a < b):
            src = field.density[tuple(map(slice, a-base, b-base))]
            values[tuple(map(slice, a-low, b-low))] = src if xp is np else xp.asnumpy(src)
        del field
    return values, low*h, h


def retract(field, origin, h, positions, velocities):
    """Move a thin, stretching bridge's density into its rims, in particle space."""
    # Estimate thickness and local strain from the advected marker cloud.
    # This operation only changes the render surface, never the solver cache.
    from scipy.ndimage import gaussian_filter, map_coordinates
    from scipy.spatial import cKDTree

    active = (positions[:, 2] > .3) & (velocities[:, 2] < -2)
    p, v = positions[active], velocities[active]
    if not len(p):
        return 0
    coords = ((p-origin)/h).T
    thickness = gaussian_filter(field, 1.55)
    local = map_coordinates(thickness, coords, order=1)
    near = cKDTree(p)
    candidates = np.flatnonzero((local > .12) & (local < .62))
    before = field.sum(dtype=float)
    transfer = np.zeros_like(field)
    for begin in range(0, len(candidates), 16384):
        ids = candidates[begin:begin+16384]
        dist, nb = near.query(p[ids], k=18, distance_upper_bound=3*h)
        valid = dist < np.inf
        nb = np.where(valid, nb, ids[:, None])
        dp = p[nb]-p[ids, None]
        dv = v[nb]-v[ids, None]
        # Covariance eigenvectors distinguish a film from a strand or drop.
        eig, axes = np.linalg.eigh(dp.transpose(0, 2, 1) @ dp)
        thin = np.clip(1.-3*eig[:, 0]/np.maximum(eig[:, 1], 1e-10), 0, 1)
        tangent = dp - (dp*axes[:, None, :, 0]).sum(2)[:, :, None]*axes[:, None, :, 0]
        strain = (dv*tangent).sum((1, 2))/np.maximum((tangent*tangent).sum((1, 2)), 1e-9)
        weight = np.maximum(local[nb]-local[ids, None], 0) * valid
        weight /= np.maximum(weight.sum(1, keepdims=True), .05)
        amount = thin*np.clip(strain/2, 0, 1)*np.clip((.62-local[ids])*4, 0, 1)
        amount[valid.sum(1) < 6] = 0
        # Deposit at the neighbouring thicker particles. Use the same weights
        # on both sides, including contributions from overlapping bridges.
        flux = weight*amount[:, None]
        cells = np.rint(coords[:, ids]).astype(int)
        np.add.at(transfer, tuple(cells), -flux.sum(1))
        np.add.at(transfer, tuple(np.rint(coords[:, nb]).astype(int)), flux)
    transfer = gaussian_filter(transfer, .75)
    outgoing = np.minimum(np.maximum(-transfer, 0), field)
    # A kernel over point samples can overshoot unit occupancy. Such a
    # cell has no spare capacity and must not cancel transfers elsewhere.
    incoming = np.minimum(np.maximum(transfer, 0), np.maximum(1-field, 0))
    moved = min(outgoing.sum(dtype=float), incoming.sum(dtype=float))
    if moved > 0:
        field -= outgoing * (moved/outgoing.sum(dtype=float))
        field += incoming * (moved/incoming.sum(dtype=float))
    if not np.isclose(field.sum(dtype=float), before, rtol=1e-6):
        raise ValueError("Unbalanced density transfer")
    return moved*h**3


def reconstruct(run, out, first, last, hybrid=False):
    from bl_ext.user_default.st_flip.stflip.surface import reconstruct_surface
    from bl_ext.user_default.st_flip.addon.mesher import density_field_to_polygons
    import cupy as cp

    out.mkdir(exist_ok=True, parents=True)
    metadata = json.loads((run/'cache/stflip_meta.json').read_text())
    source = {'run': str(run.resolve()), 'hybrid': hybrid, 'dx': metadata['dx'],
              'cache': metadata['cache_owner_id']}
    stamp = out/'source.json'
    if not stamp.exists() and any(out.glob('*.npz')):
        raise ValueError(f'Unidentified cached meshes in {out}')
    if stamp.exists() and json.loads(stamp.read_text()) != source:
        raise ValueError(f'Incompatible mesh directory {out}')
    stamp.write_text(json.dumps(source))
    for i in range(first, last+1):
        output = out / f'{i:06}.npz'
        if output.exists():
            continue
        start = time.monotonic()
        with np.load(run/'cache'/f'stflip_{i:06}.npz') as raw:
            positions = particles_from(raw)
            if 'contact' in metadata:
                if hybrid:
                    raise ValueError('The coupled solution already owns the detached water')
                positions = positions[positions[:,2]>-.6]
            density, origin, h = tiled_field(positions, metadata['dx'], reconstruct_surface, cp)
            if hybrid:
                moved = retract(density, origin, h, positions, raw['velocities'].astype(np.float32))
                print(f'Rim transfer {moved:.6g} density m3', flush=True)
        v, tri, quad = density_field_to_polygons(density, origin, h)
        if len(v) == 0:
            raise ValueError(f'Empty surface at frame {i}')
        temp = output.with_suffix('.partial.npz')
        np.savez_compressed(temp, v=v, tri=tri, quad=quad)
        temp.replace(output)
        del density
        print(f'MCF {i} {len(v)} vertices {time.monotonic()-start:.3f}s', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('run', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('first', type=int)
    parser.add_argument('last', type=int)
    parser.add_argument('--hybrid', action='store_true')
    reconstruct(**vars(parser.parse_args(sys.argv[sys.argv.index('--')+1:])))
