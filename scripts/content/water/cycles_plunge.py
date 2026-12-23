"""One three-dimensional waterfall and plunge pool with prescribed body motion."""
import argparse
import json
from pathlib import Path
import sys
import time
import uuid

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).parent))
from cycles_basin import bed_height, bed_mesh
from cycles_contact import add_obstacle, motion, suspended_barrel
from cycles_exchange import Budget
from bl_ext.user_default.st_flip.addon import voxelize, operators
from bl_ext.user_default.st_flip.stflip import Params, STFLIPSolver
from bl_ext.user_default.st_flip.stflip.whitewater import Whitewater, WhitewaterParams

CONTACT = 114
TRACKED = 1 << 8


def static_geometry(cliff, deps, grid, bed):
    dims,dx,origin = grid
    field = np.full(dims,100.,'f')
    voxelize._solid_sdfs_from_objects([cliff],deps,origin,dx,((field,(.5,)*3),))
    x,y,z = [o+(np.arange(n)+.5)*dx for n,o in zip(dims,origin)]
    # Extend the eroded free-fall corridor through the source boxes. The
    # original solidified cliff folds into the second lip above 22 metres.
    for arm in np.load('site/clearance.npy'):
        a,b,front,back = [np.interp(z,arm[:,0],col) for col in arm.T[1:]]
        back += np.clip((z-21.4)*1.25,0.,1.95)
        lateral = np.minimum(x[:,None]-a,b-x[:,None])[:,None,:]
        depth = np.minimum(y[:,None]-front,back-y[:,None])[None,:,:]
        np.maximum(field,np.minimum(lateral,depth)+.35,out=field)
    height = bed_height(bed,x[:,None],y[None,:])
    # Only the exposed cliff survives above the eroded section.
    field[:,:,z<-.5] = 100.
    np.minimum(field,z-height[:,:,None],out=field)
    np.minimum(field,np.maximum(-2-y[None,:,None],z-.2),out=field)
    return field


