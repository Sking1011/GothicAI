"""Near-field rock, vegetation, atmosphere and pool for the Cycles reference."""
import math
from pathlib import Path
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from cycles_reference import geometry, material, math_node, node, plug

TAU = math.tau


def noise(mat, position, scale, detail, distortion=.14):
    return node(mat,'TexNoise',Vector=position,Scale=scale,Detail=detail,
                Roughness=.68,Distortion=distortion).outputs['Fac']


def ramp(mat, value, colors):
    n = node(mat,'ValToRGB',Fac=value)
    stops = n.color_ramp.elements
    for i,(position,color) in enumerate(colors):
        e = stops[i] if i<2 else stops.new(position)
        e.position,e.color = position,(*color,1)
    return n.outputs[0]


def surface(name,colors,scale,relief,rough):
    m = material(name,colors[0][1],rough)
    shader = m.node_tree.nodes.get('Principled BSDF')
    p = node(m,'NewGeometry').outputs['Position']
    stretch = node(m,'VectorMath')
    stretch.operation = 'MULTIPLY'
    plug(stretch.inputs[0],p)
    plug(stretch.inputs[1],(1.,1.,2.8))
    coarse = noise(m,stretch.outputs[0],scale,6,.67)
    fine = noise(m,p,scale*13,5)
    detail = math_node(m,'ADD',math_node(m,'MULTIPLY',coarse,.75),math_node(m,'MULTIPLY',fine,.25))
    cracks = node(m,'TexVoronoi',Vector=stretch.outputs[0],Scale=scale*.63)
    cracks.feature = 'DISTANCE_TO_EDGE'
    seam = math_node(m,'MAXIMUM',0,math_node(m,'SUBTRACT',.034,cracks.outputs[0]))
    detail = math_node(m,'SUBTRACT',detail,math_node(m,'MULTIPLY',seam,4.2))
    plug(shader.inputs['Base Color'],ramp(m,detail,colors))
    big = node(m,'Bump',Strength=.76,Distance=relief,Height=detail)
    bump = node(m,'Bump',Strength=.45,Distance=relief*.1,Height=fine,Normal=big.outputs[0])
    plug(shader.inputs['Normal'],bump.outputs[0])
    return m


def add_mesh(name,v,f,mat):
    return geometry(name,np.array(v),np.array(f),np.empty(0,'i'),mat)


def instance(obj,at,scale,angle):
    o = obj.copy()
    o.location,o.scale,o.rotation_euler.z = at,scale,angle
    bpy.context.collection.objects.link(o)
    return o


def rock_forms(mats,rng):
    forms = []
    for j in range(12):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4)
        ob = bpy.context.object
        ob.name = 'Fractured basalt'
        ob.data.materials.append(mats[j%len(mats)])
        for vert in ob.data.vertices:
            x,y,z = vert.co
            r = 1+.115*math.sin(5*x+3*y+j)*math.cos(3*z+j)+rng.uniform(-.033,.033)
            x,y,z = [math.copysign(abs(t)**.53,t)*r for t in (x,y,z)]
            vert.co = (x+.13*z,y+.09*x,z+.09*math.sin(7*x+y)+.14*x)
        for poly in ob.data.polygons:
            poly.use_smooth = abs(poly.normal.z)<.88
        ob.location.z = -55
        forms.append(ob)
    return forms


def trees(rng,needle,bark):
    # Small branchlets are explicit tapered leaf clusters. Their irregular
    # pitch leaves gaps against the sky even at grazing angles.
    trees = []
    for species in range(3):
        v,f = [],[]
        def leaf(a,b,r):
            t = (b-a).orthogonal().normalized()*r
            side = (b-a).cross(t).normalized()*r
            j = len(v)
            v.extend((a+t,a+side,a-t,a-side,b))
            f.extend((j+i,j+(i+1)%4,j+4) for i in range(4))
        for j in range(105):
            h = .12+.86*j/105
            th = j*2.399+rng.uniform(-.27,.27)
            u = Vector((math.cos(th),math.sin(th),0))
            w = Vector((-u.y,u.x,0))
            length = (.025+.24*(1-h))*rng.uniform(.52,1.12)
            base = Vector((0,0,h))
            end = base+length*u+Vector((0,0,length*(h*.62-.48)))
            leaf(base,end,.007)
            for i in range(12):
                t = rng.uniform(.14,1)
                a = base.lerp(end,t)
                b = a+length*(.23*u+(-1)**i*rng.uniform(.10,.35)*w)
                b.z += rng.uniform(-.05,.021)
                leaf(a,b,.012*(1-h)+.005)
                leaf(b,b+u*.021+Vector((0,0,rng.uniform(-.034,.022))),.008)
        crown = add_mesh('Fir foliage',v,f,needle[species])
        crown.location.z = -52
        bpy.ops.mesh.primitive_cone_add(vertices=9,radius1=.018,radius2=.002,depth=1)
        trunk = bpy.context.object
        for vert in trunk.data.vertices:
            vert.co.z += .5
        trunk.data.materials.append(bark)
        trunk.location.z = -54
        trees.append((crown,trunk))
    return trees


