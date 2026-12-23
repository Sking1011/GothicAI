"""Render matched Xardas windows in Cycles, excluding inlet and outlet caps."""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from scipy import ndimage

sys.path.insert(0,str(Path(__file__).parent))
from cycles_reference import attribute, geometry, material, point, render, setup, water_material
from cycles_inlets import CASES, LENGTH
from xardas_measure import samples, raster
from bl_ext.user_default.st_flip.addon.mesher import density_field_to_polygons


def surface(p,m,h,velocity=None):
    n = 64
    dx = LENGTH/n
    grid = raster(p,m,h,n)
    # Use one physical filter width for every method. All measurements
    # are performed on the original samples before this visual filter.
    grid = ndimage.gaussian_filter(np.pad(grid,3,mode='edge'),1.55)
    if velocity is not None:
        from cycles_surface import retract
        # Retract expects Z up. Rotate both positions and velocities and
        # reverse the field transform before reconstructing the surface.
        local = grid.transpose(1,2,0)[:,::-1,::-1].copy()
        x,y,z = p.T
        u,v,w = velocity.T
        moved = retract(local,np.full(3,-2.5*dx),dx,np.c_[y,LENGTH-z,LENGTH-x],
                        np.c_[v,-w,-u])
        print('Transferred density m3',moved,flush=True)
        grid = local[:,::-1,::-1].transpose(2,0,1).copy()
    v,t,q = density_field_to_polygons(grid,[-2.5*dx]*3,dx,.4)
    if not len(v):
        raise ValueError('No connected liquid at the common isovalue')
    inside = ((v>0)&(v<LENGTH)).all(1)
    return v,t[inside[t].all(1)],q[inside[q].all(1)]


def aeration(p,v,m,verts):
    """Optical proxy from local velocity variance, never a new water source."""
    def field(weight):
        cells = np.histogramdd(p,16,range=[(0,LENGTH)]*3,weights=weight)[0]
        return ndimage.gaussian_filter(cells,.9)
    mass = field(m)
    total = np.maximum(mass,1.e-7)
    variance = sum(field(m*u*u)/total-(field(m*u)/total)**2 for u in v.T)
    amount = np.clip(np.sqrt(variance.clip(0))*.17-.05,0,.92)
    return ndimage.map_coordinates(amount,(verts/.3-.5).T,order=1,mode='nearest')


def film(path,case,out,stage,first,last):
    cx,cy,z,_ = CASES[case]
    scene = setup(640,4)
    scene.cycles.max_bounces = 5
    scene.cycles.transmission_bounces = 5
    target = Vector((cx,cy,z-2.4))
    if case!='impact':
        eye = target+Vector((1.6,-4.25,.25))
    else:
        eye = target+Vector((1.2,-2.25,1.3))
    caustic = None
    if stage=='detail':
        from cycles_gorge import surface as stone
        bpy.data.objects['Site'].data.materials[0] = stone('Wet gneiss',[
            (.26,(.009,.013,.013)),(.47,(.048,.055,.05)),
            (.6,(.117,.12,.099)),(.8,(.26,.24,.187))],1.3,.16,.29)
        if case=='impact':
            from cycles_final import depths
            caustic = depths()
    mat = water_material() if stage in ('lit','detail') else material('Shape',(.18,.48,.59),.34)
    if (path/'run.json').exists() and json.loads((path/'run.json').read_text()).get('barrel'):
        from cycles_contact import add_obstacle, motion
        pivot = Vector(json.loads(Path('site/site.json').read_text())['origin_blender_m'])
        obj = add_obstacle('barrel',motion(Path('events.jsonl')),pivot,start=25)
        obj.hide_render = False
        obj.data.materials.append(material('Barrel',(.19,.084,.03)))
        scene.render.use_persistent_data = False
    folder = out/path.name/stage
    folder.mkdir(exist_ok=True,parents=True)
    job = dict(path=str(path.resolve()),case=case,stage=stage)
    record = folder/'source.json'
    if record.exists() and json.loads(record.read_text())!=job:
        raise ValueError('Different input in the render folder')
    record.write_text(json.dumps(job))
    for frame in range(first,last+1):
        output = folder/f'{frame-25:04}.png'
        if output.exists():
            continue
        scene.frame_set(frame)
        if caustic is not None:
            caustic.default_value = (.01*frame,0,.01*frame)
        p,v,w,h = samples(path,frame)
        if not np.isfinite(v).all() or w.sum()<.1 or np.linalg.norm(v[w>1.e-7],axis=1).max()>100:
            raise ValueError(f'Invalid liquid at {frame}')
        if stage=='hybrid' and (case!='sheet' or h is not None):
            raise ValueError('Rim transfer requires a particle sheet')
        if stage=='native':
            with np.load(path/f'surface-{frame:03}.npz') as raw:
                verts,t = raw['vertices'],raw['faces']
            q = np.empty((0,4),'i')
        else:
            verts,t,q = surface(p,w,h,v if stage=='hybrid' else None)
        x,y,d = verts.T
        world = np.c_[cx+y-2.4,cy+2.4-d,z-x]
        obj = geometry('Water',world,t,q,mat)
        if stage=='lit':
            attribute(obj.data,'aeration',np.zeros(len(world)))
        elif stage=='detail':
            attribute(obj.data,'aeration',aeration(p,v,w,verts))
        if case=='impact' and stage=='bank':
            # Keep the camera outside the opaque volume throughout the take.
            eye = Vector((cx+1.9,cy-4.1,z+.8))
            target.z = 1.15
        elif case=='impact':
            # Enter the water continuously over five seconds.
            a = (frame-25)/149
            eye.z = 1.65-3.1*(a*a*(3-2*a))
            target.z = .3+.45*a
        point(scene.camera,eye,target)
        render(scene,output)
        mesh = obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(mesh)


if __name__=='__main__':
    source,case,out,stage,first,last = sys.argv[sys.argv.index('--')+1:]
    if stage not in ('shape','lit','hybrid','native','detail','bank'):
        raise ValueError(stage)
    film(Path(source),case,Path(out),stage,int(first),int(last))
