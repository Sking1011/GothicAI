"""Film the Xardas falls from local caches. Distances in metres, time in seconds."""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).parent))
from cycles_reference import (ORIGIN, attribute, close_bubbles, geometry, material, math_node, node,
                              particles, plug, point, render, sample_density, setup, water_material)
from cycles_gorge import gorge, noise, surface
from cycles_contact import START, motion, convert, pose
from cycles_cast import swimmer, cask, wardrobe

# Time in normalized shot coordinates, followed by eye and target.
SHOTS = {
    'wide': (240,65,[(0, -8,-28,4, -2,-4,9.7), (1, -5,-27,4.7, -2,-4,9.7)]),
    'side': (90,64,[(0, 9,-10,8, -2,-4,11), (1, 8,-7,9, -2,-4,11)]),
    'crest': (90,51,[(0, 4.4,-5.4,26.8, 1.4,-.4,23.4), (1, 3.7,-5,26.4, 1.4,-.4,23.4)]),
    'macro': (90,43,[(0, -1,-9,16, 1,-4,16), (1, -.4,-9,14, 1,-4,14)]),
    'behind': (90,68,[(0, -2,-1.7,10, -1,-9,8), (1, -.6,-1.9,10, -1,-9,8)]),
    'through': (135,74,[(0, 1.53,-10,12.6, 1.5,-1,12), (.55, 1.53,-3.3,12.6, .3,0,12),
                         (.74, 1.53,-2.05,12.6, -2,-2.8,11), (1, .2,-2,12.6, .8,-9,11)]),
    'impact': (90,52,[(0, 6,-14,2, 1,-7,.6), (1, 4,-13,1.4, 1,-7,.6)]),
    'dive': (240,76,[(0, -5,-9,12.6, -5,-2,10), (.18, -5,-2.9,12, -3,-2,7),
                      (.28, -4,-2.4,8, -4,-7,.4), (.48, -3,-11,1.3, -6,-8,0),
                      (.57, -3,-13.38,-1.08, -6,-8,-2.4), (.66, -4,-12.7,-1.45, -5,-9,-2.8),
                      (.78, -4,-12,-1.08, -5,-8,3), (.86, -4,-13,-.65, -5,-8,5),
                      (1, -4,-15,2.1, -4,-6,6)]),
    'night': (90,65,[(0, -8,-28,4, -2,-4,9.7), (1, -7,-28,4, -2,-4,9.7)]),
    'swimmer': (150,56,[(0,-1.5,-6,1.2,-4.8,-4,0),(1,-3,-14,1.3,-6,-12,0)]),
    'barrel': (150,60,[(0,5,-12,3,1,-6,3),(.22,5,-12,1,1,-7,0),(1,5,-16,1,1,-13,0)]),
}


def track(camera, shot, index):
    count,fov,keys = SHOTS[shot]
    u = index/(count-1)
    j = next(i for i in range(1,len(keys)) if u<=keys[i][0])
    a,b,c,d = [np.array(keys[i][1:]) for i in (max(0,j-2),j-1,j,min(j+1,len(keys)-1))]
    t = (u-keys[j-1][0])/(keys[j][0]-keys[j-1][0])
    xyz = b+t*.5*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*(b-c)+d-a)))
    camera.data.lens = camera.data.sensor_height/(2*math.tan(math.radians(fov)*.5))
    point(camera,Vector(xyz[:3]),Vector(xyz[3:]))


def pool_materials():
    lake = water_material()
    shader = lake.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value = .044
    p = node(lake,'NewGeometry').outputs['Position']
    ripples = noise(lake,p,3.8,4)
    bump = node(lake,'Bump',Height=ripples,Distance=.027,Strength=.32)
    plug(shader.inputs['Normal'],bump.outputs[0])
    water = water_material()
    shader = water.node_tree.nodes.get('Principled BSDF')
    pos = node(water,'NewGeometry').outputs['Position']
    uv = node(water,'VectorMath')
    uv.operation = 'MULTIPLY'
    plug(uv.inputs[0],pos)
    plug(uv.inputs[1],(1.,1.,.24))
    turb = noise(water,uv.outputs[0],9,4,.48)
    bump = node(water,'Bump',Height=turb,Distance=.048,Strength=.55)
    plug(shader.inputs['Normal'],bump.outputs[0])
    return water,lake,material('Entrained air',(.66,.775,.82),.22),material('Droplets',(.74,.82,.83),.23)


