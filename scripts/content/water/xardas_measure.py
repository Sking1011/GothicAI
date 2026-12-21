"""Read and compare local Xardas runs. All distances in SI, positive X down."""
import argparse
import json
from pathlib import Path
import re
import sys

import numpy as np
from scipy import ndimage

from cycles_inlets import CASES

L = 4.8


def foam_array(path):
    head = path.read_text().split('boundaryField')[0].split('internalField')[1]
    field = re.search(r'nonuniform\s+List<\w+>\s+(\d+)\s*\((.*)\)\s*;',head,re.S)
    if not field:
        raise ValueError(f'No resolved field at {path}')
    return np.fromstring(field[2].replace('(',' ').replace(')',' '),sep=' ').reshape(int(field[1]),-1)


def cloud_balance(root):
    """Track actual cloud mass and momentum. Missing IDs do not prove re-entry."""
    data = []
    for path in root.glob('*/lagrangian/dropletCloud/d'):
        def field(name,width=1):
            payload = path.with_name(name).read_text().split('}',1)[1]
            body = re.search(r'(\d+)\s*\((.*?)\)\s*//',payload,re.S)
            if not body:
                raise ValueError(f'Unsupported cloud format at {path.parent/name}')
            values = np.fromstring(body[2].replace('(',' ').replace(')',' '),sep=' ')
            if len(values)!=int(body[1])*width or not np.isfinite(values).all():
                raise ValueError(f'Invalid {name} cloud data')
            return values if width==1 else values.reshape(-1,width)
        volume = np.pi/6*field('d')**3*field('nParticle')
        momentum = 1000.*volume[:,None]*field('U',3)
        t = float(path.parents[2].name)
        for label,vol,imp in zip(field('origId'),volume,momentum,strict=True):
            data.append([t,label,vol,*imp])
    return np.array(sorted(data))


def samples(root,frame,include_parcels=False):
    """Return coordinates, velocity, volume per sample, and voxel side (zero for particles)."""
    cells = root/f'cells-{frame:03}.bin'
    points = root/f'points-{frame:03}.npz'
    if cells.exists():
        a = np.fromfile(cells,'<f').reshape(-1,8)
        return a[:,:3],a[:,5:],a[:,3]**3*a[:,4],a[:,3]
    if points.exists():
        with np.load(points) as d:
            p,v,h = d['p'],d['v'],float(d['dx'])
        if include_parcels and (root/'budget.jsonl').exists():
            # Budget moves real markers into a second array. The earliest
            # window runs saved them in box space, later ones in world space.
            meta = json.loads((root/'run.json').read_text())
            with np.load(root/f'parcels_{frame:06}.npz') as raw:
                pos,vel = raw['pos'],raw['vel']
            if 'scale' in meta:
                x,y,z,_ = CASES[meta['case']]
                pos = pos-[x-L/2,y-L/2,z-L-.6]
            x,y,z = pos.T
            u,r,t = vel.T
            keep = (z>.6)&(z<L+.6)
            p = np.vstack([p,np.c_[L+.6-z,x,L-y][keep]])
            v = np.vstack([v,np.c_[-t,u,-r][keep]])
        return p,v,np.full(len(p),h**3/8),None
    folders = [x for x in root.iterdir() if x.name[0].isdigit() and abs(float(x.name)-frame/30)<1.e-6]
    if len(folders)!=1:
        raise ValueError(f'Expected one sample for {root} at {frame}')
    folder, = folders
    a = foam_array(folder/'alpha.water')[:,0]
    v = foam_array(folder/'U')
    n = round(len(a)**(1/3))
    h = L/n
    p = (np.indices((n,n,n))[::-1].reshape(3,-1).T+.5)*h
    if (root/'split.json').exists():
        cut = int((root/'split.json').read_text())*h
        p = np.vstack([p[p[:,0]<cut],p[p[:,0]>=cut]])
    return p,v,a*h**3,np.full(len(p),h)


