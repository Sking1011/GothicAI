"""Bake the common Xardas domain with a source build of FLIP Fluids 1.8.9."""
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
from cycles_contact import add_obstacle, motion, suspended_barrel
from cycles_plunge import CONTACT, static_geometry
from cycles_windows import flip_engine, triangle_mesh, markers
from bl_ext.user_default.st_flip.addon.mesher import density_field_to_polygons


def solid(mask,dx):
    # A halo closes the triangulated solid even where it meets the domain wall.
    v,t,q = density_field_to_polygons(np.pad(mask.astype('f'),1),[-dx/2]*3,dx)
    faces = np.vstack([t.reshape(-1,3),q.reshape(-1,4)[:,[0,1,2]],q.reshape(-1,4)[:,[0,2,3]]])
    return triangle_mesh(v,faces)


def moving_mesh(obj,origin):
    obj = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    obj.data.calc_loop_triangles()
    vertices = np.array([obj.matrix_world @ v.co for v in obj.data.vertices])
    return triangle_mesh(vertices-origin,[list(f.vertices) for f in obj.data.loop_triangles])


def bake(parent,bed_path,events,out,library,mode,frames,resolution,resume):
    started = time.monotonic()
    out.mkdir(exist_ok=resume)
    cache = out/'cache'
    cache.mkdir(exist_ok=resume)
    bed = dict(np.load(bed_path))
    if not resume:
        np.savez(out/'bed.npz',**bed)
    cfg = json.loads((parent/'run_meta.json').read_text())
    bpy.ops.wm.open_mainfile(filepath=str((parent/'xardas_waterfall_stflip.blend').resolve()),
                             load_ui=False)
    scene = bpy.context.scene
    dx = 32.3/resolution
    # FLIP Fluids puts its collision box 1.5 cells inside the domain.
    # Reserve two cells there so the one-cell open boundary lies half a
    # cell inside the original banks, clear of the collision box.
    shape = (round(17.2/dx)+4,round(21/dx)+2,resolution)
    origin = np.array([-10.6-2*dx,-18.-2*dx,-round(5.85/dx)*dx])
    ff,s = flip_engine(library,shape,dx)
    # Avoid rebuilding the entire cliff and lake floor on every moving
    # obstacle substep. The animated collider is still voxelized each time.
    s.enable_static_solid_levelset_precomputation = True
    s.enable_diffuse_material_output = True
    s.enable_diffuse_particle_emission = True
    # Set finite bounds as in the add-on. The bare engine starts with a
    # box from -inf of width inf, whose upper bound is NaN.
    s.diffuse_emitter_generation_bounds = ff.AABB(0,0,0,*(n*dx for n in shape))
    s.max_num_diffuse_particles = 80000
    s.fluid_boundary_collisions = [False,False,False,True,True,True]
    s.fluid_open_boundary_width = 1
    static = static_geometry(scene.objects['Cliff_Collider'],bpy.context.evaluated_depsgraph_get(),
                             (shape,dx,origin),bed)
    bank = ff.MeshObject(*shape,dx)
    bank.update_mesh_static(solid(static<=0,dx))
    s.add_mesh_obstacle(bank)
    x,y,z = np.ogrid[tuple(slice(n) for n in shape)]
    Y,Z = origin[1]+(y+.5)*dx,origin[2]+(z+.5)*dx
    drain = (x<3)|(x>=shape[0]-3)|(y<3)
    pool = ff.MeshObject(*shape,dx)
    pool.update_mesh_static(solid((Z<0)&(Y<-2.)&(static>0)&~drain,dx))
    if not resume:
        s.add_mesh_fluid(pool)
    sources = []
    for entry in cfg['inflows']:
        obj = scene.objects[entry['name']]
        bounds = np.array([obj.matrix_world @ Vector(v) for v in obj.bound_box])-origin
        src = ff.MeshFluidSource(*shape,dx)
        src.update_mesh_static(moving_mesh(obj,origin))
        src.set_velocity(*obj.stflip.inflow_velocity)
        src.substep_emissions = 2
        sources.append(src)
        s.add_mesh_fluid_source(src)
        print(obj.name,bounds.min(0),bounds.max(0),list(obj.stflip.inflow_velocity),flush=True)
    moving = None
    if mode!='both':
        pivot = Vector(json.loads(Path('site/site.json').read_text())['origin_blender_m'])
        trace = motion(events)
        if mode=='probe':
            trace = suspended_barrel(trace,pivot,(1.45,-6.5))
            with (out/'probe.jsonl').open('w') as stream:
                for row in [trace[0],*trace[1]]:
                    print(json.dumps(row),file=stream)
        obj = add_obstacle('swimmer' if mode=='swimmer' else 'barrel',trace,pivot,start=CONTACT)
        moving = ff.MeshObject(*shape,dx)
        moving.enable = False
        s.add_mesh_obstacle(moving)
    meta = dict(cache_owner_id=uuid.uuid4().hex,dx=dx,dims=shape,origin=origin.tolist(),
                sources=cfg['inflows'],outlet='open-x-xy-1',
                mode=mode,contact=CONTACT,solver='flip-fluids',parcels=False,
                settings=dict(fps=30,particles_per_cell=8))
    first = 1
    if resume:
        old = json.loads((cache/'stflip_meta.json').read_text())
        for key in ('dx','origin','mode','sources','outlet','solver','settings'):
            if old[key]!=meta[key]:
                raise ValueError(f'Cannot resume with different {key}')
        meta = old
        first = meta['frame_end_baked']+1
        with np.load(out/'restart.npz') as data:
            if data['frame']!=first-1 or str(data['owner'])!=meta['cache_owner_id'] or first>frames:
                raise ValueError('Checkpoint does not match cache')
            s.load_marker_particle_data(len(data['p']),data['p'].tobytes(),data['v'].tobytes())
            if len(data['life']):
                s.load_diffuse_particle_data(len(data['life']),*(data[k].tobytes()
                    for k in ('spray','velocity','life','kind','ids')))
        s.set_current_frame(first-1)
        meta.setdefault('restarts',[]).append(first)
    s.initialize()
    for frame in range(first,frames+1):
        if moving and frame>=75:
            moving.enable = True
            span = []
            for t in (frame-1,frame,frame+1):
                scene.frame_set(t)
                span.append(moving_mesh(obj,origin))
            moving.update_mesh_animated(*span)
        s.update(1/30)
        pos,vel = markers(s)
        if not len(pos) or not np.isfinite(vel).all() or not np.isfinite(pos).all():
            raise ArithmeticError(f'Invalid liquid at {frame}')
        if np.max(np.sum(vel*vel,axis=1))>100**2:
            raise ArithmeticError(f'Unstable speed in {out} at {frame}')
        np.savez(cache/f'stflip_{frame:06}.npz',positions_mm=np.rint((pos+origin)*1000).astype('i2'),
                 velocities=vel.astype('f2'))
        p = np.frombuffer(s.get_diffuse_particle_position_data(),'f').reshape(-1,3)
        v = np.frombuffer(s.get_diffuse_particle_velocity_data(),'f').reshape(-1,3)
        kind = np.frombuffer(s.get_diffuse_particle_type_data(),'u1')
        life = np.frombuffer(s.get_diffuse_particle_lifetime_data(),'f')
        if not len(p)==len(v)==len(kind)==len(life) or (kind>3).any():
            raise ValueError('Incomplete whitewater cache')
        if frame==frames:
            ids = np.frombuffer(s.get_diffuse_particle_id_data(),'u1')
            if len(ids)!=len(p):
                raise ValueError('Incomplete whitewater identifiers')
            np.savez(out/'restart.npz',owner=meta['cache_owner_id'],frame=frame,p=pos,v=vel,
                     spray=p,velocity=v,life=life,kind=kind,ids=ids)
        np.savez(cache/f'stflip_ww_{frame:06}.npz',pos=p+origin.astype('f'),vel=v,
                 kind=np.array([1,0,2,3],'u1')[kind],life=life)
        meta['frame_end_baked'] = frame
        (cache/'stflip_meta.json').write_text(json.dumps(meta))
        stats = s.get_frame_stats_data()
        print('Step',frame,len(pos),len(p),float(np.abs(vel).max()),
              round(time.monotonic()-started,2),'substeps',stats.substeps,
              'pressure',stats.pressure_solver_iterations,stats.pressure_solver_error,
              stats.pressure_solver_success,flush=True)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    for name in ('parent','bed_path','events','out','library'):
        parser.add_argument(name,type=Path)
    parser.add_argument('mode',choices=('both','swimmer','barrel','probe'))
    parser.add_argument('frames',type=int)
    parser.add_argument('resolution',type=int)
    parser.add_argument('--resume',action='store_true')
    bake(**vars(parser.parse_args(sys.argv[sys.argv.index('--')+1:])))