def bake(parent, bed_path, events, out, resolution, frames, mode, end_y, stock=False):
    if end_y > -17 or end_y < -20:
        raise ValueError('The drain must lie beyond the complete cask trajectory')
    out.mkdir(parents=True,exist_ok=False)
    cache = out/'cache'
    cache.mkdir()
    bed = dict(np.load(bed_path))
    np.savez(out/'bed.npz',**bed)
    cfg = json.loads((parent/'run_meta.json').read_text())
    bpy.ops.wm.open_mainfile(filepath=str((parent/'xardas_waterfall_stflip.blend').resolve()),
                             load_ui=False)
    scene = bpy.context.scene
    scene.frame_start,scene.frame_end = 1,frames
    scene.render.fps = 30
    domain = scene.objects['STFLIP_Domain']
    lo = np.array([-10.6,end_y,-5.85])
    hi = np.array([6.6,3.,26.45])
    spacing = (hi[2]-lo[2])/resolution
    lo[2] = -round(-lo[2]/spacing)*spacing
    hi[2] = lo[2]+resolution*spacing
    domain.location = .5*(lo+hi)
    domain.dimensions = hi-lo
    scene.stflip.cache_dir = str(cache.resolve())
    scene.stflip.resolution = resolution
    scene.stflip.sparse = False
    scene.stflip.st_enabled = stock
    scene.stflip.surface_tension = .072
    for name in ('Pool_Outflow','Plunge_Pool_Liquid'):
        scene.objects[name].stflip.role = 'NONE'
        scene.objects[name].hide_viewport = True
    bed_mesh(bed)
    moving = []
    if mode in ('swimmer','barrel','probe'):
        pivot = Vector(json.loads(Path('site/site.json').read_text())['origin_blender_m'])
        trace = motion(events)
        if mode=='probe':
            trace = suspended_barrel(trace,pivot,(1.45,-6.5))
            with (out/'probe.jsonl').open('w') as stream:
                for row in [trace[0],*trace[1]]:
                    print(json.dumps(row),file=stream)
        moving.append(add_obstacle('swimmer' if mode=='swimmer' else 'barrel',
                                   trace,pivot,start=CONTACT))
    scene.frame_set(1)
    deps = bpy.context.evaluated_depsgraph_get()
    deps.update()
    grid = voxelize.domain_grid(domain,resolution)
    dims,dx,origin = grid
    print('Domain',dims,dx,origin,flush=True)
    if np.max(abs(np.asarray(origin)-lo))>.01:
        raise ValueError('Unexpected domain transform')
    s = STFLIPSolver(Params(resolution=tuple(dims),dx=dx,frame_dt=1/30,
                      cfl_target=3.,pressure_solver='multigrid',pcg_tol=.0005,
                      transfer='apic',jitter_strength=float(stock),st_enabled=stock,
                      surface_tension=.072),backend='cuda')
    static = static_geometry(scene.objects['Cliff_Collider'],deps,grid,bed)
    s.set_solid_sdf(static)
    x,y,z = np.ogrid[tuple(slice(n) for n in dims)]
    Y,Z = origin[1]+(y+.5)*dx,origin[2]+(z+.5)*dx
    # One open cell around the three banks communicates with the far lake.
    drain = ((x==0)|(x==dims[0]-1)|(y==0)) & (Z<2.) & (Y<-2.)
    mask = (Z<0)&(Y<-2.)&(static>0)&~drain
    s.add_liquid_mask(mask)
    s.pos = (s.be.xp.floor(s.pos*(2/dx))+.5)*(.5*dx)
    s.add_outflow(drain)
    sources = {}
    for entry in cfg['inflows']:
        obj = scene.objects[entry['name']]
        if mode=='still' or (mode in ('one','two') and entry['lip']!=1+int(mode=='two')):
            obj.stflip.role = 'NONE'
            continue
        cells = voxelize.mask_from_object(obj,deps,origin,dx,dims)
        print('Source',obj.name,int(cells.sum()),int((cells & (static<=0)).sum()),flush=True)
        cells &= static>0
        if not cells.any():
            raise ValueError(f'Empty source {obj.name}')
        sources[s._next_source] = entry['lip']
        s.add_inflow(cells,tuple(obj.stflip.inflow_velocity))
    meta = dict(cache_owner_id=uuid.uuid4().hex,dx=dx,dims=list(map(int,dims)),
                origin=list(map(float,origin)),sources=sources,mode=mode,contact=CONTACT,
                solver='st-flip' if stock else 'conservative-apic', parcels=not stock,
                settings=dict(fps=30,particles_per_cell=8),frame_end_baked=0)
    bpy.ops.wm.save_as_mainfile(filepath=str((out/'plunge.blend').resolve()),copy=True)
    audit = None if stock else Budget(s,origin,open_lake=True)
    ww = Whitewater(s,WhitewaterParams(max_particles=80000))
    start = time.monotonic()
    for frame in range(1,frames+1):
        if moving and frame>=75:
            scene.frame_set(frame)
            deps = bpy.context.evaluated_depsgraph_get()
            obstacle = voxelize.sdf_from_objects(moving,deps,origin,dx,dims)
            velocity = None
            if frame>75:
                velocity = voxelize.solid_velocity_from_objects(
                    moving,previous,deps,origin,dx,dims,1/30,prev_vertices=verts)
            previous,verts = operators._capture_obstacle_state(moving,deps)
            s.set_solid_sdf(np.minimum(static,obstacle),solid_vel=velocity)
            if mode=='probe' and frame>=CONTACT:
                # Tag the fast water approaching the suspended cask. The
                # provenance field follows the marker through detach/return
                # and is never read by the pressure or advection kernels.
                body = s.be.xp.asarray(obstacle)
                phases = [(s.pos,s.vel,s.source_id)]
                if audit:
                    free = audit.drops.free
                    phases.append((free['pos'],free['vel'],free['source_id']))
                for pos,vel,source in phases:
                    fast = s.be.xp.flatnonzero(vel[:,2] < -8.)
                    if len(fast):
                        near = s._sample_cells(body,pos[fast]) <= .18
                        source[fast[near]] |= TRACKED
        stats = s.step_frame()
        if audit:
            audit.save(out,frame)
        elif frame == 1:
            spread = float(s.be.xp.std(s.dt_resid))
            if not s.p.st_enabled or not spread > 0:
                raise RuntimeError('No temporal spread in ST-FLIP control')
            meta['initial_time_std'] = spread
        pos = s.be.to_numpy(s.pos)+np.asarray(origin,'f')
        vel = s.be.to_numpy(s.vel)
        if np.max(abs(pos))>=32.76 or not np.isfinite(vel).all():
            raise ArithmeticError('Positions or velocities outside storage range')
        source = s.be.to_numpy(s.source_id)
        extra = {}
        if mode=='probe':
            tags = np.r_[source,s.be.to_numpy(audit.drops.free['source_id'])] if audit else source
            extra['tracked'] = np.flatnonzero(tags & TRACKED).astype('i')
        np.savez(cache/f'stflip_{frame:06}.npz',positions_mm=np.rint(pos*1000).astype('i2'),
                 velocities=vel.astype('f2'),source=(source & 255).astype('u1'),**extra)
        ww.step(s.p.frame_dt)
        a,b,c,d = ww.get_render_particles()
        np.savez(cache/f'stflip_ww_{frame:06}.npz',pos=a+np.asarray(origin,'f'),vel=b,kind=c,life=d)
        meta['frame_end_baked'] = frame
        (cache/'stflip_meta.json').write_text(json.dumps(meta))
        print('Step',frame,len(pos),len(a),len(audit.drops.diameter) if audit else 0,stats.steps,
              stats.max_speed,round(time.monotonic()-start,2),flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('parent','bed_path','events','out'):
        parser.add_argument(name,type=Path)
    parser.add_argument('resolution',type=int)
    parser.add_argument('frames',type=int)
    parser.add_argument('mode',choices=('still','one','two','both','swimmer','barrel','probe'))
    parser.add_argument('--end-y',type=float,default=-18.)
    parser.add_argument('--stock',action='store_true',help='Use unmodified ST-FLIP for comparison')
    bake(**vars(parser.parse_args(sys.argv[sys.argv.index('--')+1:])))
