"""Add shared local density fields to a cooked spruce A .shoots companion.

    uv run --no-project --with numpy --with scipy --with pillow \
        python fir_density.py SRC IN.shoots OUT.shoots [--field-only]

Use the unmodified dynamic cook and the full source from fir_needles.py.
Keep the matching .clod. The optional diagnostic suppresses near triangles.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import zlib

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_cdt, gaussian_filter

import fir_bundles
import fir_needles
import fir_reference

PARTS = 128
STEP = .005  # metres, before placement
SIGMA = .35  # preserve narrow openings without needing a connected isosurface
U32 = np.dtype('<u4')


def pack_xyz(xyz):
    x, y, z = map(int, xyz)
    return x | y << 10 | z << 20


def component_ranks(vertices, triangles):
    # Stratify whole needles and tubes. A connected component never has two
    # owners, even when a long tube crosses a meshlet boundary.
    _, sizes = fir_bundles.components(vertices, triangles)
    used = group = 0
    ranks = np.empty(len(sizes), U32)
    for i, size in enumerate(sizes):
        # A closed compact needle has six vertices and eight faces.
        faces = 8 if size == 14 else 2 * int(size) - 4
        if used and used + faces > 64:
            group += 1
            used = 0
        ranks[i] = 1 + ((group * 2654435761 & 0xffffffff) >> 25)
        used += faces
    return ranks


def vertex_words(w, groups, compact):
    """Recover the exact cooked normals, UVs and wind attributes in source order."""
    from scipy.spatial import cKDTree

    vertices, triangles = compact
    offsets = np.concatenate([int(g[3]) + np.arange(int(g[7] & 255)) * 6 for g in groups])
    packed = w[offsets[:, None] + np.arange(6)]
    pos = vertices['position']
    d, ids = cKDTree(pos).query(packed[:, :3].view('<f4'))
    if d.max() != 0 or len(np.unique(ids)) != len(pos) or (groups[:, 7] >> 8).sum() != len(triangles):
        raise ValueError('Cooked shoot does not match the compact source')
    words = np.empty((len(pos), 6), U32)
    words[ids] = packed
    return words


def partition(w, groups, compact, full, ranks):
    # The mesh optimizer can split a needle across groups, so its existing
    # meshlets cannot be switched safely.
    vertices, triangles = compact
    starts, sizes = fir_bundles.components(vertices, triangles)
    fv, ft = full
    roots, lengths = fir_bundles.components(fv, ft)
    if (not np.array_equal(sizes, np.where(lengths == 14, 6, lengths)) or
            not np.allclose(vertices['position'][starts], fv['position'][roots], rtol=0, atol=1.e-4)):
        raise ValueError('Incompatible compact and full shoot components')
    words = vertex_words(w, groups, compact)
    tri_rank = ranks[np.searchsorted(starts, triangles[:, 0], side='right') - 1]
    bounds = np.r_[0, np.flatnonzero(np.diff(tri_rank)) + 1, len(triangles)]
    for begin, end in zip(bounds[:-1], bounds[1:]):
        rank = int(tri_rank[begin])
        yield from pack_triangles(words, triangles[begin:end], rank)


def pack_triangles(words, triangles, rank=0):
    pos = words[:, :3].view('<f4')
    for i in range(0, len(triangles), 64):
        idx, local = np.unique(triangles[i:i+64], return_inverse=True)
        if len(idx) > 64:
            raise ValueError('Too many vertices in a shoot part')
        xyz = pos[idx]
        centre = (xyz.min(0) + xyz.max(0)) * .5
        half = np.max(np.abs(xyz - centre), 0)
        local = local.reshape(-1, 3)
        header = np.zeros(8, U32)
        header[:3] = centre.view(U32)
        header[4:7] = half.view(U32)
        header[7] = len(idx) | len(local) << 8 | rank << 16
        indices = local[:, 0] | local[:, 1] << 8 | local[:, 2] << 16
        yield header, np.concatenate((words[idx].ravel(), indices.astype(U32)))


def surface_table(vertices, faces, albedo, roughness):
    """Average the near material separately over twig and needle triangles."""
    starts, sizes = fir_bundles.components(vertices, faces)
    is_needle = sizes[np.searchsorted(starts, faces[:, 0], side='right') - 1] == 6
    a, b, c = vertices['position'][faces].transpose(1, 0, 2)
    area = np.linalg.norm(np.cross(b-a, c-a), axis=1)
    uv = vertices['uv'][faces].mean(1)
    # The constant needle UVs lie between four texels. Sample the twig
    # faces from the bark chart in the same atlas, in linear light.
    xy = uv * albedo.shape[0] - .5
    x, y = np.floor(xy).astype(int).T
    u, v = (xy - np.floor(xy)).T
    colour = sum(albedo[y+j, x+i] * (wx*wy)[:, None]
                 for i, wx in enumerate((1-u, u)) for j, wy in enumerate((1-v, v)))
    x, y = (uv * roughness.shape[0]).astype(int).T
    samples = np.column_stack((colour, roughness[y, x] / 255.))
    materials = [np.average(samples[mask], axis=0, weights=area[mask]) for mask in (is_needle, ~is_needle)]
    ramp = np.linspace(*materials, 16)
    rgb = ramp[:, :3]
    ramp[:, :3] = np.where(rgb <= .0031308, 12.92*rgb, 1.055*rgb**(1/2.4) - .055)
    rgba = np.rint(ramp * 255).clip(0, 255).astype('u1').view(U32).ravel()

    # In vis_resolve the length of the interpolated vertex normal encodes
    # openness. Integrate crownOpenness over 16 equal-area subtriangles.
    normals = vertices['normal'][faces]
    hist = np.zeros((2, 256))
    for k in (1, 2):
        for i in range(5-k):
            for j in range(5-k-i):
                u, v = (i + k/3.) / 4, (j + k/3.) / 4
                n = normals[:, 0]*(1-u-v) + normals[:, 1]*u + normals[:, 2]*v
                bins = np.rint(255*np.linalg.norm(n, axis=1)).clip(0, 255).astype(int)
                for row, mask in zip(hist, (is_needle, ~is_needle)):
                    row += np.bincount(bins[mask], weights=area[mask], minlength=256)
    hist /= hist.sum(axis=1, keepdims=True)
    t = np.arange(256)/255.
    response = np.clip(((1+t[:, None])*t - 1) / .9, 0, 1) @ hist.T
    return np.concatenate((rgba, np.rint(response*65535).astype('<u2').view(U32).ravel()))


def front_layer(grid, local):
    # Keep half of each sample in its actual cell. Reduce the diffuse fringe
    # and reinforce the core without changing the ray threshold. Both terms
    # are monotone, including when only a fraction of a shoot remains.
    gain = 1 + .16 * np.clip(4 * grid - 1, -1, 1)
    return .5 * (grid + local) * gain


def layers(points, area, rank, wood, grid, origin):
    # Use the same kernel for the complete field and all partial fields.
    samples = (points - origin) / STEP
    lo = np.floor(samples).astype(int)
    frac = samples - lo
    offsets = np.array(list(np.ndindex(2, 2, 2)))
    weights = np.prod(np.where(offsets, frac[:, None, :], 1 - frac[:, None, :]), axis=2)
    weights *= area[:, None] / STEP**2
    cells = np.ravel_multi_index((lo[:, None, :] + offsets).transpose(2, 0, 1), grid.shape)
    nearest = np.ravel_multi_index(np.rint(samples).astype(int).T, grid.shape)
    mass = area / STEP**2
    local = np.zeros_like(grid)
    local_bark = np.zeros_like(grid)
    order = np.argsort(rank, kind='stable')
    bounds = np.searchsorted(rank[order], np.arange(1, PARTS + 2))
    density = np.zeros_like(grid)
    bark = np.zeros_like(grid)
    filtered = bark.copy()
    def accumulate(take):
        nonlocal filtered
        np.add.at(density.ravel(), cells[take], weights[take])
        np.add.at(local.ravel(), nearest[take], mass[take])
        stems = take[wood[take]]
        if len(stems):
            np.add.at(bark.ravel(), cells[stems], weights[stems])
            np.add.at(local_bark.ravel(), nearest[stems], mass[stems])
            filtered = gaussian_filter(bark, SIGMA)
        smooth = gaussian_filter(density, SIGMA)
        return front_layer(smooth, local), front_layer(filtered, local_bark)

    yield 0, *accumulate(np.arange(len(area)))
    for data in (density, bark, local, local_bark, filtered):
        data.fill(0)
    # After k parts have switched, only samples of rank > k contribute.
    for k in range(PARTS - 1, 0, -1):
        yield k, *accumulate(order[bounds[k]:bounds[k+1]])


def bricks(cells):
    padded = np.pad(cells, [(0, int(n)) for n in -np.array(cells.shape) % 4])
    x, y, z = np.array(padded.shape) // 4
    return padded.T.reshape(z, 4, y, 4, x, 4).transpose(0, 2, 4, 1, 3, 5).reshape(-1, 64)


def surface_depths(triangles, shape):
    # Four rays per axis of a cell face. Rasterize both sides once so the
    # selection follows the original needles, including their open gaps.
    scale = 4
    xy = triangles[:, :, :2] * scale - .5
    lo = np.ceil(xy.min(1)).astype(int).clip(0)
    hi = np.minimum(np.floor(xy.max(1)).astype(int) + 1, np.array(shape[:2]) * scale)
    width = (hi - lo).clip(0)
    counts = width.prod(1)
    idx = np.repeat(np.arange(len(triangles)), counts)
    offset = np.arange(len(idx)) - (counts.cumsum() - counts)[idx]
    x, y = lo[idx].T + np.divmod(offset, width[idx, 1])
    p, q, r = xy.transpose(1, 0, 2)
    u, v = (q - p).T
    a, b = (r - p).T
    det = u*b - v*a
    dx, dy = x - p[idx, 0], y - p[idx, 1]
    denom = np.where(det[idx] != 0, det[idx], 1.)
    s = (dx*b[idx] - dy*a[idx]) / denom
    t = (dy*u[idx] - dx*v[idx]) / denom
    inside = (det[idx] != 0) & (s >= 0) & (t >= 0) & (s+t <= 1)
    z0, z1, z2 = triangles[idx, :, 2].T
    depth = (z0 + s*(z1-z0) + t*(z2-z0))[inside]
    pixel = x[inside], y[inside]
    for z in (depth, shape[2] - depth):
        image = np.full(np.array(shape[:2])*scale, np.inf)
        np.minimum.at(image, pixel, z)
        yield image.reshape(shape[0], scale, shape[1], scale)


def depth_outliers(triangles, rho):
    # Match the shader's four independent ray intervals per axis. Refine
    # the nearer layer only when both surfaces exist and differ by >50 mm.
    marked = np.zeros_like(rho, bool)
    threshold = 64 * np.log(2)
    for axes in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        grid = rho.transpose(axes)
        selected = marked.transpose(axes)
        cuts = np.arange(5) * grid.shape[2] // 4
        for exact in surface_depths(triangles[:, :, axes], grid.shape):
            first = np.full(grid.shape[:2], np.inf)
            for lo, hi in zip(cuts, cuts[1:]):
                region = grid[:, :, lo:hi]
                total = region.cumsum(2)
                x, y = np.where(total[:, :, -1] >= threshold)
                k = (total[x, y] >= threshold).argmax(1)
                depth = lo + k + 1 - (total[x, y, k] - threshold) / region[x, y, k]
                first[x, y] = np.minimum(first[x, y], depth)
            x, i, y, j = np.where(np.isfinite(exact))
            z = exact[x, i, y, j]
            hit = first[x, y]
            bad = np.isfinite(hit) & (np.abs(z-hit)*STEP > .050)
            cell = np.minimum(z[bad], hit[bad]).astype(int)
            # The optical threshold can land just across a cell boundary.
            for dz in (-1, 0, 1):
                selected[x[bad], y[bad], (cell+dz).clip(0, grid.shape[2]-1)] = True
            grid, selected = grid[:, :, ::-1], selected[:, :, ::-1]
            cuts = grid.shape[2] - cuts[::-1]
    return marked & (rho != 0)


def subcell_weights(vertices, triangles, points, area, origin, grid):
    xyz = (vertices['position'].astype(float)/100 - origin) / STEP + .5
    rho = np.rint(grid * 64).clip(0, 127).astype('u1')
    cells = np.where(depth_outliers(xyz[triangles], rho))
    # Align the two child centres at -1/4 and +1/4 of the parent step.
    fine, base = fir_bundles.deposit(points + STEP*.25, area, STEP*.5)
    fine = gaussian_filter(fine, SIGMA)
    start = np.rint((base - origin) / (STEP*.5)).astype(int)
    offsets = np.array(list(np.ndindex(2, 2, 2)))[:, ::-1]
    sub = 2*np.array(cells).T[:, None, :] + offsets - start
    values = np.zeros(sub.shape[:2], 'f')
    inside = ((sub >= 0) & (sub < fine.shape)).all(2)
    values[inside] = fine[tuple(sub[inside].T)]
    # One nibble per octant in x-fastest order. Four means unit gain.
    mean = values.mean(1, keepdims=True)
    gain = np.divide(values, mean, out=np.ones_like(values), where=mean > 0)
    quantized = np.rint(gain*4).clip(0, 15).astype(U32)
    profile = np.full(grid.shape, 0x44444444, U32)
    profile[cells] = (quantized << (4*np.arange(8, dtype=U32))).sum(1, dtype=U32)
    upper = rho.astype(float)
    upper[cells] *= np.maximum(4, quantized.max(1)) * .25
    return profile, upper


def coverage(remaining, full, support=3):
    # Bound the response by the original opacity. Thin residuals in shared
    # cells otherwise fall below the ray threshold before their geometry
    # arrives. A removed component can never create a new occupied cell.
    r = np.minimum(remaining, full).astype(U32)
    f = full.astype(U32)
    denominator = f + (support-1)*r
    return ((support*f*r + denominator//2) // np.maximum(denominator, 1)).astype('u1')


def wood_words(grid, wood, keep):
    # Same lattice and optical samples as density. Pack eight fractions per word.
    ratio = np.divide(wood, grid, out=np.zeros_like(grid), where=grid>0)
    q = bricks(np.rint(15*ratio).clip(0, 15).astype('u1'))[keep]
    return (q[:, 0::2] | (q[:, 1::2] << 4)).view(U32)


def pack_steps(directory, active, wood, profile, steps):
    # The first 16 words are the complete brick. Its next 127 words point
    # to the distinct residual bricks. Share runs and omit empty versions.
    # Two mask words in x-fastest cell order, then the word offset of the
    # first non-neutral profile. All 128 states use this same list.
    stride = 24 + PARTS - 1 + 3
    count = len(active)
    directory[directory != 0] = len(directory) + stride * np.arange(count, dtype=U32)
    table = np.zeros((count, stride), U32)
    table[:, :16] = active.view(U32)
    table[:, 16+PARTS-1:-3] = wood
    changed_cells = profile != 0x44444444
    table[:, -3:-1] = np.packbits(changed_cells, axis=1, bitorder='little').view(U32)
    base = len(directory) + table.size
    counts = changed_cells.sum(axis=1, dtype=U32)
    table[:, -1] = base + counts.cumsum(dtype=U32) - counts
    weights = profile[changed_cells]
    # Splitting a cell can open an early hole during handover. Only the
    # corrected cells need extra support. Both endpoints remain exact.
    support = np.where(changed_cells, 5, 3).astype(U32)
    full = np.where(active>128, active & 127, 0)
    cursor = base + weights.size
    records = []
    previous = np.zeros((count, 24), U32)
    pointers = np.zeros(count, U32)
    for k, remaining, bark in steps:
        rho = np.rint(remaining * 64).clip(0, 127).astype('u1')
        values = coverage(bricks(rho)[directory != 0], full, support)
        # Original empty-cell distances stay conservative as density decreases.
        cells = np.where(active > 128, np.where(values > 0, values | 128, 1), active).astype('u1')
        block = np.column_stack((cells.view(U32), wood_words(remaining, bark, directory != 0)))
        changed = (block != previous).any(axis=1) & (values > 0).any(axis=1)
        data = block[changed].ravel()
        pointers[changed] = cursor + np.arange(0, data.size, 24, dtype=U32)
        cursor += data.size
        records.append(data)
        table[:, 15 + k] = pointers
        previous = block
    return np.concatenate((directory, table.ravel(), weights, *records))


def encode_level(grid, wood, corner, step, colour, detail=None):
    # Samples are at cell centres. Empty bytes hold a conservative chessboard
    # distance to the next non-empty cell. Positive density is in units of 1/64.
    shape = np.array(grid.shape)
    if np.any(shape > 1023) or not np.isfinite(grid).all() or np.any(grid < 0):
        raise ValueError('Invalid density grid')
    rho = np.rint(grid * 64).clip(0, 127).astype(np.uint8)
    if not rho.any():
        raise ValueError('Empty density field')
    skip = distance_transform_cdt(rho == 0, metric='chessboard').clip(1, 127)
    cells = np.where(rho, rho | 128, skip).astype('u1')
    # Disjoint ray intervals. Tighten each of the 4x4x4 regions to its
    # non-empty samples so that empty blocks never launch a fragment.
    upper = rho if detail is None else detail[1]
    boxes = []
    for index in np.ndindex(4, 4, 4):
        lo = shape * index // 4
        hi = shape * (np.array(index) + 1) // 4
        region = rho[tuple(map(slice, lo, hi))]
        if not region.any():
            continue
        # On each axis the integral is bounded by the sum of slice maxima
        # divided by the absolute ray component. The norm of the three sums
        # bounds every unit ray, including oblique rays and all residuals.
        maximum = upper[tuple(map(slice, lo, hi))]
        bounds = [maximum.max(axis=axes).sum() for axes in ((0, 1), (0, 2), (1, 2))]
        if np.linalg.norm(bounds) < 44:  # shader threshold is 64 * ln(2)
            continue
        points = np.argwhere(region)
        boxes.extend((pack_xyz(lo + points.min(0)), pack_xyz(lo + points.max(0) + 1)))
    if not boxes:
        raise ValueError('Density field cannot reach the optical threshold')
    transform = np.r_[100 * corner, 100 * step].astype('<f4').view(U32)
    header = np.array([*transform, pack_xyz(shape) | 0x80000000, len(boxes) // 2, colour, *boxes], dtype=U32)
    # X varies fastest both between and within bricks. Keep only occupied bricks.
    blocks = bricks(cells)
    keep = (blocks > 128).any(axis=1)
    directory = np.zeros(len(blocks), dtype=U32)
    directory[keep] = len(directory) + 24 * np.arange(keep.sum(), dtype=U32)
    mixes = wood_words(grid, wood, keep)
    if detail is not None:
        profile, _, steps = detail
        header[4] |= 0x40000000
        return np.concatenate((header, pack_steps(directory, blocks[keep], mixes, bricks(profile)[keep], steps)))
    return np.concatenate((header, directory, np.column_stack((blocks[keep].view(U32), mixes)).ravel()))


def encode(grid, wood, origin, surface, fine, detail):
    # Integrate projected area, not volume: each parent face covers four
    # child faces. Keep the same lower corner and pool before quantization.
    corner = origin - STEP * .5
    def parent(data):
        padded = np.pad(data, [(0, n % 2) for n in data.shape])
        x, y, z = np.array(padded.shape) // 2
        return padded.reshape(x, 2, y, 2, z, 2).sum(axis=(1, 3, 5)) * .25

    levels = [encode_level(*fine, corner, STEP, surface[0], detail)]
    for level in (1, 2):
        grid, wood = parent(grid), parent(wood)
        levels.append(encode_level(grid, wood, corner, STEP * (1 << level), surface[0]))
    offsets = np.cumsum([3 + len(surface), len(levels[0]), len(levels[1])], dtype=U32)
    return np.concatenate([offsets, surface, *levels])


def bake_field(vertices, triangles, ranks, surface):
    points, area, owners, _ = fir_bundles.optical_samples(vertices, triangles)
    _, sizes = fir_bundles.components(vertices, triangles)
    is_wood = sizes[owners] != 14
    raw, origin = fir_bundles.deposit(points, area, STEP)
    wood, _ = fir_bundles.deposit(points, area * is_wood, STEP)
    grid = gaussian_filter(raw, SIGMA)
    steps = layers(points, area, ranks[owners], is_wood, grid, origin)
    _, fine, bark = next(steps)
    profile, upper = subcell_weights(vertices, triangles, points, area, origin, fine)
    return encode(grid, gaussian_filter(wood, SIGMA), origin, surface, (fine, bark), (profile, upper, steps))


def read_companion(src, companion, names, matrices, skin):
    raw = companion.read_bytes()
    w = np.frombuffer(raw, dtype=U32).copy()
    if (len(w) < 9 or tuple(w[:2]) != (0x544f4853, 1) or w[4] != len(names)
            or zlib.crc32(raw[:-4]) != w[-1] or zlib.crc32(companion.with_suffix('.clod').read_bytes()) != w[2]):
        raise ValueError('Expected a matching unmodified .shoots v1 and .clod')
    p0, original_count, g0 = map(int, w[5:8])
    placements = w[p0:g0].reshape(len(names), 28)
    motion = placements[:, 13]
    if not (np.all(motion <= 255) or np.all((motion & 0xfff00000) == 0x43500000)):
        raise ValueError('Invalid or mixed crown motion bindings')
    groups = w[g0:g0+original_count*8].reshape(original_count, 8)
    binding = skin[:, 0] | skin[:, 1] << 12 | skin[:, 2] << 24
    if (not np.array_equal(placements[:, :12].view('<f4'), matrices.reshape(-1, 12).astype('<f4'))
            or not np.array_equal(placements[:, 12], binding)
            or not np.array_equal(placements[:, 13] & 255, np.loadtxt(src / 'instances.txt', usecols=16))):
        raise ValueError('Shoot transforms or bindings do not match the cooked placements')
    return w, placements, groups


def build(src, companion, field_only):
    if (src / 'instances.txt').read_bytes() != (src / 'full/instances.txt').read_bytes():
        raise ValueError('Mismatched full and near placements')
    _, _, full, names, matrices, skin, _ = fir_reference.read_tree(src / 'full')
    w, placements, groups = read_companion(src, companion, names, matrices, skin)
    original_count, g0 = map(int, w[6:8])

    meshlets, payload, fields = [], [], {}
    ranges = {}
    first_vertex = int(groups[0, 3])
    with Image.open(src / 'materials/trees_fir/boughs-albedo.dds') as im:
        atlas = fir_needles.linear(np.array(im.convert('RGB')))
    with Image.open(src / 'materials/trees_fir/boughs-orm.dds') as im:
        roughness = np.array(im)[:, :, 1]
    for name, (vertices, triangles) in full.items():
        first, count = map(int, placements[names.index(name), 14:16])
        compact, faces = fir_reference.geometry(src / name, 2)
        ranks = component_ranks(vertices, triangles)
        start = len(meshlets)
        for header, data in partition(w, groups[first:first+count], (compact, faces[:, :3]), full[name], ranks):
            meshlets.append(header)
            payload.append(data)
        ranges[name] = start, len(meshlets) - start
        if not 0 < ranges[name][1] <= 4096:
            raise ValueError('Shoot part meshlets exceed the GPU group range')
        surface = surface_table(compact, faces[:, :3], atlas, roughness)
        fields[name] = bake_field(vertices, triangles, ranks, surface)

    fallback = w[g0+original_count*8:first_vertex]
    delta = len(names) + 1 + 8 * (len(meshlets) - original_count)
    w[1] = 7
    w[6] = len(meshlets)
    w[7] += len(names) + 1
    placements[:, 14:16] = [ranges[name] for name in names]
    placements[:, 23] += delta
    cursor = first_vertex + delta
    for header, data in zip(meshlets, payload):
        header[3] = cursor
        cursor += len(data)
    offsets = {}
    for name, record in fields.items():
        offsets[name] = cursor
        cursor += len(record)
    if cursor + 1 > (128 << 18) - 32:
        raise ValueError('Density fields exceed the shoot storage buffer limit')
    directory = np.array([*(offsets[name] for name in names), int(field_only)], dtype=U32)
    body = np.concatenate((w[:g0], directory, np.array(meshlets).ravel(), fallback, *payload, *fields.values())).tobytes()
    print(f'{len(fields)} fields, {len(names)} placements, {4 * (cursor + 1 - len(w))} extra bytes')
    return body + zlib.crc32(body).to_bytes(4, 'little')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('src', type=Path)
    parser.add_argument('companion', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--field-only', action='store_true', help='Disable near triangle replacement for inspection')
    args = parser.parse_args()
    if args.companion.resolve() == args.output.resolve():
        parser.error('Keep the original .shoots companion for comparison')
    args.output.write_bytes(build(args.src, args.companion, args.field_only))