def depths(dynamic=False,bed=None):
    vol = material('Deep water',(.1,.2,.3))
    if not dynamic:
        bpy.ops.mesh.primitive_cube_add(size=2,location=(0,-12,-4.04))
        body = bpy.context.object
        body.scale = (48,48,4)
        body.data.materials.append(vol)
    out = vol.node_tree.nodes.get('Material Output')
    vol.node_tree.links.remove(out.inputs['Surface'].links[0])
    a = node(vol,'VolumeAbsorption',Color=(.14,.68,.77,1),Density=.35)
    s = node(vol,'VolumeScatter',Color=(.37,.74,.72,1),Density=.095,Anisotropy=.32)
    mix = node(vol,'AddShader')
    plug(mix.inputs[0],a.outputs[0])
    plug(mix.inputs[1],s.outputs[0])
    plug(out.inputs['Volume'],mix.outputs[0])
    mat = surface('Gravel',[(.26,(.04,.034,.02)),(.5,(.19,.155,.091)),(.73,(.31,.28,.18))],2,.06,.65)
    pos = node(mat,'NewGeometry').outputs['Position']
    shift = node(mat,'VectorMath')
    shift.operation = 'ADD'
    plug(shift.inputs[0],pos)
    offset = node(mat,'TexNoise',Vector=shift.outputs[0],Scale=1.3,Detail=2.,Distortion=.54)
    bent = node(mat,'VectorMath')
    bent.operation = 'ADD'
    plug(bent.inputs[0],shift.outputs[0])
    plug(bent.inputs[1],offset.outputs['Color'])
    tex = node(mat,'TexVoronoi',Vector=bent.outputs[0],Scale=2.3)
    tex.feature = 'DISTANCE_TO_EDGE'
    line = math_node(mat,'MAXIMUM',0,math_node(mat,'SUBTRACT',.068,tex.outputs[0]))
    sh = mat.node_tree.nodes.get('Principled BSDF')
    sh.inputs['Emission Color'].default_value = (.61,.93,.74,1)
    plug(sh.inputs['Emission Strength'],math_node(mat,'MULTIPLY',line,5.))
    if bed is not None:
        from cycles_basin import bed_mesh
        with np.load(bed) as data:
            bed_mesh(data,mat)
    else:
        bpy.ops.mesh.primitive_plane_add(size=96,location=(0,-12,-4.7))
        bpy.context.object.data.materials.append(mat)
        bpy.ops.mesh.primitive_plane_add(size=2,location=(-5,-11,-3.77))
        floor = bpy.context.object
        floor.scale = (5,8,1)
        floor.data.materials.append(mat)
    bpy.ops.object.light_add(type='AREA',location=(-3.6,-10,-.32))
    light = bpy.context.object
    light.data.shape = 'DISK'
    light.data.size = 7
    light.data.energy = 236
    light.data.color = (.39,.92,.89)
    if dynamic:
        return shift.inputs[1],vol
    # Smooth low mist confined to the two impact zones.
    fog = material('Drift',(.68,.76,.8))
    output = fog.node_tree.nodes.get('Material Output')
    fog.node_tree.links.remove(output.inputs['Surface'].links[0])
    coords = node(fog,'TexCoord').outputs['Generated']
    distance = node(fog,'VectorMath')
    distance.operation = 'DISTANCE'
    plug(distance.inputs[0],coords)
    plug(distance.inputs[1],(.5,.5,.5))
    falloff = math_node(fog,'MAXIMUM',0,math_node(fog,'SUBTRACT',.5,distance.outputs['Value']))
    density = math_node(fog,'MULTIPLY',falloff,.33)
    scatter = node(fog,'VolumeScatter',Color=(.88,.93,.97,1),Density=density,Anisotropy=.34)
    plug(output.inputs['Volume'],scatter.outputs[0])
    for cx in (-5.3,1.4):
        bpy.ops.mesh.primitive_cube_add(size=2,location=(cx,-7.2,.45))
        o = bpy.context.object
        o.scale = (5,4,2.35)
        o.data.materials.append(fog)
    return shift.inputs[1]