def raster(p,vol,h,n):
    """Deposit water volumes into a common uniform grid without filling gaps."""
    dx = L/n
    if h is None:
        return np.histogramdd(p,n,range=[(0,L)]*3,weights=vol)[0]/dx**3
    grid = np.zeros((n,n,n))
    for size in np.unique(h):
        m = round(L/size)
        if n%m:
            raise ValueError(f'Incompatible evaluation grid {m} -> {n}')
        ids = h==size
        level = np.histogramdd(p[ids],m,range=[(0,L)]*3,weights=vol[ids])[0]/size**3
        for axis in range(3):
            level = np.repeat(level,n//m,axis=axis)
        grid += level
    return grid


def section(p,v,w,h,center):
    """Signed flow and water-weighted vertical speed through a 60 cm slab."""
    if h is None:
        fraction = (abs(p[:,0]-center)<.3).astype(float)
    else:
        left = np.maximum(p[:,0]-.5*h,center-.3)
        right = np.minimum(p[:,0]+.5*h,center+.3)
        fraction = (right-left).clip(0)/h
    mass = w*fraction
    flux = (mass*v[:,0]).sum()
    lateral = np.histogram(p[:,1],bins=32,range=(0,L),weights=mass)[0]
    return flux/.6,flux/max(mass.sum(),1.e-12),(lateral>.001).sum()*L/32


def measure(path,case,n):
    x = []
    apertures = []
    histogram = []
    sizes = []
    for frame in range(25,175 if case=='impact' else 115):
        p,v,w,h = samples(path,frame,include_parcels=True)
        if not len(p) or not all(np.isfinite(y).all() for y in (p,v,w)) or w.sum()<.1:
            raise ValueError(f'Invalid liquid or velocity in {path} at {frame}')
        sections = [section(p,v,w,h,d) for d in (.9,2.4,3.9)]
        discharge,down,width = sections[0]
        speed = np.linalg.norm(v,axis=1)
        if speed[w>1.e-7].max()>100:
            raise ValueError(f'Unstable speed in {path} at {frame}')
        phase = raster(p,w,h,n)
        depth = phase.sum(2)*L/n
        occupied = depth>.15
        gaps,k = ndimage.label(ndimage.binary_fill_holes(occupied)&~occupied)
        apertures.append(gaps>0)
        connected,num = ndimage.label(phase>.5)
        masses = np.bincount(connected.ravel(),weights=phase.ravel())[1:]
        volumes = np.sort(masses)[:-1]*(L/n)**3
        detached = volumes.sum()
        diameter = (6*volumes/np.pi)**(1/3)
        # Equivalent diameters of thresholded components, not spray radii.
        histogram.append(np.histogram(diameter,[0,.3,.6,1.2,np.inf],weights=volumes)[0])
        if h is not None:
            mask = (w>.01*h**3)&(w<.99*h**3)
            sizes.append(np.histogram(h[mask],[0,.225,.45,.9,np.inf])[0])
        pool = phase[n//2:].sum()*(L/n)**3
        x.append([frame,discharge,w.sum(),occupied.mean(),k,(gaps>0).sum()*(L/n)**2,
                  detached,speed[w>1.e-7].max(),*(v*w[:,None]).sum(0),down,width,
                  *sections[1],*sections[2],pool])
    # Durations of overlapping projected voids. A split or merge is one event.
    labels,_ = ndimage.label(np.stack(apertures))
    spans = [bounds[0].stop-bounds[0].start for bounds in ndimage.find_objects(labels)]
    return np.array(x),dict(gap_frames=spans,detached_m3=np.mean(histogram,0).tolist(),
                            interface_cells=np.sum(sizes,axis=0).tolist() if sizes else None)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('paths',nargs='+',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True)
    status = {}
    for path in args.paths:
        case = path.name.split('-')[-1]
        if (path/'run.json').exists():
            case = json.loads((path/'run.json').read_text())['case']
        try:
            a,details = measure(path,case,32)
            cloud = cloud_balance(path)
            if len(cloud):
                np.savetxt(args.out/(path.name+'-cloud.csv'),cloud,delimiter=',',
                           header='seconds,id,volume_m3,px,py,pz')
                details['cloud_ids'] = np.unique(cloud[:,1]).astype(int).tolist()
        except (ValueError,OSError) as exc:
            print(path,exc)
            status[path.name] = dict(error=str(exc))
            continue
        np.savetxt(args.out/(path.name+'.csv'),a,delimiter=',',
                   header='frame,Q_m3_s,volume_m3,coverage,holes,gap_m2,disconnected_m3,vmax,'
                          'px_rho,py_rho,pz_rho,down,width,Q24,down24,width24,Q39,down39,width39,lower_m3')
        status[path.name] = dict(mean=a.mean(0).tolist(),std=a.std(0).tolist(),frames=len(a),**details)
        print(path.name,len(a),a.mean(0)[1:8].round(3))
    (args.out/'summary.json').write_text(json.dumps(status,indent=2))
    if any('error' in s for s in status.values()):
        sys.exit(1)
