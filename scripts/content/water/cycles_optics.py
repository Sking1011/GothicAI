"""Reconstruct transported water detail for Cycles, independent of render order."""
from pathlib import Path
import math
import json

import bpy
import numpy as np
from scipy.ndimage import gaussian_filter

from cycles_transport import BASE, H, SHAPE, PERIOD, sample, bins, cells
from cycles_reference import attribute, data_node, material, math_node, node, plug
from cycles_gorge import noise


def texture(mat, name):
    n = node(mat, 'Attribute')
    n.attribute_name = name
    return noise(mat, n.outputs['Vector'], 6.5, 4, .26)


def water_shader(mat, lake=False, crossing=False, coupled=False):
    """Use separate coordinates for each noise evaluation so resets cannot stretch UVs."""
    output = mat.node_tree.nodes.get('Material Output')
    phase = data_node(mat, 'rest_mix')
    cross = node(mat, 'MixRGB', Fac=phase, Color1=texture(mat, 'rest_a'),
                 Color2=texture(mat, 'rest_b')).outputs[0]
    bump = node(mat, 'Bump', Strength=.32 if lake else .39,
                Distance=.018 if lake else .024, Height=cross)
    shader = node(mat, 'BsdfGlass', Color=(.92,.983,.998,1), IOR=1.333,
                  Roughness=.068 if lake else .095, Normal=bump.outputs[0])
    # Preserve the transmitted background. Dense foam gets its own rough
    # reflector; light scattered within the jet comes from the air grid.
    gas = data_node(mat, 'aeration')
    contrast = math_node(mat, 'SUBTRACT', cross, .46)
    gain = math_node(mat, 'MAXIMUM', .035, math_node(mat, 'ADD', .65,
                     math_node(mat, 'MULTIPLY', contrast, 6. if lake else 4.)))
    amount = math_node(mat, 'MINIMUM', math_node(mat, 'MULTIPLY', gas, gain), .86)
    diffuse = node(mat, 'BsdfDiffuse', Color=(.68,.78,.8,1), Roughness=.55,
                   Normal=bump.outputs[0])
    mix = node(mat, 'MixShader')
    for target, source in zip(mix.inputs, (amount,shader.outputs[0],diffuse.outputs[0])):
        plug(target, source)
    if lake or crossing:
        # The lens straddles the interface. Suppress only the surface term
        # inside the near field of primary rays, retaining absorption.
        ray = node(mat, 'LightPath')
        proximity = math_node(mat, 'MAXIMUM', 0., math_node(mat, 'SUBTRACT', 1.,
                              math_node(mat, 'MULTIPLY', ray.outputs['Ray Length'], 2.8 if lake else 1.65)))
        fade = math_node(mat, 'MULTIPLY', proximity, ray.outputs['Is Camera Ray'])
        near = node(mat, 'MixShader')
        plug(near.inputs[0], fade)
        plug(near.inputs[1], mix.outputs[0])
        plug(near.inputs[2], node(mat, 'BsdfTransparent').outputs[0])
        mix = near
    if coupled and not lake:
        # The lake already owns the water-air interface below the rim.
        # Suppress the cut underside of the falling surface from every angle.
        join = node(mat, 'MixShader')
        plug(join.inputs[0], data_node(mat,'submerged'))
        plug(join.inputs[1], mix.outputs[0])
        plug(join.inputs[2], node(mat,'BsdfTransparent').outputs[0])
        mix = join
    plug(output.inputs['Surface'], mix.outputs[0])


def wet_shader(mat):
    shader = mat.node_tree.nodes.get('Principled BSDF')
    damp = data_node(mat, 'damp')
    base = shader.inputs['Base Color'].links[0].from_socket
    darken = node(mat, 'MixRGB', Fac=damp, Color1=base, Color2=(.46,.54,.56,1))
    darken.blend_type = 'MULTIPLY'
    plug(shader.inputs['Base Color'], darken.outputs[0])
    plug(shader.inputs['Coat Weight'], damp)
    shader.inputs['Coat Roughness'].default_value = .14


def scattering(name, strength, radius, voxel, anisotropy):
    """Voxelize the compact grid in Blender so scattered light is view independent."""
    mat = material(name, (.72,.83,.88))
    output = mat.node_tree.nodes.get('Material Output')
    mat.node_tree.links.remove(output.inputs['Surface'].links[0])
    density = math_node(mat, 'MULTIPLY', data_node(mat, 'density'), strength)
    scatter = node(mat, 'VolumeScatter', Color=(.85,.94,1,1),
                   Density=density, Anisotropy=anisotropy)
    plug(output.inputs['Volume'], scatter.outputs[0])
    group = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    for direction in ('INPUT', 'OUTPUT'):
        group.interface.new_socket(name='Geometry', in_out=direction, socket_type='NodeSocketGeometry')
    src = group.nodes.new('NodeGroupInput')
    dst = group.nodes.new('NodeGroupOutput')
    to_volume = group.nodes.new('GeometryNodePointsToVolume')
    to_volume.inputs['Resolution Mode'].default_value = 'Size'
    to_volume.inputs['Voxel Size'].default_value = voxel
    weight = group.nodes.new('GeometryNodeInputNamedAttribute')
    weight.data_type = 'FLOAT'
    weight.inputs['Name'].default_value = 'radius'
    assign = group.nodes.new('GeometryNodeSetMaterial')
    assign.inputs['Material'].default_value = mat
    group.links.new(src.outputs[0], to_volume.inputs['Points'])
    group.links.new(weight.outputs['Attribute'], to_volume.inputs['Radius'])
    group.links.new(to_volume.outputs[0], assign.inputs[0])
    group.links.new(assign.outputs[0], dst.inputs[0])
    return group, radius


