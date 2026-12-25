"""Prepare the free-fall control and eroded copy of the Xardas site in Blender."""
from pathlib import Path
import shutil
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from cycles_surface import particles_from


def envelope(run, first, last):
    """Bounds carrying at least 95% of downward flux in each half-metre slice."""
    z = np.arange(.5, 22.1, .5)
    edges = np.arange(-16., 10.1, .1)
    hist = np.zeros((2, len(z), 2, len(edges)-1))
    for i in range(first, last+1):
        with np.load(run/'cache'/f'stflip_{i:06}.npz') as raw:
            p, v = particles_from(raw), raw['velocities'].astype(np.float32)
        active = (p[:, 2] >= .25) & (p[:, 2] < 22.25) & (v[:, 2] < -1)
        p, w = p[active], -v[active, 2]
        arm = (p[:, 0] > -1.9).astype(int)
        level = ((p[:, 2]-.25)*2).astype(int)
        for k in (0, 1):
            bins = np.searchsorted(edges, p[:, k])-1
            np.add.at(hist[:, :, k], (arm, level, bins.clip(0, len(edges)-2)), w)
    cumulative = hist.cumsum(-1)
    if np.any(cumulative[..., -1] == 0):
        raise ValueError("Both arms must reach every level after warm-up")
    cumulative /= cumulative[..., -1:]
    # Four tails of 1.25% apiece bound the flux outside the rectangle.
    lo = edges[(cumulative < .0125).sum(-1)]
    hi = edges[(cumulative < .9875).sum(-1)+1]
    return np.stack([np.broadcast_to(z, lo.shape[:2]), lo[..., 0], hi[..., 0],
                     lo[..., 1], hi[..., 1]], axis=2)


def retreat(vertices, profile, clearance):
    """Smoothly recede the back wall in +Y, retaining the lip, bed and flanks."""
    x, y, z = vertices.T
    def blend(t):
        t = np.clip(t, 0, 1)
        return t*t*(3-2*t)
    distance = np.zeros(len(x))
    for arm in profile:
        lo, hi, front, back = [np.interp(z, arm[:, 0], col) for col in arm.T[1:]]
        side = blend((x-lo+1.1)/.95)*blend((hi+1.1-x)/.95)
        vertical = blend((22.1-z)/1.15)*blend((z+.1)/.6)
        # Leave the opposite bank and the underwater floor alone.
        weight = side*vertical*blend((y-front+1.5)/1.2)
        distance = np.maximum(distance, weight*np.maximum(0, back+clearance-y))
    return distance


def prepare(site, output, profile):
    import bmesh
    output.mkdir(parents=True, exist_ok=False)
    for name in ('site.json', 'orig_waterfall.obj', 'orig_pool.obj', 'orig_skirt.obj'):
        shutil.copyfile(site/name, output/name)
    mesh = bmesh.new()
    verts = []
    for line in (site/'collider_rock.obj').read_text().splitlines():
        if line.startswith('v '):
            verts.append(mesh.verts.new(tuple(map(float, line.split()[1:]))))
        elif line.startswith('f '):
            mesh.faces.new([verts[int(i)-1] for i in line.split()[1:]])
    if profile is None:
        for height in (0., 22.1):
            bmesh.ops.bisect_plane(mesh, geom=[*mesh.verts, *mesh.edges, *mesh.faces],
                                   dist=.0001, plane_co=(0, 0, height), plane_no=(0, 0, 1))
        wall = [f for f in mesh.faces if 0 < f.calc_center_median().z < 22.1]
        bmesh.ops.delete(mesh, geom=wall, context='FACES')
    else:
        np.save(output/'clearance.npy', profile)
        for _ in range(5):
            edges = [e for e in mesh.edges if e.calc_length() > .55 and
                     any(-10 < v.co.x < 8 and -12 < v.co.y < 3 and -1 < v.co.z < 24
                         for v in e.verts)]
            if not edges:
                break
            bmesh.ops.subdivide_edges(mesh, edges=edges, cuts=1, use_grid_fill=True)
        displacement = retreat(np.array([v.co[:] for v in mesh.verts]), profile, .38)
        for vertex, dy in zip(mesh.verts, displacement):
            vertex.co.y += dy
        print('Recessed vertices', np.count_nonzero(displacement), 'max metres', displacement.max())
    bmesh.ops.triangulate(mesh, faces=list(mesh.faces))
    mesh.verts.index_update()
    with (output/'collider_rock.obj').open('w') as stream:
        for vertex in mesh.verts:
            print('v', *vertex.co, file=stream)
        for face in mesh.faces:
            print('f', *(v.index+1 for v in face.verts), file=stream)
    mesh.free()


if __name__ == '__main__':
    source, dest, control, first, last = sys.argv[sys.argv.index('--')+1:]
    profile = None if control == 'clear' else envelope(Path(control), int(first), int(last))
    prepare(Path(source), Path(dest), profile)
