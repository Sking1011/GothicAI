"""Original costumed swimmer and coopered cask, driven by recorded transforms."""
import math

import numpy as np
from mathutils import Vector

from cycles_contact import convert, pose, segments
from cycles_reference import ORIGIN, geometry, material, node, plug
from cycles_gorge import noise, ramp


def wardrobe():
    kit = {name:material(name,col,r) for name,col,r in (
        ('coat',(.178,.034,.014),.47),('cloth',(.045,.054,.047),.57),
        ('leather',(.063,.023,.009),.3),('skin',(.42,.212,.13),.44),
        ('head',(.42,.212,.13),.44),('hood',(.064,.102,.069),.68),
        ('oak',(.245,.087,.022),.41),('stave',(.145,.044,.009),.36),
        ('iron',(.034,.042,.044),.24),('trim',(.64,.36,.069),.3))}
    for key in ('oak','stave','coat','cloth','leather','hood'):
        mat = kit[key]
        shader = mat.node_tree.nodes.get('Principled BSDF')
        color = shader.inputs['Base Color'].default_value[:3]
        uv = node(mat,'TexCoord').outputs['Generated']
        scale = node(mat,'VectorMath')
        scale.operation = 'MULTIPLY'
        plug(scale.inputs[0],uv)
        plug(scale.inputs[1],(2.,2.,.4) if key in ('oak','stave') else (1.,1.,1.))
        grain = noise(mat,scale.outputs[0],14,4,.28)
        clr = ramp(mat,grain,[(x,tuple(v*y for v in color)) for x,y in
                              ((.29,.19),(.43,.64),(.58,1.),(.71,1.58))])
        plug(shader.inputs['Base Color'],clr)
        bump = node(mat,'Bump',Height=grain,Distance=.011,Strength=.63)
        plug(shader.inputs['Normal'],bump.outputs[0])
    return kit


def lathe(name, origin, axis, across, profile, mats, count=20):
    up = axis.normalized()
    y = up.cross(across).normalized()
    if y.length<.5:
        y = up.orthogonal().normalized()
    x = y.cross(up)
    v,q = [],[]
    for i,(h,r,w) in enumerate(profile):
        for j in range(count):
            angle = j*math.tau/count
            v.append(origin+up*h+x*(r*math.cos(angle))+y*(w*math.sin(angle)))
            if i:
                a = i*count+j
                b = i*count+(j+1)%count
                q.append((a-count,b-count,b,a))
    obj = geometry(name,np.array(v),np.empty(0,'i'),np.array(q),mats[0])
    if len(mats)>1:
        obj.data.materials.append(mats[1])
        for f in obj.data.polygons:
            f.material_index = int(f.index%5 in (1,3))
            f.use_smooth = False
    return obj


def swimmer(row,kit):
    p = pose(row,ORIGIN)
    right = (p['R UPPERARM']-p['L UPPERARM']).normalized()
    for a,b,r,w,name in segments(p):
        axis = b-a
        profile = [(t*axis.length,k*r,k*w) for t,k in
                   [(-.2,0),(-.13,.72),(.09,1),(.38,1.05),(.83,.88),(1.095,.65),(1.15,0)]]
        yield lathe(name,a,axis,right,profile,[kit[name]])
        if name=='coat':
            h = axis.length*.65
            yield lathe('Embroidered band',a,axis,right,[(h,r,w),(h+.017,r,w)],[kit['trim']])
    up = (p['HEAD']-p['NECK']).normalized()
    forward = up.cross(right).normalized()
    crown = p['HEAD']-forward*.026
    yield lathe('Hood',crown,up,right,[(-.07,.113,.103),(.06,.116,.093),(.114,.112,.102),
                                      (.169,.092,.084),(.196,.045,.054),(.202,0,0)],[kit['hood']])
    yield lathe('Brow',crown,up,right,[(.107,.12,.135),(.132,.12,.13)],[kit['hood']])
    for sign in (-1,1):
        ear = p['HEAD']+right*(.1*sign)+forward*.037+up*.058
        yield lathe('Ear',ear,up,right,[(-.032,0,0),(-.009,.015,.022),(.028,.014,.019),
                                        (.034,0,0)],[kit['skin']],10)
        a = p['HEAD']+forward*.101+right*(.036*sign)+up*.082
        yield lathe('Eye',a,up,right,[(-.006,0,0),(0,.014,.006),(.006,0,0)],[kit['leather']],8)
    yield lathe('Mouth',p['HEAD']+forward*.111+up*.022,up,right,
                [(-.004,0,0),(0,.03,.004),(.004,0,0)],[kit['leather']],10)
    yield lathe('Nose',p['HEAD']+forward*.104,up,right,
                [(.034,0,0),(.04,.018,.026),(.086,.011,.01),(.091,0,0)],[kit['skin']],10)


def cask(bounds,row,kit):
    lo,hi = (Vector(bounds[k])*.01 for k in ('min_cm','max_cm'))
    m = convert(row['bodies'][0]['transform'],ORIGIN)
    centre = m @ ((lo+hi)*.5)
    up = m.to_3x3() @ Vector((0,1,0))
    right = m.to_3x3() @ Vector((1,0,0))
    r,h = (hi.x-lo.x)*.5,(hi.y-lo.y)*.5
    def profile(z,extra):
        w = r*(1-.12*z*z)+extra
        return z*h,w,w
    shape = [(-h,0,0)]+[profile(z,0.) for z in np.linspace(-1,1,17)]+[(h,0,0)]
    yield lathe('Cask',centre,up,right,shape,[kit['oak'],kit['stave']])
    for z in (-.91,-.52,.52,.91):
        band = [profile(z+d,s) for d,s in ((-.045,0),(-.041,.014),(.041,.014),(.045,0))]
        yield lathe('Hoop',centre,up,right,band,[kit['iron']])