def cloud(spec, index, weights):
    group, radius = spec
    mesh = bpy.data.meshes.new(group.name)
    points = BASE+H*np.array(np.unravel_index(index, SHAPE)).T
    mesh.vertices.add(len(points))
    mesh.vertices.foreach_set('co', np.ascontiguousarray(points,'f').ravel())
    attribute(mesh,'radius',radius*np.cbrt(weights.astype('f')))
    mesh.update()
    obj = bpy.data.objects.new(group.name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.modifiers.new(group.name,'NODES').node_group = group
    return obj


def read_fields(root, run, frame):
    path = root/run.name
    info = json.loads((path/'source.json').read_text())
    meta = json.loads((run/'cache/stflip_meta.json').read_text())
    if info['cache'] != meta['cache_owner_id'] or not info['start'] <= frame <= info['end']:
        raise ValueError(f'Transport data do not match {run} frame {frame}')
    with np.load(path/f'{frame:06}.npz') as raw:
        return {k: raw[k] for k in ('keys','offset','cloud','mist','rock','wet','foam','height')}


class Optics:
    def __init__(self, root, materials, scene, layers, crossing, coupled):
        self.root = Path(root)
        self.coupled = coupled
        self.layers = layers
        self.cliff = scene.objects['Site'].data
        self.vertices = np.empty((len(self.cliff.vertices),3),'f')
        self.cliff.vertices.foreach_get('co',self.vertices.ravel())
        self.cliff.attributes.new('damp','FLOAT','POINT')
        for m in set(self.cliff.materials):
            wet_shader(m)
        for i in (0,1):
            water_shader(materials[i],lake=i==1,crossing=crossing,coupled=coupled)
        self.air = scattering('Entrained volume', 1.3, .22, .12, .33)
        self.mist = scattering('Mist', .44, .32, .16, .55)
        self.rock = np.empty(SHAPE,'f')

    def frame(self, run, frame, parent=None):
        self.data = read_fields(self.root,run,frame)
        self.index = frame
        self.rock.fill(0)
        if 'wet' in self.layers:
            self.rock.flat[self.data['rock']] = self.data['wet']/255.
            if parent:
                other = read_fields(self.root, *parent)
                tmp = np.zeros_like(self.rock)
                tmp.flat[other['rock']] = other['wet']/255.
                np.maximum(self.rock,tmp,out=self.rock)
        damp = sample(self.rock, ((self.vertices-BASE)/H).T)
        self.cliff.attributes['damp'].data.foreach_set('value', damp)

    def coordinates(self, obj, points, source=None):
        raw = self.data if source is None else read_fields(self.root,*source)
        frame = self.index if source is None else source[1]
        q = ((points-BASE)/H).T
        grid = np.zeros(SHAPE,'f')
        grid.flat[raw['keys']] = 1.
        w = np.maximum(sample(grid,q),.001)
        for j,key in enumerate(('rest_a','rest_b')):
            coords = points.astype('f',copy=True)
            if 'motion' in self.layers:
                for k in range(3):
                    grid.flat[raw['keys']] = raw['offset'][3*j+k]*.001
                    coords[:,k] += sample(grid,q)/w
            a = obj.data.attributes.new(key, 'FLOAT_VECTOR', 'POINT')
            a.data.foreach_set('vector',np.ascontiguousarray(coords).ravel())
        # B has full weight when A resets and vice versa.
        attribute(obj.data,'rest_mix',np.full(len(points),.5+.5*math.cos(2*math.pi*frame/PERIOD)))

    def lake(self, x, y):
        q = np.array([(x-BASE[0])/H,(y-BASE[1])/H])
        height = sample(self.data['height'],q)
        foam = sample(self.data['foam'],q) if 'foam' in self.layers else np.zeros_like(height)
        return height, foam

    def volumes(self, bubbles):
        if 'air' in self.layers and len(bubbles):
            rho = gaussian_filter(bins(cells(bubbles)),.9)
            idx = np.flatnonzero(rho>.07)
            if len(idx):
                yield cloud(self.air,idx,1-np.exp(-rho.flat[idx]*.31))
        if 'mist' in self.layers and len(self.data['cloud']):
            yield cloud(self.mist,self.data['cloud'],self.data['mist'])