def fern(rng,mat):
    v,f = [],[]
    for i in range(13):
        t = i*2.4
        d = Vector((math.cos(t),math.sin(t),0))
        w = Vector((d.y,-d.x,.16))
        h = rng.uniform(.25,.65)
        for j in range(1,17):
            u = j/17
            a = d*u*h+Vector((0,0,h*(1.6*u-1.34*u*u)))
            for sign in (-1,1):
                off = sign*w*h*(.13*math.sin(u*math.pi)+.03)
                k = len(v)
                v.extend((a,a+off+d*.044,a+d*.034+Vector((0,0,.03-.052*u))))
                f.append((k,k+1,k+2))
    plant = add_mesh('Gorge fern',v,f,mat)
    plant.location.z = -56
    return plant


def gorge(scene,night):
    rng = random.Random(73015)
    wet = surface('Wet gneiss',[(.26,(.009,.013,.013)),(.47,(.048,.055,.05)),
                                (.6,(.117,.12,.099)),(.8,(.26,.24,.187))],1.3,.16,.29)
    moss = surface('Moss and lichen',[(.29,(.01,.018,.009)),(.455,(.04,.063,.021)),
                                      (.58,(.104,.146,.039)),(.79,(.27,.29,.097))],1.95,.13,.78)
    granite = surface('Weathered stone',[(.25,(.024,.021,.022)),(.47,(.085,.08,.072)),
                                         (.62,(.178,.16,.134)),(.76,(.32,.295,.242))],.89,.2,.64)
    cliff = bpy.data.objects['Site']
    # Omit the far shore crop, pointed tree collision hulls and truncated
    # underwater triangles. They remain untouched in the solver and diagnostic.
    bm = bmesh.new()
    bm.from_mesh(cliff.data)
    trim = [v for v in bm.verts if v.co.z>23.1 or v.co.y<-10 or v.co.z<-.6]
    bmesh.ops.delete(bm,geom=trim,context='VERTS')
    bm.to_mesh(cliff.data)
    bm.free()
    cliff.data.materials.clear()
    for m in (wet,granite,moss):
        cliff.data.materials.append(m)
    cliff.data.update()
    # The collision export includes the trunks but none of the tree crowns.
    for poly in cliff.data.polygons:
        x,y,z = poly.center
        poly.material_index = 2 if poly.normal.z>.56 and z>1 else int(abs(x+1.9)>7 or z>20)
    forms = rock_forms((wet,wet,granite,moss),rng)
    def stone(x,y,z,a,b,c,index):
        form = forms[4*rng.randrange(3)+index]
        return instance(form,(x,y,z),(a,b,c),rng.uniform(-.32,.32))
    for band in range(8):
        for i in range(-6,7):
            x = i*2.55-1.6+rng.uniform(-.27,.27)
            z = 1+band*3.03+rng.uniform(-.6,.6)
            y = .83+.045*(23-z)-max(0,abs(x+1.5)-7)*.79+rng.uniform(-.48,.65)
            stone(x,y,z,rng.uniform(1.7,3.8),1.69,rng.uniform(1.6,3.3),rng.choice([0,1,2]))
            if rng.random()<.58:
                stone(x,y-1.05,z+1.45,1.64,1.19,.52,rng.choice([0,3,3]))
    for x in (-11,-8,-1.7,5.7,8):
        stone(x,.34,23.14,1.82,1.2,1.5,2)
        stone(x,.22,24.3,1.52,1.1,.64,3)
    # Keep both feeder channels clear above the lip.
    for o in list(scene.objects):
        if o.name.startswith('Fractured basalt') and o.location.z>20:
            x,y = o.location.xy
            if min(abs(x-1.4),abs(x+5.3))<o.scale.x+1.6:
                o.location.z -= 2.45
    for i in range(38):
        x,y = rng.uniform(-16,16),rng.uniform(1,9)
        if abs(x+5)<2.9 or abs(x-1.6)<2.7:
            continue
        stone(x,y,22.4,2.3,1.85,rng.uniform(.85,1.59),rng.choice((2,3)))
    profile = Path('site/clearance.npy')
    if profile.exists():
        from cycles_clearance import retreat
        boundary = np.load(profile)
        bpy.context.view_layer.update()
        for rock in list(scene.objects):
            if not rock.name.startswith('Fractured basalt') or not 0 < rock.location.z < 24:
                continue
            if abs(rock.location.x+1.5) > 11 or rock.location.y > 5:
                continue
            world = np.array([tuple(rock.matrix_world @ v.co) for v in rock.data.vertices])
            # Translate instances as a whole; their source meshes are shared.
            rock.location.y += float(retreat(world, boundary, .48).max())
    bark = material('Bark',(.046,.025,.013))
    leaf = [material('Fir needles',rgb) for rgb in
            ((.023,.065,.037),(.057,.111,.038),(.031,.076,.027))]
    wood = trees(rng,leaf,bark)
    fronds = fern(rng,material('Fern',(.115,.23,.041)))
    for ob in list(scene.objects):
        if not ob.name.startswith('Fractured basalt') or ob.location.z<1:
            continue
        x,y,z = ob.location
        if abs(x+2)<6 and y<0:
            continue
        if rng.random()<.54:
            for j in range(5):
                a = rng.uniform(.72,2.1)
                instance(fronds,(x+rng.uniform(-.72,.72),y-ob.scale.y*.89,z+ob.scale.z*.67),
                         (a,a,a),rng.uniform(0,TAU))
    for i in range(90):
        x,y = rng.uniform(-23,23),rng.uniform(2,17)
        size = rng.uniform(7,19)
        if abs(x+1.5)<7 and y<7:
            continue
        for obj in rng.choice(wood):
            instance(obj,(x,y,22.7),(size,size,size),rng.uniform(0,TAU))
    # Continue the valley behind the camera for the reverse view.
    for i in range(72):
        t = i*math.pi/71
        x,y = -2+math.cos(t)*27,-5-33*math.sin(t)
        h = 3+2.6*math.sin(3*t)+rng.uniform(0,3)
        stone(x,y,h-3,5,4,5,2)
        stone(x,y,h+1,4,3.8,1.76,3)
        for j in range(2):
            size = rng.uniform(4,17)
            for ob in rng.choice(wood):
                instance(ob,(x+j,y,h+1.5),(size,size,size),t)
    for i in range(125):
        x,y = rng.choice((-1,1))*rng.uniform(10.5,17)-1,rng.uniform(-24,-3)
        if y<-14 and abs(x+6)<6:
            continue
        a = rng.uniform(.23,1.65)
        stone(x,y,0,a,a*.85,a*.8,rng.choice((0,2,3)))
        for j in range(3):
            s = rng.uniform(.74,2.0)
            instance(fronds,(x+.45*j-.5,y,a*.68),(s,s,s),rng.uniform(0,TAU))
    for i in range(180):
        x,y = rng.uniform(-10,6),rng.uniform(-20,-8)
        s = rng.uniform(.06,.68)
        if x<-.5:
            stone(x,y,-3.72,s,s*.85,s*.65,0)
    for i in range(310):
        x,y = rng.uniform(-9,-1),rng.uniform(-14,-7)
        a = rng.uniform(.03,.31)
        stone(x,y,-3.68,a,a*.7,a*.73,rng.choice((0,2,3)))
    for side in (-1,1):
        for i in range(18):
            x = -2+side*rng.uniform(14,24)
            y = rng.uniform(-12,10)
            h = rng.uniform(14,24)
            stone(x,y,h*.44,4.,4.,h*.59,rng.choice((0,2)))
            for obj in rng.choice(wood):
                a = rng.uniform(9,18)
                instance(obj,(x,y,h*.9),(a,a,a),rng.uniform(0,TAU))
    for cx in (-5.3,1.4):
        for side in (-1,1):
            for i in range(7):
                x = cx+side*2.9
                stone(x,i*1.6,22.94,1.1,1.7,rng.uniform(1.,1.62),rng.choice((0,2,3)))
        stone(cx,9.5,23.14,3.8,2.1,1.9,0)
    sky = scene.world
    bg = sky.node_tree.nodes.get('Background')
    vec = node(sky,'TexCoord').outputs['Normal']
    cloud = noise(sky,vec,3.7,7,.28)
    plug(bg.inputs[0],ramp(sky,cloud,[(.24,(.1,.27,.54)),(.51,(.31,.53,.85)),
                                      (.66,(.86,.88,.89)),(.8,(1.8,1.7,1.62))]))
    bg.inputs[1].default_value = .084 if night else 1.05
    scene.view_settings.exposure = -.12
    sun = next(o for o in scene.objects if o.type=='LIGHT')
    sun.data.energy = 1.15 if night else 4.7
    sun.rotation_euler = Vector((-5,9,-7)).to_track_quat('-Z','Y').to_euler()
    return forms
