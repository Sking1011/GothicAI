"""Bake moving material coordinates and secondary effects from SI particle caches."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

sys.path.insert(0, str(Path(__file__).parent))
from cycles_surface import particles_from

# Fixed in site space across both arms and both contact domains.
BASE = np.array([-12, -19, -5], 'f')
H = .25
SHAPE = (84, 96, 120)
LEVEL = 20
DT = 1/30
PERIOD = 20


def cells(p):
    xyz = np.floor((p-BASE)/H+.5).astype('i')
    return np.ravel_multi_index(xyz.T, SHAPE, mode='clip')


def bins(idx, weights=None):
    return np.bincount(idx, weights=weights, minlength=np.prod(SHAPE)).reshape(SHAPE).astype('f')


def sample(a, indices):
    return map_coordinates(a, indices, order=1, mode='constant', prefilter=False)


def advect_pair(old, velocity, active, frame):
    # Backtrace displacements, not wrapped texture coordinates. Normalize near
    # free surfaces to avoid blending in zeros from dry neighbours.
    dst = tuple(active)
    step = velocity[(slice(None), *dst)] * DT
    back = active-step/H
    new = np.zeros_like(old)
    weight = sample(old[6], back)
    for k in range(6):
        if (frame + (k//3)*PERIOD//2) % PERIOD:
            prev = sample(old[k], back)/np.maximum(weight, 1.e-5)
            new[k][dst] = prev-step[k%3]
    new[6][dst] = 1
    return new


def lake_step(state, density, velocity, impact, foam, splash, level=None, trace=None):
    height, last, film = state
    # Evolve damped shallow ripples from the measured impact footprint.
    padded = np.pad(height, 1, mode='edge')
    lap = (padded[:-2,1:-1]+padded[2:,1:-1]+padded[1:-1,:-2]+padded[1:-1,2:]-4*height)
    pressure = gaussian_filter(impact, .9)
    forcing = gaussian_filter(pressure, 2.4)-pressure
    updated = (height+.94*(height-last)+.19*lap-.012*height+.003*forcing).clip(-.18,.18)
    if level is None:
        surface = slice(LEVEL-1,LEVEL+2)
        mass = density[:,:,surface]
        flow = (velocity[:,:,:,surface]*mass).sum(-1)/np.maximum(mass.sum(-1),.01)
    else:
        x,y = np.indices(level.shape)
        z = np.rint(LEVEL+level/H).astype(int)
        surface = (x[:,:,None],y[:,:,None],z[:,:,None]+np.arange(-1,2))
        mass = density[surface]
        flow = (velocity[(slice(None),*surface)]*mass).sum(-1)/np.maximum(mass.sum(-1),.01)
    back = np.indices(height.shape, dtype='f')-flow[:2].clip(-5,5)*DT/H
    tracer = sample(film, back)*np.exp(-DT/1.35)
    rate = .32*pressure+.085*gaussian_filter(foam, .7)+.16*splash
    birth = 1-np.exp(-rate)
    if trace is not None:
        # Attribute part of the existing foam to the marked impact. Share
        # the same travel, decay, saturation and birth rate as visible foam.
        fraction = .32*gaussian_filter(trace['impact'],.9)/np.maximum(rate,1.e-10)
        carried = sample(trace['foam'],back)*np.exp(-DT/1.35)
        trace['foam'] = carried+(1-tracer)*birth*fraction.clip(0,1)
    film = tracer+(1-tracer)*birth
    return updated, height, film.astype('f')


def measured_height(pos,vel,vol,meta):
    """Track the top of the connected lake, excluding the falling column."""
    keep = (pos[:,2]<2.)&(vel[:,2]>-6.)
    occupancy = gaussian_filter(bins(cells(pos[keep]))[:,:,:LEVEL+9]*vol/H**3,.82)
    # A crossing needs support from below. Detached spray is reconstructed
    # separately and cannot lift the entire lake surface.
    mask = occupancy[:,:,LEVEL-2:]>.36
    height = (np.cumprod(mask,axis=2).sum(2)-2.5)*H
    valid = mask[:,:,0].astype('f')
    values = gaussian_filter(height*valid,1.1)
    height = values/np.maximum(gaussian_filter(valid,1.1),.6)
    # Blend the outermost metres into the distant lake. Only the rendered
    # surface is tapered. The native MAC field and the outlet stay intact.
    x,y = np.indices(height.shape)*H+BASE[:2,None,None]
    lo = np.array(meta['origin'])
    hi = lo+np.array(meta['dims'])*meta['dx']
    distance = np.minimum.reduce([x-lo[0],hi[0]-x,y-lo[1],-2.-y])
    fade = np.clip((distance-meta['dx'])/3.,0,1)
    return (height*fade*fade*(3.-2.*fade)).astype('f')


def bake(run, out, start, end):
    meta = json.loads((run/'cache/stflip_meta.json').read_text())
    if meta['settings']['fps'] != 30 or not 1 <= start <= end <= meta['frame_end_baked']:
        raise ValueError('Expected a continuous 30 Hz sequence')
    out.mkdir(parents=True, exist_ok=False)
    info = dict(cache=meta['cache_owner_id'], start=start, end=end)
    vol = meta['dx']**3/meta['settings']['particles_per_cell']
    rest = np.zeros((7,*SHAPE),'f')
    wet = np.zeros(SHAPE,'f')
    water = np.zeros((3,*SHAPE[:2]),'f')
    fog = np.zeros(SHAPE,'f')
    trace = None
    for frame in range(start,end+1):
        with np.load(run/'cache'/f'stflip_{frame:06}.npz') as raw:
            pos = particles_from(raw)
            vel = raw['velocities'].astype('f')
            tagged = raw['tracked'] if 'tracked' in raw else None
        if not np.isfinite(vel).all():
            raise ValueError(f'Invalid velocity at {frame}')
        physical = 'contact' in meta
        level = measured_height(pos,vel,vol,meta) if physical else None
        keep = (pos[:,2]>(-1. if physical else -.54)) & (pos[:,1]<4.5)
        if tagged is not None:
            # Only the liquid phase contributes to the resolved impact.
            marked = np.zeros(len(pos),bool)
            marked[tagged[tagged<len(pos)]] = True
            marked = marked[keep]
        pos,vel = pos[keep],vel[keep]
        idx = cells(pos)
        rho = gaussian_filter(bins(idx),.78)
        velocity = np.array([gaussian_filter(bins(idx,u),.78)/np.maximum(rho,.003)
                             for u in vel.T])
        rho *= vol/H**3
        moving = np.array(np.nonzero(rho>.004))
        rest = advect_pair(rest, velocity, moving, frame)
        with np.load(run/'cache'/f'stflip_ww_{frame:06}.npz') as ww:
            live = ww['life']>0
            p,k,s = ww['pos'][live],ww['kind'][live],ww['vel'][live]
        def relative_height(points):
            if level is None:
                return points[:,2]
            return points[:,2]-sample(level,((points[:,:2]-BASE[:2])/H).T)
        above = relative_height(pos)
        falls = (abs(above-.38)<.19)&(vel[:,2]<-8)
        impact = bins(idx[falls],-vel[falls,2]*vol/.38).sum(2)
        rising = (abs(above-.38)<.19)&(vel[:,2]>2)
        splash = bins(idx[rising],vel[rising,2]*vol/.38).sum(2)
        foam = bins(cells(p[(k==0)&(abs(relative_height(p))<.36)])).sum(2)
        if tagged is not None:
            if trace is None:
                trace = {'foam':np.zeros_like(impact)}
            hit = falls & marked
            trace['impact'] = bins(idx[hit],-vel[hit,2]*vol/.38).sum(2)
        water = lake_step(water,rho,velocity,impact,foam,splash,level,trace)
        spray = (k==2)&(p[:,2]>.03)&(p[:,2]<22.9)
        origins,launch = p[spray],s[spray]
        if meta.get('parcels',physical):
            with np.load(run/f'parcels_{frame:06}.npz') as raw:
                origins,launch = raw['pos'],raw['vel']
        spray_mass = bins(cells(origins))
        # Air entrains a fraction of the spray velocity. Drag slows the mist
        # and a weak updraft carries the finest fraction above the strikes.
        src = .022*spray_mass
        if physical:
            top = np.rint(LEVEL+level/H).astype(int)
            src[(*np.indices(level.shape),top+1)] += .075*impact+.12*splash
        else:
            src[:,:,LEVEL+1] += .075*impact+.12*splash
        plume = np.array(np.nonzero(gaussian_filter(fog+src, .65)>.0005))
        vox = tuple(plume)
        speed = np.array([gaussian_filter(bins(cells(origins),a),1.)[vox]
                          for a in launch.T])
        speed /= np.maximum(gaussian_filter(spray_mass,1.)[vox],.1)
        speed = (.13*speed).clip(-1.6,1.6)+np.array([[.31],[-.54],[.74]])
        carried = sample(fog,plume-speed*DT/H)
        fog.fill(0)
        fog[vox] = carried*np.exp(-DT/.6)
        fog = gaussian_filter(fog+src,.52).clip(0,1.6)
        if physical:
            fog[np.arange(SHAPE[2])<top[:,:,None]] = 0
        else:
            fog[:,:,:LEVEL] = 0
        wet = np.maximum(wet*np.exp(-DT/8),
                         np.clip(gaussian_filter(rho+.18*spray_mass,1.15)*3+fog,0,1))
        # Encode displacements on a narrow band. Use one extra ring to
        # interpolate coordinates just outside the original marker cloud.
        keys = np.flatnonzero(rest[6]).astype('i')
        dirty = np.flatnonzero(wet>.01).astype('i')
        cloud = np.flatnonzero(fog>.004).astype('i')
        np.savez(out/f'{frame:06}.npz',keys=keys,
                 offset=np.rint(rest[:6].reshape(6,-1)[:,keys].clip(-30,30)*1000).astype('i2'),
                 cloud=cloud, mist=fog.flat[cloud].astype('f2'),
                 rock=dirty, wet=(wet.flat[dirty]*255).astype('u1'),
                 height=level if physical else water[0], foam=water[2], impact=impact, splash=splash,
                 **({} if trace is None else {'marked_foam':trace['foam'],
                                              'marked_impact':trace['impact']}))
        if frame%10==0 or frame in (start,end):
            print('Transport',frame,len(keys),len(cloud),impact.sum(),water[2].sum(),flush=True)
    (out/'source.json').write_text(json.dumps(info))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('run', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('start', type=int)
    parser.add_argument('end', type=int)
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    bake(**vars(parser.parse_args(args)))