def lake_grid(t,mat,ww,centres,local_surface,optics=None):
    # Concentrate vertices around the impacts, and extend the same surface to shore.
    xs = np.r_[-42,-26,-19,np.linspace(-15,12,256),19,26,42]
    ys = np.r_[-52,-39,-31,-26,np.linspace(-23,2,224),9,22]
    x,y = np.meshgrid(xs,ys)
    z = .022*np.sin(3*x+1.6*y-3.3*t)+.014*np.cos(4*y-4*t+.3*x)
    foam = np.zeros_like(z)
    if optics:
        waves,foam = optics.lake(x,y)
        z += waves
    for cx,cy in ([] if optics else centres):
        r = np.hypot(x-cx,(y-cy)*1.5)
        phase = r*6.2-7.7*t+.85*np.sin(4*x-2*t)+.43*np.cos(7*y+t)
        z += (.139*np.sin(phase)+.047*np.cos(phase*1.67))*np.exp(-.32*r)
        foam += np.exp(-.145*r*r)*(.7+.4*np.sin(phase)+.23*np.cos(phase*2.7))
    if local_surface is not None:
        # Project the local free surface onto the extension of the lake. Fade
        # only near the solver walls and leave breaking crests as a 3D mesh.
        cx,cy = centres[0]
        a,b,c = local_surface.T
        ok = (c<.58)&(c>-1.6)
        height = np.full((62,38),-1.6)
        def cell(u,v):
            return ((v*5+75).astype(int).clip(0,61),((u-cx)*5+19).astype(int).clip(0,37))
        np.maximum.at(height,cell(a[ok],b[ok]),c[ok])
        for axis in (0,1):
            height = np.maximum(height,np.roll(height,1,axis))
            height = np.maximum(height,np.roll(height,-1,axis))
        for axis in (0,1):
            height = (np.roll(height,-1,axis)+2*height+np.roll(height,1,axis))*.25
        blend = np.minimum.reduce([3.15-abs(x-cx),y+13.25,-3.15-y]).clip(0,1)
        local = height[cell(x,y)]
        # Keep the falling column separate above the height field.
        if optics:
            # Unknown cells outside the contact patch have no measured height.
            # Interpolate back to the lake, rather than into the sentinel.
            blend *= np.clip((local+.58)/.4,0,1)
        z = z*(1-.72*blend)+blend*np.clip(local,-.42,.29)
        z = (np.roll(z,1,0)+np.roll(z,-1,0)+np.roll(z,1,1)+np.roll(z,-1,1)+4*z)*.125
    v = np.stack((x,y,z),axis=-1).reshape(-1,3)
    idx = np.arange(x.size).reshape(x.shape)[:-1,:-1].ravel()
    q = idx[:,None]+np.array([0,1,len(xs)+1,len(xs)])
    obj = geometry('Lake',v,np.empty(0,'i'),q,mat)
    if optics:
        optics.coordinates(obj,v)
        attribute(obj.data,'aeration',foam.ravel()*.91)
        # The same closed boundary refracts and bounds the lake medium.
        grid = np.arange(len(v)).reshape(x.shape)
        rim = np.r_[grid[0,:-1],grid[:-1,-1],grid[-1,:0:-1],grid[:0:-1,0]]
        base = len(v)+np.arange(len(rim))
        floor = v[rim].copy()
        floor[:,2] = -8.
        v = np.vstack([v,floor,[0.,-12.,-8.]])
        q = np.vstack([q,np.column_stack([rim,base,np.roll(base,-1),np.roll(rim,-1)])])
        tri = np.column_stack([base,np.full(len(base),len(v)-1),np.roll(base,-1)])
        optics.medium = geometry('Lake medium',v,tri,q,optics.deep_water)
        optics.medium.location.z = -.002
        return obj
    h = sample_density(ww,v)
    attribute(obj.data,'aeration',np.clip(foam.ravel()+.5*(1-np.exp(-h*.43)),0,.94))
    return obj


