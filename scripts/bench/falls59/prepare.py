"""Generate the shared procedural gorge and the independent UE ribbon meshes in UE centimetres."""
import struct
import sys
from pathlib import Path
import numpy as np


def mesh(name, patches):
    vertices, triangles = [], []
    offset = 0
    for pos, uv in patches:
        rows, cols = pos.shape[:2]
        normal = np.cross(np.gradient(pos, axis=1), np.gradient(pos, axis=0))
        normal /= np.maximum(1e-8, np.linalg.norm(normal, axis=-1, keepdims=True))
        vertices.append(np.concatenate([pos, normal, uv], axis=2).reshape(-1, 8))
        i = np.arange(rows * cols).reshape(rows, cols)[:-1, :-1].ravel() + offset
        triangles.extend([np.stack([i, i+cols, i+1], axis=1), np.stack([i+1, i+cols, i+cols+1], axis=1)])
        offset += rows * cols
    v = np.concatenate(vertices).astype('<f4')
    t = np.concatenate(triangles).astype('<u4')
    if not np.isfinite(v).all() or len(v) >= 65536 or t.max() >= len(v):
        raise ValueError(name)
    (out / (name+'.bin')).write_bytes(struct.pack('<II', len(v), len(t)) + v.tobytes() + t.tobytes())


def grid(nx, ny):
    y, x = np.mgrid[0:1:complex(ny), 0:1:complex(nx)]
    return x, y


def xyz(*vals):
    return np.stack(np.broadcast_arrays(*vals), axis=-1)


out = Path(sys.argv[1])
out.mkdir(exist_ok=True, parents=True)
(out/'views.txt').write_text('''wide 31450 21600 4500 30850 23650 5100
close 31200 22550 4220 30850 23350 4120
side 30270 22450 4140 31090 23060 4050
''')
u, v = grid(201, 101)
x = 31178 + (u-.5)*7600
z = 3650 + v*2920
rng = np.random.default_rng(59)
rough = 52*np.sin(x*.013+z*.003) + 35*np.cos(z*.024+x*.002) + 17*rng.standard_normal(u.shape)
y = 23800 + rough - 1400*np.clip((np.abs(x-31100)-970)/1500, 0, 1)
z -= 240*(v**8)*(1+np.sin(.004*x))*.35
rock = [(xyz(x, y, z), xyz(x/500, z/500))]
u, v = grid(161, 121)
x, y = 31178+(u-.5)*8000, 18500+v*6200
rock.append((xyz(x, y, 3660+45*np.sin(x/178)*np.sin(y/161)), xyz(x/500, y/500)))
mesh('Rock', rock)
mesh('Lake', [(xyz(x, y, 3977.901), xyz(x/500, y/500))])
curtains, foam = [], []
for lip, hit, end in [(30587, 30818, 23064), (31301, 31506, 23007)]:
    u, v = grid(61, 108)
    for layer in range(3):
        # Horizontal speed at the lip, then gravitational acceleration.
        t = 2.22*v
        z = 6326 - 490.5*t*t
        width = 203 + 56*v + 21*np.sin(10*v+layer)
        x = lip + (hit-lip)*v + (2*u-1)*width + 9*np.sin(28*v+layer*11+u*5)
        y = 23840+(end-23840)*v+55*(layer-1)+32*np.sin(u*19+layer*7+v*4)+13*np.cos(v*18+u*7)
        curtains.append((xyz(x, y, z), xyz(u, v+layer*2)))
    u, v = grid(53, 53)
    foam.append((xyz(hit+(u-.5)*1050, end+(v-.5)*1050, 3983), xyz(u, v)))
mesh('Curtain', curtains)
mesh('Whitewater', foam)
