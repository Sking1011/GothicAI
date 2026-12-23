"""Blender Cycles reference plates. Run from the isolated reference directory."""
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).parent))
from cycles_contact import AXES
from stflip_cycles_render import _configure_cycles_optix
from stflip_run_blender import clear_scene, import_obj

SHOTS = {
    'wide': (31450,4500,-21600,30850,5100,-23650),
    'side': (30050,4550,-22850,30900,4700,-23550),
    'crest': (31250,5750,-22250,30850,5950,-23650),
    'impact': (31200,4220,-22550,30850,4120,-23350),
    'inside': (30693,5239,-23275,30693,5150,-22600),
    'behind': (30820,4760,-23980,30700,5300,-22300),
}
ORIGIN = Vector(json.loads(Path('site/site.json').read_text())['origin_blender_m'])


def local(p):
    return AXES @ Vector(p)*.01 - ORIGIN


def geometry(name, v, tri, quad, material):
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(v))
    mesh.vertices.foreach_set('co',np.ascontiguousarray(v,'f').ravel())
    indices = np.concatenate((tri.ravel(),quad.ravel())).astype('i')
    mesh.loops.add(len(indices))
    mesh.loops.foreach_set('vertex_index',indices)
    mesh.polygons.add(len(tri)+len(quad))
    starts = np.r_[np.arange(len(tri))*3,len(tri)*3+np.arange(len(quad))*4].astype('i')
    mesh.polygons.foreach_set('loop_start',starts)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(starts),bool))
    mesh.update()
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def attribute(mesh,name,values):
    a = mesh.attributes.new(name=name,type='FLOAT',domain='POINT')
    a.data.foreach_set('value',np.ascontiguousarray(values,'f'))


def material(name,rgb,rough=.6):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*rgb,1)
    shader.inputs['Roughness'].default_value = rough
    return mat


def node(mat,kind,**inputs):
    n = mat.node_tree.nodes.new('ShaderNode'+kind)
    for k,val in inputs.items():
        plug(n.inputs[k.replace('_',' ')],val)
    return n


def plug(socket,value):
    if isinstance(value,bpy.types.NodeSocket):
        socket.id_data.links.new(value,socket)
    else:
        socket.default_value = value


def math_node(mat,op,a,b):
    n = node(mat,'Math')
    n.operation = op
    plug(n.inputs[0],a)
    plug(n.inputs[1],b)
    return n.outputs[0]


def data_node(m,key):
    n = node(m,'Attribute')
    n.attribute_name = key
    return n.outputs['Fac']


def water_material():
    m = material('Water',(.92,.983,.998),.085)
    glass = m.node_tree.nodes.get('Principled BSDF')
    glass.inputs['Transmission Weight'].default_value = 1
    glass.inputs['IOR'].default_value = 1.333
    foam = node(m,'BsdfDiffuse',Color=(.74,.82,.84,1),Roughness=.36)
    mix = node(m,'MixShader')
    plug(mix.inputs[0],data_node(m,'aeration'))
    plug(mix.inputs[1],glass.outputs[0])
    plug(mix.inputs[2],foam.outputs[0])
    out = m.node_tree.nodes.get('Material Output')
    plug(out.inputs['Surface'],mix.outputs[0])
    return m


def sample_density(points,v):
    # A fixed world-space grid keeps the whitewater filter independent of the camera.
    q = np.array([14,18,6])
    dims = (145,146,153)
    def grid(p):
        return tuple(np.clip(((p+q)*4).astype('i'),0,np.array(dims)-1).T)
    h = np.zeros(dims,'f')
    np.add.at(h,grid(points),1.)
    for axis in range(3):
        h = (np.roll(h,1,axis)+2*h+np.roll(h,-1,axis))*.25
    return h[grid(v)]


def liquid(path,cache,frame,stage,mat):
    with np.load(path/f'{frame:06}.npz') as raw:
        v,tri,quad = raw['v'],raw['tri'],raw['quad']
    obj = geometry('Surface',v,tri,quad,mat)
    with np.load(cache/f'stflip_ww_{frame:06}.npz') as raw:
        keep = raw['life']>0
        p,k,s = raw['pos'][keep],raw['kind'][keep],raw['vel'][keep]
    amount = np.zeros(len(v),'f')
    if stage!='clear':
        amount += .52*(1-np.exp(-sample_density(p[k==1],v)*.56))
    if stage not in ('clear','bubble'):
        amount += .6*(1-np.exp(-sample_density(p[k==0],v)*.87))
    if stage=='gradient':
        amount = .62*amount+.38*np.clip((-v[:,1]-np.percentile(-v[:,1],25))/np.ptp(v[:,1]),0,1)
    attribute(obj.data,'aeration',amount.clip(0,.95))
    return obj,p,k,s