def cascade(mesh,cache,frame,mats,t,contact,*,measured=False,clean=False,optics=None):
    water,lake,air,drops = mats
    with np.load(mesh/f'{frame:06}.npz') as raw:
        v,tri,q = raw['v'],raw['tri'],raw['quad']
    if clean:
        obj = geometry('Unmodified water',v,tri,q,water)
        attribute(obj.data,'aeration',np.zeros(len(v)))
        yield obj
        return
    with np.load(cache/f'stflip_ww_{frame:06}.npz') as raw:
        keep = raw['life']>0
        p,k,s = raw['pos'][keep],raw['kind'][keep],raw['vel'][keep]
    centres = [(-5.3,-7.3),(1.4,-7.1)]
    if contact:
        centres = [centres[int(contact=='barrel')]]
    def in_flow(a):
        x,y,z = a.T
        d = np.minimum.reduce([np.hypot(x-cx,y-cy-.25*z) for cx,cy in centres])
        return (d<4.7)&(y<1.6)&(z>-.22)
    valid = in_flow(v)
    coupled = optics and optics.coupled
    if coupled:
        surface,_ = optics.lake(v[:,0],v[:,1])
        # Tuck the reconstructed lip into the lake instead of leaving a gap
        # between the last visible polygon and the interpolated surface.
        height = v[:,2]-surface
        valid &= height>-.14
        v[:,2] -= .16*np.clip((.22-height)/.19,0,1)**2
    if contact:
        valid &= (v[:,2]<6.7)&(v[:,1]>-10.)&(v[:,1]<-3.33)&(abs(v[:,0]-centres[0][0])<2.68)
    tri,q = (f[valid[f].all(axis=1)] for f in (tri,q))
    # Advect sub-grid corrugations with gravitational travel time.
    x,y,z = v.T
    tau = np.sqrt(np.maximum(.01,2*(25.4-z)/9.81))-t
    if not measured:
        if not contact:
            y += .066*np.sin(8*x+27*tau)*np.sin(5*y-21*tau)+.021*np.sin(36*x+77*tau)
            x += .087*np.cos(9*y+32*tau)+.022*np.sin(42*y+83*tau)
            y += .068*np.cos(25*x+tau*18)*np.sin(16*y-44*tau)
            z -= np.maximum(0,z-22.15)*.59
        else:
            y += .023*np.sin(18*x+20*tau)
        if contact=='barrel':
            # The local inlet is outside the simulated reach of the cask. Extend
            # only the rendering of its upstream edge out of the follow camera.
            z += 13*np.maximum(z-6.38,0)
    obj = geometry('Falling water',v,tri,q,water)
    if coupled:
        attribute(obj.data,'submerged',np.clip((.19-height)/.16,0,1))
    bubbles = p[k==1]
    foam = p[k==0]
    h = sample_density(bubbles,v)
    h += sample_density(foam,v)*1.3
    amount = .51*(1-np.exp(-h*.38))
    if not measured:
        amount += .07+.09*np.sin(13*x-24*tau)*np.sin(17*y+65*tau)
    if contact:
        amount *= .39
    if optics:
        optics.coordinates(obj,v)
        amount = .54*(1-np.exp(-h*.4)) if 'air' in optics.layers else np.zeros(len(v))
    attribute(obj.data,'aeration',amount.clip(0,.84))
    yield obj
    if not contact:
        # Extend the shallow feeder over the cropped upstream boundary.
        for cx,_ in centres:
            xx,yy = np.meshgrid(np.linspace(-2.39,2.39,50),np.linspace(-1.3,9.,84))
            wave = yy+2.6*t+.29*np.sin(3*xx+yy*1.6)+.08*np.cos(7*xx+3*yy)
            h = 23.78+.38*np.tanh(yy)+.08*np.sin(3*xx+wave*4)+.043*np.cos(9*xx-5*wave)
            h += .037*np.cos(16*xx+7*wave)*np.cos(8*xx+10*wave)
            h -= .94*np.square(np.minimum(yy,0)/1.3)
            top = np.stack((xx+cx,yy,h),axis=-1).reshape(-1,3)
            ll = np.arange(xx.size).reshape(xx.shape)[:-1,:-1].ravel()
            qq = ll[:,None]+np.array([0,1,51,50])
            river = geometry('River',top,np.empty(0,'i'),qq,lake)
            white = .01+.081*np.maximum(0,np.cos(6*wave+5*xx)*np.sin(12*xx-8*wave))
            white += .14*np.exp(-((yy+.9)**2))*np.cos(4*xx+2*wave)**2
            if optics:
                optics.coordinates(river,top)
            attribute(river.data,'aeration',white.ravel())
            yield river
    yield lake_grid(t,lake,foam,centres,v if contact else None,optics)
    if optics:
        yield optics.medium
        yield from optics.volumes(bubbles[in_flow(bubbles) | (bubbles[:,2]<0)])
    # A thin sheet of foam travels away from each strike with the waves.
    for cx,cy in ([] if contact or measured else centres):
        # Follow ballistic arcs across the contact patch. The jitter stays
        # attached to each droplet throughout its entire lifetime.
        rng = np.random.default_rng(974 if cx<0 else 823)
        theta,lifetime,phase,launch,scale = rng.random((5,18600),dtype='f')
        theta *= math.tau
        lifetime = .2+.63*lifetime**2
        age = (phase+t/lifetime)%1.
        speed = 1.17+2.2*launch
        radius = .61+launch+speed*lifetime*age
        u = cx+radius*np.cos(theta)
        w = cy+.71*radius*np.sin(theta)
        height = .036+4.905*lifetime**2*age*(1.-age)
        velocity = np.stack((speed*np.cos(theta),.71*speed*np.sin(theta),
                             9.81*lifetime*(.5-age)),axis=1)
        bubble = np.stack((u,w,height),axis=1)
        size = (.003+.012*scale**1.5)*np.sin(math.pi*age)**.5
        yield particles('Spindrift',bubble,velocity,size,air,.004)
    mask = (k!=1)&in_flow(p)&(p[:,2]>.04)&(p[:,2]<22.8)
    # Secondary droplets are smaller than the solver cell. Separate the
    # outer envelope from the smoothed isosurface along the splash direction.
    if not measured:
        a,b,c = p.copy().T
        envelope = np.sin(a*7+b*12+np.sqrt(np.abs(25.4-c))*14-28*t)
        b -= (.36+.34*envelope)*np.clip((23.-c)*.32,0,1)
        a += .17*np.cos(c*2+9*a+12*t)
        p = np.column_stack((a,b,c))
    if contact:
        mask &= (k==2)&(p[:,2]<6.52)&(p[:,1]>-12.5)&(abs(p[:,0]-centres[0][0])<2.83)
    if optics:
        mask &= (k==2) & ('spray' in optics.layers)
    if coupled and optics.parcels:
        # A conservative run already contains airborne liquid parcels.
        mask[:] = False
        if 'spray' in optics.layers:
            with np.load(cache.parent/f'parcels_{frame:06}.npz') as raw:
                if len(raw['pos']):
                    yield particles('Liquid parcels',raw['pos'],raw['vel'],
                                    raw['diameter']*.5,drops,.002)
    if mask.any():
        radius = .004+.01*np.exp(-.04*np.linalg.norm(s[mask],axis=1))
        if optics:
            radius *= .91
        yield particles('Spray',p[mask],s[mask],radius*(.54 if contact else 1),drops,.003)
    limit = -17.5 if coupled else -13.6
    under = (bubbles[:,2]<-.04)&(bubbles[:,1]>limit)
    if under.any() and (not optics or 'air' in optics.layers):
        b = bubbles[under]
        depth = 5.85 if coupled else 2.5
        radius = .017*np.clip((b[:,1]-limit)*.8,0,1)*np.clip((b[:,2]+depth)*2,0,1)
        if contact:
            radius *= .19
        if optics and not contact:
            radius *= .44
        dist = np.linalg.norm(b-np.array(bpy.context.scene.camera.location),axis=1)
        close = dist < 2.4
        if close.any():
            weight = np.clip((dist[close]-.06)/.38,0,1)
            yield close_bubbles(b[close],radius[close]*weight,air)
        if not close.all():
            far = b[~close]
            yield particles('Air',far,np.zeros_like(far),radius[~close],air,0)


