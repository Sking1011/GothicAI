"""Particle solver runs with the same measured Xardas inlets as the VOF cases."""
import argparse
import json
from pathlib import Path
import sys
import time

import numpy as np

sys.path.insert(0,str(Path(__file__).parent))
from cycles_inlets import LENGTH, CASES


def triangle_mesh(vertices, faces):
    from ffengine import TriangleMesh
    mesh = TriangleMesh()
    mesh.vertices.frombytes(np.ascontiguousarray(vertices,dtype='<f4').tobytes())
    mesh.triangles.frombytes(np.ascontiguousarray(faces,dtype='<i4').tobytes())
    return mesh


def box(lo, hi):
    verts = np.array([[x,y,z] for z in (0,1) for y in (0,1) for x in (0,1)])
    faces = [[0,2,3],[0,3,1],[4,5,7],[4,7,6],[0,1,5],[0,5,4],
             [2,6,7],[2,7,3],[0,4,6],[0,6,2],[1,3,7],[1,7,5]]
    return triangle_mesh(np.where(verts,hi,lo),faces)


def flip_engine(folder,shape,dx):
    sys.path.insert(0,str(folder.resolve()))
    import ffengine as ff
    sim = ff.FluidSimulation(*shape,dx)
    sim.max_thread_count = 2
    sim.enable_console_output = False
    sim.enable_surface_reconstruction = False
    sim.add_body_force(0,0,-9.81)
    sim.density = 1000.
    sim.surface_tension = .072
    sim.CFL_condition_number = 2
    sim.max_time_steps_per_frame = 24
    return ff,sim


def markers(sim):
    # FLIP Fluids 1.8.9 getMarkerParticleVelocityData reads POSITION.
    # Its range API reads VELOCITY and takes an exclusive end index.
    count = sim.get_num_marker_particles()
    p = np.frombuffer(sim.get_marker_particle_position_data(),'<f4').reshape(-1,3)
    v = np.frombuffer(sim.get_marker_particle_velocity_data_range(0,count),'<f4').reshape(-1,3)
    if len(p)!=len(v) or len(p)!=count or (count and np.array_equal(p,v)):
        raise ValueError('Incomplete particle output')
    return p,v


def flip_surface(s,h):
    """Decode the little-endian BOBJ buffer from the open FLIP engine."""
    data = s.get_surface_data()
    nv = int(np.frombuffer(data,'<i4',count=1)[0])
    nt = int(np.frombuffer(data,'<i4',count=1,offset=4+12*nv)[0])
    if not nv or not nt or len(data)!=8+12*(nv+nt):
        raise ValueError('Missing or truncated BOBJ')
    x,y,z = np.frombuffer(data,'<f4',count=3*nv,offset=4).reshape(-1,3).T
    faces = np.frombuffer(data,'<i4',offset=8+12*nv).reshape(-1,3)
    if faces.min()<0 or faces.max()>=nv:
        raise ValueError('Invalid BOBJ triangles')
    verts = np.c_[h-z,x,LENGTH-y]
    keep = ((verts>0)&(verts<LENGTH)).all(1)
    return verts,faces[keep[faces].all(1)]