def setup(width,samples,night=False):
    clear_scene()
    scene = bpy.context.scene
    _configure_cycles_optix(samples,width,width*3//4)
    scene.cycles.use_auto_tile = False
    scene.render.film_transparent = False
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.compression = 12
    scene.render.use_persistent_data = True
    scene.render.fps = 30
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.world = bpy.data.worlds.new('Gorge')
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (.41,.59,.84,1)
    bg.inputs[1].default_value = .95 if not night else .052
    bpy.ops.object.light_add(type='SUN', location=(10,-6,32))
    sun = bpy.context.object
    sun.data.energy = 4.1 if not night else .32
    sun.data.angle = .055
    sun.data.color = (1,.87,.7) if not night else (.32,.56,1.)
    sun.rotation_euler = Vector((-6,3,-8)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add()
    cam = scene.camera = bpy.context.object
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.lens = cam.data.sensor_height/(2*math.tan(math.radians(67.5)*.5))
    cam.data.clip_start = .016
    cliff = import_obj(Path('site/collider_rock.obj'),'Site')
    cliff.data.materials.append(material('Stone',(.112,.107,.081)))
    return scene


def point(camera,eye,target):
    camera.location = eye
    camera.rotation_euler = (target-eye).to_track_quat('-Z','Y').to_euler()


def render(scene,path):
    scene.render.filepath = str(path.resolve())
    start = time.monotonic()
    bpy.ops.render.render(write_still=True)
    if not path.is_file():
        raise RuntimeError(f'Missing render {path}')
    print(f'Frame {path} {time.monotonic()-start:.3f}s',flush=True)


def particles(name, p, velocity, radius, mat, shutter):
    # Approximate the shutter footprint in world space, including side splash.
    offsets = np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],'f')
    faces = np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),
                      (2,0,5),(1,2,5),(3,1,5),(0,3,5)],'i')
    v = p[:,None,:]+offsets[None,:,:]*radius[:,None,None]
    stretch = np.where(velocity[:,2,None]<0,-velocity,velocity)*shutter
    v[:,4,:] += stretch
    v[:,5,:] -= stretch
    f = faces[None,:,:]+np.arange(len(v),dtype='i')[:,None,None]*6
    return geometry(name,v.reshape(-1,3),f.reshape(-1,3),np.empty(0,'i'),mat)


def close_bubbles(points,radius,mat):
    # A round silhouette matters only in the foreground on the underwater pass.
    import bmesh
    sphere = bmesh.new()
    bmesh.ops.create_icosphere(sphere,subdivisions=2,radius=1.)
    sphere.verts.index_update()
    offsets = np.array([v.co[:] for v in sphere.verts],'f')
    faces = np.array([[v.index for v in f.verts] for f in sphere.faces],'i')
    sphere.free()
    v = points[:,None,:]+offsets[None,:,:]*radius[:,None,None]
    f = faces[None,:,:]+np.arange(len(v),dtype='i')[:,None,None]*len(offsets)
    return geometry('Nearby bubbles',v.reshape(-1,3),f.reshape(-1,3),np.empty(0,'i'),mat)


def diagnostic(output,shots,stages,first,count,width,samples):
    unknown = set(stages)-{'clear','bubble','foam','gradient','spray'}
    if unknown:
        raise ValueError(f'Unsupported diagnostic layers: {sorted(unknown)}')
    output.mkdir(exist_ok=True,parents=True)
    scene = setup(width,samples)
    mat = water_material()
    white = material('Spray',(.68,.77,.78))
    for frame in range(first,first+count):
        for stage in stages:
            obj,p,k,v = liquid(Path('bulk/surface'),Path('../structure/long128/cache'),frame,stage,mat)
            if stage=='spray':
                spray = particles('Spray',p[k==2],v[k==2],np.full(np.sum(k==2),.012),white,.004)
            for shot in shots:
                at = SHOTS[shot]
                point(scene.camera,local(at[:3]),local(at[3:]))
                render(scene,output/f'{shot}-{stage}-{frame:04}.png')
            bpy.data.meshes.remove(obj.data)
            if stage=='spray':
                bpy.data.meshes.remove(spray.data)


if __name__ == '__main__':
    dest,shots,stages,*args = sys.argv[sys.argv.index('--')+1:]
    diagnostic(Path(dest),shots.split(','),stages.split(','),*map(int,args))