def upper_fall(mesh, frame, water, optics=None, parent=None):
    # The contact solver ends at the 7 m feed plane. Continue upstream with
    # the full-height particle surface sampled for that same inlet frame.
    with np.load(mesh/f'{frame:06}.npz') as raw:
        v, tri, q = raw['v'], raw['tri'], raw['quad']
    valid = (v[:, 2] > 6.28) & (v[:, 1] < 1.6)
    tri, q = (f[valid[f].all(axis=1)] for f in (tri,q))
    obj = geometry('Upstream water',v,tri,q,water)
    if optics:
        optics.coordinates(obj,v,parent)
    attribute(obj.data,'aeration',np.zeros(len(v)))
    return obj


def film(out,shots,indices,width,samples,mesh=None,clean=False,upstream=None,
         fields=None, layers=None):
    if fields and (clean or not mesh):
        raise ValueError('Transported materials require a measured lit surface')
    if layers is not None and not fields:
        raise ValueError('Layer selection requires transported fields')
    probe = False
    bed = None
    start = START
    if upstream and (not mesh or clean or shots[0] not in ('barrel','swimmer')):
        raise ValueError('Upstream mesh requires a lit local contact shot')
    if mesh:
        if len(shots)!=1:
            raise ValueError('Specify one shot per measured cache')
        source = json.loads((mesh/'source.json').read_text())
        run = Path(source['run'])
        cache = run/'cache'
        info = json.loads((cache/'stflip_meta.json').read_text())
        if info['cache_owner_id']!=source['cache']:
            raise ValueError('Mismatched surface and particle cache')
        if 'contact' in info:
            bed = run/'bed.npz'
            start = info['contact']
            if upstream or not (fields or clean):
                raise ValueError('Coupled shots require one cache and its own transported fields')
            expected = {'probe':'barrel','barrel':'barrel','swimmer':'swimmer'}.get(info['mode'])
            if expected and shots!=[expected]:
                raise ValueError('Trajectory mismatch')
        rate = round(info['settings']['fps']/30)
        probe = (run/'probe.jsonl').exists()
        if probe and shots!=['barrel']:
            raise ValueError('Probe requires the barrel shot')
        if upstream:
            feed = json.loads((run/'inlet.json').read_text())
            parent = json.loads((upstream/'source.json').read_text())
            if parent['run'] != feed['source'] or parent['hybrid'] != source['hybrid']:
                raise ValueError('Upstream mesh does not match the inlet')
        out = out/mesh.resolve().name/('clean' if clean else 'lit')
        stamp = out/'source.json'
        signature = dict(source, width=width, samples=samples, clean=clean,
                         upstream=parent if upstream else None)
        if fields:
            layers = layers if layers is not None else ['motion','air','spray','mist','foam','wet']
            signature.update(fields=str(fields.resolve()),layers=layers)
        out.mkdir(exist_ok=True,parents=True)
        if stamp.exists() and json.loads(stamp.read_text())!=signature:
            raise ValueError(f'Incompatible render directory {out}')
        stamp.write_text(json.dumps(signature))
    elif clean:
        raise ValueError('A diagnostic plate requires a measured mesh')
    if 'night' in shots and len(shots)!=1:
        raise ValueError('Render night separately')
    night = shots==['night']
    scene = setup(width,samples,night)
    if fields and shots[0] in ('swimmer','barrel'):
        # Rebuild the Cycles acceleration data after replacing deforming meshes.
        scene.render.use_persistent_data = False
    rocks = gorge(scene,night)
    # A shallow gravel bed keeps rays through the stream out of the empty
    # volume behind the cliff and occludes the lake lights below the lip.
    for cx in (-5.3,1.4):
        bpy.ops.mesh.primitive_cube_add(size=2,location=(cx,4.92,22.58))
        feeder = bpy.context.object
        feeder.scale = (2.43,4.7,.95)
        feeder.data.materials.append(rocks[0].data.materials[0])
        rng = np.random.default_rng(1284)
        for j in range(66):
            a = rng.uniform(.11,.66)
            obj = rocks[j%4].copy()
            obj.location = (cx+rng.uniform(-2.39,2.39),rng.uniform(0.,8.5),23.49)
            obj.scale = (a,a*.9,a*.77)
            obj.rotation_euler.z = rng.uniform(0,math.tau)
            bpy.context.collection.objects.link(obj)

    mats = pool_materials()
    caustic = depths(dynamic=bool(fields),bed=bed)
    if night:
        next(o for o in scene.objects if o.type=='LIGHT' and o.data.type=='AREA').data.energy = 4
    scene.cycles.volume_bounces = 0
    scene.cycles.volume_step_rate = 2.
    scene.cycles.volume_max_steps = 32
    scene.cycles.max_bounces = 5
    scene.cycles.transmission_bounces = 5
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 2
    optics = None
    if fields:
        from cycles_optics import Optics
        optics = Optics(fields,mats,scene,layers,shots[0] in ('through','dive'),bed is not None)
        optics.parcels = info.get('parcels',bed is not None)
        caustic, optics.deep_water = caustic
        if shots[0] in ('swimmer','barrel','dive'):
            scene.camera.data.clip_start = .16
    if clean:
        mats = (water_material(), *mats[1:])
    if any(n in ('swimmer','barrel') for n in shots):
        bounds,rows = motion(run/'probe.jsonl' if probe else Path('events.jsonl'))
    kit = wardrobe()
    for shot in shots:
        if shot in ('swimmer','barrel'):
            bpy.ops.object.light_add(type='AREA')
            fill = bpy.context.object
            fill.data.shape = 'DISK'
            fill.data.size = 2.
            fill.data.color = (.79,.96,1.)
        folder = out/shot
        folder.mkdir(exist_ok=True,parents=True)
        for i in range(SHOTS[shot][0]) if indices=='all' else map(int,indices.split(',')):
            if not 0 <= i < SHOTS[shot][0]:
                raise ValueError(f'Frame {i} is outside shot {shot}')
            path = folder/f'{i:04}.png'
            if path.exists():
                continue
            t = i/30
            scene.frame_set(i+1)
            track(scene.camera,shot,i)
            caustic.default_value = (.3*t,.24*math.sin(1.7*t),.31*t)
            if optics:
                source_frame = start+i if shot in ('swimmer','barrel') else 75+i
                feed_frame = (Path(parent['run']),75+START+i-2) if upstream else None
                optics.frame(run,source_frame,feed_frame)
            if shot in ('swimmer','barrel'):
                row = rows[i]
                if shot=='swimmer':
                    centre = pose(row,ORIGIN)['HEAD']
                    rise = min(1.,max(0.,(t-2.54)/1.08))
                    rise = rise*rise*(3-2*rise)
                    eye = Vector((centre.x+2.06,centre.y-.52,-1.17+2.38*rise))
                    target = Vector((centre.x,centre.y,centre.z-.44))
                    objects = list(swimmer(row,kit))
                    src = 'swim'
                else:
                    centre = convert(row['bodies'][0]['transform'],ORIGIN).translation
                    # Follow the submerged cask, then pull back to see the restored jet.
                    finish = min(1.,max(0.,(t-3.77)/1.23))
                    finish = finish*finish*(3-2*finish)
                    centre.z += .27
                    phase = min(1.,t/.85)
                    eye = centre+Vector((-.38-1.42*phase,2.13-.84*phase,-.42+.59*phase))
                    eye = eye.lerp(Vector((-2.25,-14,2.1)),finish)
                    target = centre.lerp(Vector((1,-8,1.3)),finish)
                    objects = list(cask(bounds,row,kit))
                    src = 'barrel'
                if probe:
                    eye,target = Vector((5,-14,3.8)),Vector((1.45,-6.5,2))
                    if optics:
                        eye,target = Vector((7.2,-9.6,2.35)),Vector((1.45,-6.5,1.98))
                        scene.camera.data.lens = 47.
                point(scene.camera,eye,target)
                if upstream:
                    objects.append(upper_fall(upstream,75+START+i-2,mats[0],optics,
                                              feed_frame if optics else None))
                if shot=='swimmer':
                    fill.data.energy = 68-48*rise
                    point(fill,target+Vector((.72,-.74,.35)),target)
                else:
                    point(fill,centre+Vector((-.86,.62,.65)),centre)
                    fill.data.size = 1.18
                    fill.data.energy = 32+46*min(1.,max(0.,-centre.z))
                if mesh:
                    objects.extend(cascade(mesh,cache,1+(start+i-1)*rate,mats,t,None if bed else shot,
                                           measured=True,clean=clean,optics=optics))
                else:
                    objects.extend(cascade(Path('bulk/'+src+'Mesh'),Path('bulk/'+src+'B/cache'),
                                           START+i,mats,t,shot))
            elif mesh:
                objects = list(cascade(mesh,cache,75+i,mats,t,None,measured=True,clean=clean,optics=optics))
            else:
                objects = list(cascade(Path('bulk/surface'),Path('../structure/long128/cache'),
                                       75+i,mats,t,None))
            if i==0 and indices=='all':
                bpy.ops.wm.save_as_mainfile(filepath=str((folder/'still.blend').resolve()),copy=True)
            render(scene,path)
            for obj in objects:
                bpy.data.meshes.remove(obj.data)
        if shot in ('swimmer','barrel'):
            bpy.data.objects.remove(fill,do_unlink=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('shots',type=lambda value: value.split(','))
    parser.add_argument('indices')
    parser.add_argument('width',type=int)
    parser.add_argument('samples',type=int)
    parser.add_argument('--mesh',type=Path)
    parser.add_argument('--upstream',type=Path)
    parser.add_argument('--fields',type=Path)
    parser.add_argument('--layers',nargs='*',choices=('motion','air','spray','mist','foam','wet'))
    parser.add_argument('--clean',action='store_true')
    film(**vars(parser.parse_args(sys.argv[sys.argv.index('--')+1:])))
