"""Measure both plunge jets and cut a common lake bed into the offline site."""
import argparse
import json
from pathlib import Path
import numpy as np
from cycles_surface import particles_from


def original_bed(path, x, y):
    """Topmost submerged terrain, sampled at the same nodes as the render mesh."""
    from scipy.ndimage import distance_transform_edt
    lines = path.read_text().splitlines()
    v = np.array([line.split()[1:] for line in lines if line.startswith('v ')],float)
    faces = np.array([line.split()[1:] for line in lines if line.startswith('f ')],int)-1
    height = np.full((len(x),len(y)), -np.inf)
    for a,b,c in v[faces]:
        if min(a[2],b[2],c[2])>0:
            continue
        i,j = np.array([a,b,c])[:,:2].T
        u = slice(*x.searchsorted([i.min(),i.max()]))
        w = slice(*y.searchsorted([j.min(),j.max()]))
        if u.stop==u.start or w.stop==w.start:
            continue
        d,e = b-a,c-a
        det = d[0]*e[1]-d[1]*e[0]
        if abs(det)<1.e-10:
            continue
        xx,yy = x[u,None]-a[0],y[None,w]-a[1]
        l,r = (e[1]*xx-e[0]*yy)/det,(d[0]*yy-d[1]*xx)/det
        z = a[2]+l*d[2]+r*e[2]
        valid = (l>=0)&(r>=0)&(l+r<=1)&(z<0)
        np.maximum(height[u,w],z,out=height[u,w],where=valid)
    missing = ~np.isfinite(height)
    if missing.all():
        raise ValueError('No submerged terrain')
    nearest = distance_transform_edt(missing,return_distances=False,return_indices=True)
    return height[tuple(nearest)],missing


def impacts(cache, x, y):
    meta = json.loads((cache/'stflip_meta.json').read_text())
    vol = meta['dx']**3/meta['settings']['particles_per_cell']
    force = np.zeros((2,len(x),len(y)))
    shots = range(100,315)
    for frame in shots:
        with np.load(cache/f'stflip_{frame:06}.npz') as raw:
            pos = particles_from(raw)
            vz = raw['velocities'][:,2].astype(float)
        down = (abs(pos[:,2]-.38)<.19)&(vz<-8)
        for k, condition in enumerate((pos[:,0]<-1.95,pos[:,0]>=-1.95)):
            keep = down&condition
            axes = [np.r_[a,a[-1]+.1]-.05 for a in (x,y)]
            force[k] += np.histogram2d(*pos[keep,:2].T,bins=axes,
                                       weights=vz[keep]**2*1000*vol/.38)[0]
    return force/len(shots)


def sculpt(site, cache, out):
    from scipy.ndimage import gaussian_filter
    x,y = np.arange(-12,12.01,.1),np.arange(-21,2.01,.1)
    original,missing = original_bed(site/'collider_rock.obj',x,y)
    force = impacts(cache,x,y)
    X,Y = np.meshgrid(x,y,indexing='ij')
    floor = original.copy()
    cuts = []
    for field in force:
        if field.sum()<=0:
            raise ValueError('Missing impact')
        cx,cy = [(a*field).sum()/field.sum() for a in (X,Y)]
        profile = gaussian_filter(field,13.)
        profile /= profile.max()
        cuts.append(profile)
        i,j = np.argmin(abs(x-cx)),np.argmin(abs(y-cy))
        print('Impact',cx,cy,'N',field.sum(),'depth',-original[i,j],'inferred',missing[i,j])
    share = gaussian_filter(force.sum(0),32)
    share /= share.max()
    # The shoulders return to the original bottom outside the plunge zones.
    weight = np.clip(share*2.6-.15,0,1)
    weight *= weight*(3-2*weight)
    bowl = .64*share+sum(1.05*a for a in cuts)
    floor -= weight*bowl
    # Rounded remnants on the banks, away from the core of each jet.
    for a,b,r in [(-8.1,-8.7,.58),(-6.9,-10.4,.51),(-2.9,-5.7,.39),
                  (-1.6,-10.8,.47),(3.8,-8.5,.61),(4.,-9.2,.34)]:
        rr = ((X-a)**2+.68*(Y-b)**2)/r**2
        floor += r*.75*np.maximum(0,1-rr)**1.5
    np.savez(out,x=x,y=y,z=floor,original=original,missing=missing,force=force)
    print('Limits',floor.min(),floor.max(),'unknown fraction',missing.mean())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for arg in ('site','cache','out'):
        parser.add_argument(arg,type=Path)
    sculpt(**vars(parser.parse_args()))


def bed_mesh(data, material=None):
    """Use exactly the triangles sampled by bed_height for Cycles and diagnostics."""
    import bpy
    x,y,z = data['x'],data['y'],data['z']
    v = np.stack([*np.meshgrid(x,y,indexing='ij'),z],axis=-1).reshape(-1,3)
    i = np.arange(len(v)).reshape(z.shape)[:-1,:-1].ravel()
    j = i+len(y)
    tri = np.vstack([np.column_stack([i,j,i+1]),np.column_stack([j,j+1,i+1])])
    mesh = bpy.data.meshes.new('Plunge basin')
    mesh.from_pydata(v.tolist(),[],tri.tolist())
    mesh.polygons.foreach_set('use_smooth',np.ones(len(tri),bool))
    mesh.update()
    if material:
        mesh.materials.append(material)
    obj = bpy.data.objects.new(mesh.name,mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def bed_height(data,x,y):
    """Piecewise linear interpolation over the two triangles of each square."""
    ax,ay,z = data['x'],data['y'],data['z']
    fx = np.clip((x-ax[0])/(ax[1]-ax[0]),0,len(ax)-1.00001)
    fy = np.clip((y-ay[0])/(ay[1]-ay[0]),0,len(ay)-1.00001)
    i,j = fx.astype(int),fy.astype(int)
    a,b = fx-i,fy-j
    return np.where(a+b<=1,z[i,j]*(1-a-b)+z[i+1,j]*a+z[i,j+1]*b,
                    z[i+1,j+1]*(a+b-1)+z[i+1,j]*(1-b)+z[i,j+1]*(1-a))