def run(method,case,feed,out,n,substeps,library,limit,scale,barrel,native):
    start = time.monotonic()
    out.mkdir()
    dx = LENGTH/n
    h = LENGTH+.6
    shape = n,n,n+round(1.8/dx)
    bands = np.fromfile(feed/(case+'.bin'),'<f8').reshape(-1,8,5)
    if not .5<=scale<=2 or (case!='impact' and barrel):
        raise ValueError('Check aperture scale and selected scene')
    if native and method!='flip':
        raise ValueError('BOBJ reconstruction needs the FLIP Fluids engine')
    mid = bands[:,:,:2].mean(2,keepdims=True)
    bands[:,:,:2] = mid+(bands[:,:,:2]-mid)*scale
    level = h-2.7
    cx,cy,z,_ = CASES[case]
    origin = np.array([cx-2.4,cy-2.4,z-h])
    if barrel:
        import bpy
        from mathutils import Vector
        from cycles_contact import add_obstacle, motion
        pivot = Vector(json.loads(Path('site/site.json').read_text())['origin_blender_m'])
        obj = add_obstacle('barrel',motion(barrel),pivot,start=25)
    dt = 1/(30*substeps)
    audit = None
    if method=='flip':
        ff,s = flip_engine(library,shape,dx)
        if native:
            s.enable_surface_reconstruction = True
            s.surface_subdivision_level = 2
            s.set_mesh_output_format_as_bobj()
        if case=='impact':
            pool = ff.MeshObject(*shape,dx)
            pool.update_mesh_static(box([0,0,.6],[LENGTH,LENGTH,level]))
            s.add_mesh_fluid(pool)
            spill = []
            for lo,hi in [([0,0,level],[.75,LENGTH,level+1.2]),
                          ([LENGTH-.75,0,level],[LENGTH,LENGTH,level+1.2])]:
                outlet = ff.MeshFluidSource(*shape,dx)
                outlet.update_mesh_static(box(lo,hi))
                outlet.outflow = True
                outlet.enable_gradual_outflow = False
                if outlet.inflow or not outlet.fluid_outflow or outlet.enable_gradual_outflow:
                    raise ValueError('Inactive pool outlet')
                s.add_mesh_fluid_source(outlet)
                spill.append(outlet)
        else:
            s.fluid_boundary_collisions = [True,True,True,True,False,True]
            s.fluid_open_boundary_width = round(.6/dx)
        if barrel:
            from cycles_flip_fluids import moving_mesh
            obstacle = ff.MeshObject(*shape,dx)
            s.add_mesh_obstacle(obstacle)
        bank = [ff.MeshFluidSource(*shape,dx) for _ in range(8)]
        s.initialize()
    else:
        from bl_ext.user_default.st_flip.stflip import STFLIPSolver, Params
        stock = method=='stock'
        s = STFLIPSolver(Params(resolution=shape,dx=dx,frame_dt=dt,cfl_target=2.,
                          transfer='apic',st_enabled=stock,jitter_strength=float(stock),
                          pcg_tol=.0005,surface_tension=.072),backend='cuda')
        xx,yy,zz = [(axis+.5)*dx for axis in np.indices(shape)]
        if case=='impact':
            s.set_solid_sdf((zz-.6).astype('f'))
            s.add_liquid_mask((zz<level)&(zz>.6))
            s.add_outflow(((xx<.75)|(xx>LENGTH-.75))&(zz>level)&(zz<level+1.2))
        else:
            s.add_outflow(zz<.6)
        if barrel:
            from bl_ext.user_default.st_flip.addon import voxelize,operators
        if not stock:
            from cycles_exchange import Budget
            audit = Budget(s,origin)
    for frame,plane in enumerate(bands[:limit],1):
        if barrel:
            if method=='flip':
                meshes = []
                for t in (frame-1,frame,frame+1):
                    bpy.context.scene.frame_set(t)
                    meshes.append(moving_mesh(obj,origin))
                obstacle.update_mesh_animated(*meshes)
            else:
                bpy.context.scene.frame_set(frame)
                deps = bpy.context.evaluated_depsgraph_get()
                sdf = voxelize.sdf_from_objects([obj],deps,origin,dx,shape)
                speed = None
                if frame>1:
                    speed = voxelize.solid_velocity_from_objects(
                        [obj],previous,deps,origin,dx,shape,1/30,prev_vertices=verts)
                previous,verts = operators._capture_obstacle_state([obj],deps)
                s.set_solid_sdf(np.minimum(sdf,zz-.6).astype('f'),solid_vel=speed)
        if method!='flip':
            s._inflows.clear()
            s._next_source = 1
        for j,(a,b,down,right,front) in enumerate(plane):
            l = 1.2+j*.3
            velocity = (right,-front,-down)
            if method=='flip':
                source = bank[j]
                source.enable = b>a
                if b<=a:
                    b=a+.001
                # Only animated sources invalidate FLIP Fluids' cached SDF.
                # Hold each measured aperture for one sampling interval.
                mesh = box([l,LENGTH-b,h],[l+.3,LENGTH-a,h+.6])
                source.update_mesh_animated(mesh,mesh,mesh)
                source.enable_append_object_velocity = False
                source.set_velocity(*velocity)
                if frame==1:
                    s.add_mesh_fluid_source(source)
            else:
                mask = (xx>=l)&(xx<l+.3)&(yy>=LENGTH-b)&(yy<LENGTH-a)&(zz>=h)&(zz<h+.6)
                if mask.any():
                    s.add_inflow(mask,velocity)
        for _ in range(substeps):
            if method=='flip':
                s.update(dt)
            else:
                s.step_frame()
        if method=='flip':
            p,v = markers(s)
            if native and frame>=25:
                vertices,faces = flip_surface(s,h)
                np.savez(out/f'surface-{frame:03}.npz',vertices=vertices,faces=faces)
        else:
            p,v = s.be.to_numpy(s.pos),s.be.to_numpy(s.vel)
            if audit:
                audit.save(out,frame)
        if not np.isfinite(v).all() or not len(p):
            raise ValueError(f'No valid liquid at frame {frame}')
        keep = (p[:,2]>.6)&(p[:,2]<h)
        x,y,z = p[keep].T
        u,w,t = v[keep].T
        np.savez(out/f'points-{frame:03}.npz',p=np.c_[h-z,x,LENGTH-y],v=np.c_[-t,u,-w],dx=dx)
        print(frame,len(p),round(time.monotonic()-start,3),flush=True)
    (out/'run.json').write_text(json.dumps(dict(method=method,case=case,n=n,substeps=substeps,
        seconds=time.monotonic()-start,frames=frame,dx=dx,scale=scale,barrel=bool(barrel),
        aperture='per-frame',native=native)))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('method',choices=('flip','stock','apic'))
    parser.add_argument('case',choices=CASES)
    parser.add_argument('feed',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('n',type=int,choices=(16,32))
    parser.add_argument('substeps',type=int)
    parser.add_argument('--library',type=Path)
    parser.add_argument('--limit',type=int,default=174)
    parser.add_argument('--scale',type=float,default=1.)
    parser.add_argument('--barrel',type=Path)
    parser.add_argument('--native',action='store_true')
    run(**vars(parser.parse_args(sys.argv[sys.argv.index('--')+1:])))
