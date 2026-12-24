"""Bake the solid, field-free spruce LODs from the same compact needle source."""
from __future__ import annotations

import argparse
from pathlib import Path
import struct
import zlib

import numpy as np

import fir_bundles
import fir_density
import fir_needles
import fir_reference


def components(vertices, triangles):
    starts, sizes = fir_bundles.components(vertices, triangles)
    stems = np.flatnonzero(sizes != 6)
    if (not len(stems) or stems[0] or np.any(sizes[stems] % 5) or np.any(sizes[stems] < 10)
            or np.sum(2 * sizes - 4) != len(triangles)):
        raise ValueError('Expected closed twig tubes and compact needles')
    return starts, sizes, stems


def unit(v):
    return v / np.maximum(1.e-10, np.linalg.norm(v, axis=-1, keepdims=True))


def coarse(vertices, triangles, *, core=False):
    """One tapered, solid tuft per surviving twig, with the main attachment pinned."""
    starts, sizes, stems = components(vertices, triangles)
    xyz = vertices['position'].astype(float)
    base = starts[stems]
    count = np.diff(np.r_[stems, len(starts)]) - 1
    root = xyz[base[:, None] + np.arange(5)].mean(1)
    end = xyz[(base + sizes[stems])[:, None] - 1 - np.arange(5)].mean(1)
    length = np.linalg.norm(end - root, axis=1)
    if not count[0] or np.any(length < .01):
        raise ValueError('Missing shoot attachment or degenerate twig')
    root[0] = 0
    # Prefer long twigs and exposed tips. Cap the number of triangles per placement,
    # and compensate for removed neighbours without filling the whole shoot box.
    distance = np.linalg.norm((end[:, None] - end[None, :]), axis=2)
    isolation = np.partition(distance, min(2, len(end)-1), axis=1)[:, min(2, len(end)-1)]
    score = np.sqrt(length * count) * (1 + .075 * np.minimum(isolation, 12))
    # Neighbouring tips compete for the same area. Allow the paged mesh
    # 64 or 128 triangles. Nearer cuts keep many more, thinner twig axes.
    limit = min(120, len(stems)) if core else (16 if count.sum()>9500 else 8)
    chosen = [0]
    nearest = distance[0].copy()
    score[0] = 0
    while len(chosen) < min(np.count_nonzero(count), limit):
        j = np.argmax(score * np.clip(nearest, .01, 16))
        chosen.append(j)
        score[j] = 0
        nearest = np.minimum(nearest, distance[j])
    keep = np.array(chosen)
    density = count[keep]/length[keep]
    radius = np.clip(.076 * (density+6) * np.sqrt(count.sum()/count[keep].sum()), .75, 5.5)
    if core:
        radius = np.minimum(radius, 1.1)
    axis = unit(end[keep] - root[keep])
    u = unit(np.cross(axis, np.eye(3)[np.argmin(abs(axis), axis=1)]))
    v = np.cross(axis, u)
    mid = .46 * root[keep] + .54 * end[keep]
    ring = np.stack([u, v, -u, -v], axis=1)
    # Use an actual surviving tip's material on all faces. FIRG uses reversed
    # winding in engine axes, so the ring runs clockwise about the twig axis.
    sample = starts[stems[keep] + 1 + count[keep] // 2]
    out = np.repeat(vertices[sample, None], 6, axis=1)
    out['position'][:, 0] = root[keep]
    out['position'][:, 1:5] = mid[:, None] + ring * radius[:, None, None]
    out['position'][:, 5] = end[keep] + axis * 1.65
    out['normal'][:, 0], out['normal'][:, 5] = -axis, axis
    out['normal'][:, 1:5] = ring
    out['lock'] = 0
    out['lock'][0, 0] = 1
    faces = [(0, i+1, (i+1)%4+1) for i in range(4)] + [(5, (i+1)%4+1, i+1) for i in range(4)]
    if core:
        return out, sample
    indices = np.arange(len(keep))[:, None, None] * 6 + np.array(faces)
    return out.ravel(), indices.reshape(-1, 3)


def write_crown(src, path):
    bark, wood, templates, names, matrices, skin, _ = fir_reference.read_tree(src)
    if path.resolve() == (src / 'dynamic.firg').resolve():
        raise ValueError('Keep the original shoot source')
    openness = np.loadtxt(src / 'instances.txt', usecols=16).astype('u1')
    shapes = {k: coarse(*mesh) for k, mesh in templates.items()}
    nv = len(bark) + sum(len(shapes[k][0]) for k in names)
    nt = len(wood) + sum(len(shapes[k][1]) for k in names)
    with path.open('wb') as f:
        f.write(struct.pack('<4sIII', b'FIRG', 3, nv, nt))
        bark.tofile(f)
        for i, name in enumerate(names):
            a = matrices[i, :, :3]
            v = shapes[name][0].copy()
            v['position'] = v['position'] @ a.T + matrices[i, :, 3]
            v['normal'] = unit(v['normal'] @ np.linalg.inv(a))
            v['bones'], v['weight'] = skin[i, :2], skin[i, 2]
            v['colour'][:, 3] = openness[i]
            v.tofile(f)
        np.column_stack((wood, np.zeros(len(wood), '<u4'))).tofile(f)
        offset = len(bark)
        for i, name in enumerate(names):
            verts, faces = shapes[name]
            np.column_stack((faces+offset, np.full(len(faces), i+1))).astype('<u4').tofile(f)
            offset += len(verts)
    print(f'{len(names)} shoots, {nt-len(wood)} solid tuft triangles')


def thinning_order(xyz, rows, hits):
    """Nested survivors. Stratify along each twig, retaining long, exposed tips."""
    p = xyz[rows + 5]
    length = np.linalg.norm(p - xyz[rows], axis=1)
    # Prefer isolated tips and those sampled at the front of the shoot.
    # Stable ties prevent the selected needles from changing with the camera.
    cells = np.floor(p / 2).astype(int)
    _, index, n = np.unique(cells, axis=0, return_inverse=True, return_counts=True)
    importance = length / np.sqrt(n[index.ravel()]) * (1 + .045 * hits)
    # Each stratum in source order covers neighbouring roots. Keep one
    # representative before giving the same stratum another sample.
    order = np.arange(len(rows))
    rank = np.zeros(len(rows), int)
    depth = 0
    while len(order) > 1:
        a, b = order[:-1:2], order[1::2]
        chosen = np.where(importance[a] >= importance[b], a, b)
        order = np.r_[chosen, order[-1:]] if len(order) % 2 else chosen
        depth += 1
        rank[order] = depth
    return np.lexsort((-importance, -rank))


def reduced_ranges(mesh, capacity, rows, hits):
    xyz = mesh[0]['position']
    priority = thinning_order(xyz, rows, hits)
    tufts, samples = coarse(*mesh, core=True)
    # Eight complete octahedra per 64-triangle meshlet. The fine mesh and
    # all four cuts share one 12-bit range of IDs, even on large fans.
    # Each cut reserves its cores and up to seven unused slots. The
    # needle counts sum to at most 1 + 1/3 + 1/6 + 1/12 = 19/12 of L1.
    available = capacity * 8 - 4 * (len(tufts) + 7)
    first = min(len(rows) // 3, available * 12 // 19)
    if first < 12:
        raise ValueError('Insufficient space for four solid needle ranges')
    # A particularly large fan can exhaust the local ID range before a
    # third of the needles fit. Make up the missing coverage in its core.
    compensation = min(1.6, (len(rows) / (3 * first))**.25)
    normals = tufts['normal'].copy()
    normals[:, 1:5] = normals[:, 4:0:-1]
    for divisor, growth in ((1, .24), (3, .39), (6, .60), (12, .76)):
        count = first // divisor
        keep = rows[np.sort(priority[:count])]
        ids = keep[:, None] + np.arange(6)
        points = xyz[ids].copy()
        ring = points[:, 1:5]
        centre = ring.mean(1, keepdims=True)
        scale = min(8., (len(rows) / count)**.915)
        ring[:] = centre + (ring - centre) * scale
        # An increasingly full opaque core follows the surviving twig.
        # The original tips and roots of the individual needles do not move.
        core = tufts['position'].copy()
        ring = core[:, 1:5]
        centre = ring.mean(1, keepdims=True)
        ring[:] = centre + growth * compensation * (ring[:, ::-1] - centre)
        parts = np.concatenate((points, core))
        # All LODs share the culling box of the original placement.
        np.clip(parts, xyz.min(0), xyz.max(0), out=parts)
        yield np.vstack((ids, samples[:, None] + np.arange(6))), parts, normals


def needle_exposure(vertices, faces):
    """Count the frontmost centreline samples in six axial views on a 2 mm grid."""
    starts, sizes, _ = components(vertices, faces)
    rows = starts[sizes == 6]
    points = vertices['position'][rows[:, None] + np.arange(6)]
    base, tip = points[:, 0], points[:, 5]
    mid = points[:, 1:5].mean(1)
    centreline = np.stack((.5 * (base + mid), mid, .5 * (tip + mid), tip), axis=1)
    samples = centreline.reshape(-1, 3)
    cells = np.floor(samples * 5).astype(np.int32)
    hits = np.zeros(len(samples), np.uint8)
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        order = np.lexsort((samples[:, axis], cells[:, u], cells[:, v]))
        boundary = np.any(np.diff(cells[order][:, [u, v]], axis=0), axis=1)
        hits[order[np.r_[True, boundary]]] += 1
        hits[order[np.r_[boundary, True]]] += 1
    return rows, hits.reshape(len(points), -1).sum(1)


def front_mesh(words, mesh, capacity, rows, hits):
    """Spend spare close-range meshlets on a second shoulder of exposed needles."""
    vertices, faces = mesh
    xyz = vertices['position']
    # One extra ring adds four vertices and eight faces. Preserve the budget
    # for all four coarser ranges, even on the largest fan.
    limit = (64 * capacity - len(faces)) // 8
    if limit < 0:
        raise ValueError('Insufficient space for the close needle range')
    length = np.linalg.norm(xyz[rows + 5] - xyz[rows], axis=1)
    best = np.argsort(-length * hits, kind='stable')[:limit]
    selected = np.sort(rows[best[hits[best] >= 3]])
    if not len(selected):
        return words, faces
    # Fit two rings to the three-section source, with the same tip and root.
    # The original midpoint encodes the bend at 48% of the needle length.
    src = xyz[selected[:, None] + np.arange(6)].astype(float)
    base, tip = src[:, 0], src[:, 5]
    mid = src[:, 1:5].mean(1)
    section = src[:, 1:5] - mid[:, None]
    bow = (mid - (.52 * base + .48 * tip)) / (4 * .48 * .52)

    def ring(t, scale):
        centre = base + t * (tip - base) + 4 * t * (1 - t) * 1.16 * bow
        return centre[:, None] + scale * section

    pos = np.concatenate((base[:, None], ring(.2, .99), ring(.8, .97), tip[:, None]), axis=1)
    pos = np.clip(pos, xyz.min(0), xyz.max(0)).astype('<f4').reshape(-1, 3)
    pattern = []
    for i in range(4):
        a, b = i + 1, (i + 1) % 4 + 1
        pattern.extend(((0, b, a), (9, a+4, b+4), (a, b, b+4), (a, b+4, a+4)))
    added = (10 * np.arange(len(selected))[:, None, None] + np.array(pattern)).reshape(-1, 3)
    # The engine's axes reverse FIRG winding. UVs and wind are constant per needle.
    normals = -fir_needles.vertex_normals(pos.astype(float), added)
    data = np.repeat(words[selected], 10, axis=0)
    data[:, :3] = pos.view('<u4')
    data[:, 3] = pack_normals(normals)
    keep = np.ones(len(words), bool)
    keep[selected[:, None] + np.arange(6)] = False
    remaining = faces[keep[faces[:, 0]]]
    return np.vstack((words, data)), np.vstack((remaining, added + len(words)))


def pack_normals(normals):
    n = normals / np.abs(normals).sum(axis=-1, keepdims=True)
    xy = n[..., :2]
    oct_xy = np.where(n[..., 2:] < 0, np.copysign(1-abs(xy[..., ::-1]), xy), xy)
    return np.rint(oct_xy * 32767).astype('<i2').view('<u4')[..., 0]


def meshlets(words, ids, points, normals):
    # Core rings have been reversed to use the compact needle's FIRG winding.
    data = words[ids].copy()
    data[:, :, :3] = points.view('<u4')
    # Keep the exact cooked attributes for the surviving needles. The
    # enlarged cores have their own surface normals (ShootTemplates::octNormal).
    data[-len(normals):, :, 3] = pack_normals(normals)
    faces = [(0, (i+1)%4+1, i+1) for i in range(4)] + [(5, i+1, (i+1)%4+1) for i in range(4)]
    triangles = np.array(faces, '<u4') + np.arange(8, dtype='<u4')[:, None, None]*6
    triangles = triangles @ np.array([1, 256, 65536], '<u4')
    for i in range(0, len(data), 8):
        part = data[i:i+8]
        xyz = points[i:i+8].reshape(-1, 3)
        center = (xyz.min(0) + xyz.max(0)) * .5
        header = np.zeros(8, '<u4')
        header[:3] = center.view('<u4')
        header[4:7] = np.max(abs(xyz-center), axis=0).view('<u4')
        header[7] = 6*len(part) | (8*len(part) << 8)
        yield header, np.concatenate((part.ravel(), triangles[:len(part)].ravel()))


def build(src, companion):
    if (src / 'instances.txt').read_bytes() != (src / 'full/instances.txt').read_bytes():
        raise ValueError('Mismatched full and near placements')
    _, _, templates, names, matrices, skin, _ = fir_reference.read_tree(src)
    w, placements, groups = fir_density.read_companion(src, companion, names, matrices, skin)
    if not np.all((placements[:, 13] & 0xfff00000) == 0x43500000):
        raise ValueError('Expected a cooked crown hierarchy')
    ranges, ends, headers, payload = {}, {}, [], []
    for name, mesh in templates.items():
        first, count = map(int, placements[names.index(name), 14:16])
        original = groups[first:first+count]
        words = fir_density.vertex_words(w, original, mesh)
        offset = len(headers)
        rows, hits = needle_exposure(*mesh)
        reduced = list(reduced_ranges(mesh, 4096-count, rows, hits))
        capacity = 4096 - sum((len(points) + 7) // 8 for _, points, _ in reduced)
        front = front_mesh(words, mesh, capacity, rows, hits)
        for header, data in fir_density.pack_triangles(*front):
            headers.append(header)
            payload.append(data)
        cuts = []
        for ids, points, normals in reduced:
            cuts.append(len(headers)-offset)
            for header, data in meshlets(words, ids, points, normals):
                headers.append(header)
                payload.append(data)
        total = len(headers)-offset
        if total > 4096:
            raise ValueError('Thinned template exceeds the GPU group range')
        ranges[name], ends[name] = (offset, total), cuts
    directory = np.array([ends[k] for k in names], '<u2').ravel().view('<u4')
    g0, start = int(w[7]), int(groups[0, 3])
    fallback = w[g0+groups.size:start]
    delta = len(directory) + (len(headers)-len(groups))*8
    placements[:, 14:16] = [ranges[k] for k in names]
    placements[:, 23] += delta
    w[1], w[6], w[7] = 8, len(headers), g0 + len(directory)
    cursor = start + delta
    for header, data in zip(headers, payload):
        header[3] = cursor
        cursor += len(data)
    if cursor+1 > (128 << 18)-32:
        raise ValueError('Thinned templates exceed the GPU buffer limit')
    body = np.concatenate((w[:g0], directory, np.array(headers).ravel(), fallback, *payload)).tobytes()
    return body + zlib.crc32(body).to_bytes(4, 'little')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('src', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--companion', type=Path, help='Bake the five template ranges after cooking the solid crown')
    args = parser.parse_args()
    if args.companion is None:
        write_crown(args.src, args.output)
    else:
        if args.output.resolve() == args.companion.resolve():
            parser.error('Keep the original companion')
        args.output.write_bytes(build(args.src, args.companion))
