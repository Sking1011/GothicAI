"""Build a closed middle-distance mesh from the full spruce A needle source.

    uv run --no-project --with numpy --with scipy --with scikit-image --with pillow \
        python fir_bundles.py SRC

Run after fir_needles.py --dynamic. Blender must be on PATH. Pass SRC/bundles.firg
instead of dynamic.firg to cook-tree-clod, retaining the same two instance lists.
Use --fine for the isolated tree only. The 1024-tree test on the RTX 3080
failed while allocating a visibility history buffer.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

STEP = .008  # metres in the undeformed template, before the placement transform
LEVEL = .17
STEPS_PER_CM = 64  # ClusterPages position quantization


def components(vertices, triangles):
    # A component may start with faces at *both* ends of the needle. Only
    # split where no later index refers back across the boundary.
    hi = np.maximum.accumulate(triangles.max(1))
    lo = np.minimum.accumulate(triangles[::-1].min(1))[::-1]
    starts = np.r_[0, hi[:-1][hi[:-1] < lo[1:]] + 1]
    sizes = np.diff(np.r_[starts, len(vertices)])
    return starts, sizes


def optical_samples(vertices, triangles):
    starts, sizes = components(vertices, triangles)
    needles = starts[sizes == 14]
    stems = np.flatnonzero(sizes != 14)
    if not len(needles) or not len(stems) or np.any(sizes[stems] % 5) or np.any(sizes[stems] < 10):
        raise ValueError('Expected full three-section needles and pentagonal twig tubes')
    xyz = vertices['position'].astype(float) / 100
    rings = xyz[needles[:, None] + np.arange(14)]
    path = np.stack((rings[:, 0], *(rings[:, i:i+4].mean(1) for i in (1, 5, 9)), rings[:, -1]), 1)
    width = np.linalg.norm(rings[:, 5] - rings[:, 7], axis=1)
    a, b = path[:, :-1], path[:, 1:]
    points = np.stack((.75*a + .25*b, .25*a + .75*b), axis=2).reshape(-1, 3)
    # Segment means of the profile (0, .80, 1, .72, 0) in slender_needles.
    area = np.linalg.norm(b - a, axis=2) * width[:, None] * [.40, .90, .86, .36]
    area = np.repeat(area.ravel(), 2) * .5

    tubes = [xyz[starts[i]:starts[i]+sizes[i]].reshape(-1, 5, 3) for i in stems]
    centres = [tube.mean(1) for tube in tubes]
    a = np.concatenate([c[:-1] for c in centres])
    b = np.concatenate([c[1:] for c in centres])
    radius = np.concatenate([np.linalg.norm(t[1:, 0] - c[1:], axis=1) for t, c in zip(tubes, centres)])
    u = np.array([.125, .375, .625, .875])[None, :, None]
    stem = (a[:, None] * (1-u) + b[:, None] * u).reshape(-1, 3)
    stem_area = np.repeat(np.linalg.norm(a-b, axis=1) * 2 * radius / 4, 4)

    owners = np.r_[np.repeat(np.flatnonzero(sizes == 14), 8), np.repeat(stems, 4 * (sizes[stems] // 5 - 1))]
    return np.concatenate((points, stem)), np.r_[area, stem_area], owners, needles


def deposit(samples, area, step):
    """Accumulate optical area at the eight surrounding grid points per sample."""
    samples = samples / step
    origin = np.floor(samples.min(0)) - 5
    samples -= origin
    grid = np.zeros(np.ceil(samples.max(0)).astype(int) + 6, np.float32)
    cell = np.floor(samples).astype(int)
    weights = area / step**2
    fraction = samples - cell
    for offset in np.ndindex(2, 2, 2):
        weight = np.prod(np.where(offset, fraction, 1. - fraction), axis=1)
        np.add.at(grid, tuple((cell + offset).T), weights * weight)
    return grid, origin * step


def density(vertices, triangles, step=STEP, sigma=.72):
    from scipy.ndimage import gaussian_filter

    points, area, _, needles = optical_samples(vertices, triangles)
    grid, origin = deposit(points, area, step)
    return gaussian_filter(grid, sigma), origin, needles


def surface(vertices, triangles, atlas, path, fine):
    from scipy.ndimage import label
    from skimage.measure import marching_cubes

    step, level = (.006, .215) if fine else (STEP, LEVEL)
    grid, origin, needles = density(vertices, triangles, step)
    # Discard isolated islands but leave all holes through the rooted volume.
    labels, _ = label(grid > level)
    root = labels[tuple(np.rint(-origin / step).astype(int))]
    if not root:
        raise ValueError('Empty shoot attachment cell')
    grid[(labels > 0) & (labels != root)] = 0.
    p, t, _, _ = marching_cubes(grid, level, allow_degenerate=False, gradient_direction='ascent')

    # Never interpolate between unrelated palette texels on a connected surface.
    uv = vertices['uv'][needles]
    x, y = np.rint(uv * 2048).astype(int).T
    rgb = sum(atlas[y+i, x+j] for i in (-1, 0) for j in (-1, 0)) * .25
    tone = uv[np.argmin(np.linalg.norm(rgb - rgb.mean(0), axis=1))]
    # Leave room for meshlet boundaries in the 20-cluster transition group.
    minimum, ratio = (64, .04) if fine else (32, .012)
    limit = max(minimum, min(940, round(len(needles) * ratio)))
    np.savez(path, position=p * step + origin, index=t, limit=limit, uv=tone)


def reduce_surfaces(folder):
    """One Blender invocation for all distinct templates, before instancing."""
    import bpy

    for path in sorted(folder.glob('*.npz')):
        with np.load(path) as source:
            xyz, triangles, limit, uv = (source[k] for k in ('position', 'index', 'limit', 'uv'))
        mesh = bpy.data.meshes.new(path.stem)
        mesh.from_pydata(xyz.tolist(), [], triangles.tolist())
        obj = bpy.data.objects.new(path.stem, mesh)
        bpy.context.scene.collection.objects.link(obj)
        mod = obj.modifiers.new('Fit transition group', 'DECIMATE')
        mod.ratio = float(limit) / len(triangles)
        mod.use_collapse_triangulate = True
        geo = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        p = np.empty(len(geo.vertices) * 3, np.float32)
        geo.vertices.foreach_get('co', p)
        t = np.empty(len(geo.polygons) * 3, np.int32)
        geo.loops.foreach_get('vertex_index', t)
        np.savez(path, position=p.reshape(-1, 3), index=t.reshape(-1, 3), uv=uv)


def template(path):
    import fir_needles

    with np.load(path) as data:
        p, t, uv = data['position'].astype(float), data['index'], data['uv']
    pin = np.argmin(np.linalg.norm(p, axis=1))
    p[pin] = 0.
    edges = np.sort((t * len(p) + np.roll(t, 1, axis=1)).ravel())
    reverse = np.sort((np.roll(t, 1, axis=1) * len(p) + t).ravel())
    if np.any(np.diff(edges) == 0) or not np.array_equal(edges, reverse):
        raise ValueError(f'Non-manifold bundle {path.stem}')
    # Collapse decimation can leave a tiny ring around a hole. Separate its
    # neighbours before placement, without welding the ring or moving the pin.
    a, b = np.divmod(edges, len(p))
    delta = p[a] - p[b]
    length = np.linalg.norm(delta, axis=1)
    minimum = 4 / (100 * STEPS_PER_CM)
    if np.any(length == 0):
        raise ValueError(f'Coincident bundle vertices in {path.stem}')
    short = length < minimum
    if np.any(short):
        push = delta[short] * (minimum / length[short, None] - 1) * .5
        np.add.at(p, a[short], push)
        p[pin] = 0.
    # FIRG positions use engine axes but indices keep the Blender winding.
    return p, t[:, ::-1], fir_needles.vertex_normals(p, t), uv, pin


def export(src, fine):
    from PIL import Image
    import fir_nanite
    import fir_needles
    import fir_reference as ref

    if (src / 'instances.txt').read_bytes() != (src / 'full/instances.txt').read_bytes():
        raise ValueError('Mismatched near and full placements')
    wood, faces, full, names, matrices, skin, _ = ref.read_tree(src / 'full')
    with Image.open(src / 'materials/trees_fir/boughs-albedo.dds') as im:
        atlas = fir_needles.linear(np.array(im.convert('RGB')))
    with tempfile.TemporaryDirectory() as temp:
        paths = {name: Path(temp) / f'{i}.npz' for i, name in enumerate(full)}
        for name, path in paths.items():
            surface(*full[name], atlas, path, fine)
        subprocess.run(['blender', '-b', '-t', '4', '--factory-startup', '--python-exit-code', '1',
                        '-P', str(Path(__file__).resolve()), '--', temp], check=True)
        templates = {name: template(path) for name, path in paths.items()}

    fields = {key: [] for key in ('position', 'normal', 'uv', 'colour', 'index', 'skin', 'shoot')}
    openness = np.loadtxt(src / 'instances.txt', usecols=16, ndmin=1)
    offset = 0
    for i, (name, m, binding) in enumerate(zip(names, matrices, skin)):
        p, t, normal, tone, pin = templates[name]
        xyz = p @ m[:, :3].T + m[:, 3] / 100
        n = normal @ np.linalg.inv(m[:, :3])
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        bind = np.tile([*binding, 0], (len(p), 1)).astype(np.uint16)
        bind[pin, 3] = 1
        colour = np.zeros((len(p), 4), dtype=np.uint8)
        colour[:, 3] = openness[i]
        fields['position'].append((xyz @ ref.AXES).astype(np.float32))
        fields['normal'].append((n @ ref.AXES).astype(np.float32))
        fields['uv'].append(np.broadcast_to(tone, (len(p), 2)))
        fields['colour'].append(colour)
        fields['index'].append(t + offset)
        fields['skin'].append(bind)
        fields['shoot'].append(np.full(len(t), i + 1, dtype=np.uint32))
        offset += len(p)
    crown = {k: np.concatenate(v) for k, v in fields.items()}
    # Match write_mesh's float32 centimetres and ClusterPages::quantizeCoord.
    cm = (100 * fir_nanite.engine_axes(crown['position'])).astype(np.float32)
    quantized = np.floor(cm.astype(float) * STEPS_PER_CM + .5).astype(np.int64)
    a, b, c = quantized[crown['index']].transpose(1, 0, 2)
    if np.any((np.cross(b - a, c - a) == 0).all(1)):
        raise ValueError('Collapsed bundle triangle after position quantization')
    fir_nanite.shade_crown(crown, wood['position'][:, 1].max() / 100)
    bark = dict(position=wood['position'].astype(float) @ ref.AXES / 100, normal=wood['normal'] @ ref.AXES,
                uv=wood['uv'], colour=wood['colour'], index=faces,
                skin=np.column_stack((wood['bones'], wood['weight'], wood['lock'])))
    fir_nanite.write_mesh(src / ('bundles-fine.firg' if fine else 'bundles.firg'), [bark, crown])
    print(f'{len(templates)} templates, {len(names)} placements, {len(crown["index"])} bundle triangles')


if __name__ == '__main__':
    if 'bpy' in sys.modules:
        reduce_surfaces(Path(sys.argv[sys.argv.index('--') + 1]))
    else:
        parser = argparse.ArgumentParser(description=__doc__)
        parser.add_argument('src', type=Path)
        parser.add_argument('--fine', action='store_true', help='Write bundles-fine.firg for one isolated tree')
        args = parser.parse_args()
        export(args.src, args.fine)
