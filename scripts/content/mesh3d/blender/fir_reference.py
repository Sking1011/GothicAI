"""Render the entire spruce from the V4.5 voxel bake inputs, before LOD or packing.

    blender -b -t 6 --factory-startup --python-exit-code 1 -P fir_reference.py -- \
        SRC MATERIALS OUT [--slender] [--views whole side near macro] [--poses pose-0.f32 pose-1.f32]

Use OUTPUT/full and OUTPUT/materials/trees_fir from fir_needles.py --dynamic.
Each pose is the current tree_pose.comp palette in
rig order (three rows of four floats per bone, translations in centimetres).
"""
from __future__ import annotations

import argparse
import json
import math
import struct
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fir_nanite  # noqa: E402

# Engine centimetres to Blender metres. FIRG retains Blender's winding.
AXES = fir_nanite.engine_axes(np.eye(3)).T
VIEWS = {
    # Eye, target, vertical field of view, aspect ratio.
    'whole': ((1.5, -30., 1.7), (0., 0., 8.5), 38., .75),
    'side': ((30., 0., 1.7), (0., 0., 8.5), 38., .75),
    'back': ((0., 30., 1.7), (0., 0., 8.5), 38., .75),
    'above': ((-8., -8., 25.), (0., 0., 10.), 55., 1.),
    'near': ((0., -3., 1.7), (0., 0., 1.7), 67.5, 16 / 9),
    'edge': ((-2.3, -6.2, 1.7), (-.8, -3., 2.4), 49., 16 / 9),
    'bough': ((-1.7, -5.15, 1.93), (-.78, -4., 1.67), 38., 16 / 9),
    'macro': ((-1.01, -4.51, 1.77), (-.68, -4.25, 1.65), 20., 16 / 9),
}


def geometry(path, version):
    with path.open('rb') as stream:
        tag, rev, nv, nt = struct.unpack('<4sIII', stream.read(16))
        if (tag, rev) != (b'FIRG', version):
            raise ValueError(f'{path}: expected FIRG v{version}')
        vertices = np.fromfile(stream, fir_nanite.VERTEX, count=nv)
        faces = np.fromfile(stream, '<u4').reshape(-1, 4)
    if len(faces) != nt or not nt or faces[:, :3].max() >= nv:
        raise ValueError(f'{path}: invalid triangle table')
    return vertices, faces


def read_tree(src):
    bones = json.loads((src / 'geometry-rig.json').read_text())['bones']
    vertices, faces = geometry(src / 'dynamic.firg', 3)
    # Only material zero is wood. All other slots are one-based contour IDs.
    wood = faces[faces[:, 3] == 0, :3]
    bark = vertices[:wood.max() + 1].copy()
    rows = (src / 'instances.txt').read_text().splitlines()
    if not np.array_equal(np.unique(faces[:, 3]), np.arange(len(rows) + 1)):
        raise ValueError('Placement count does not match the crown')
    names, values = zip(*(line.split(maxsplit=1) for line in rows))
    data = np.loadtxt(values, ndmin=2)
    matrices = data[:, :12].reshape(-1, 3, 4)
    skin = data[:, 12:15].astype(int)
    if data.shape[1] != 16 or not np.isfinite(data).all() or np.any(np.linalg.det(matrices[:, :, :3]) <= 0):
        raise ValueError('Invalid shoot transformation')
    templates = {}
    for name in dict.fromkeys(names):
        shoots, triangles = geometry(src / name, 2)
        if np.any(triangles[:, 3] != 1):
            raise ValueError(f'{name}: unexpected material')
        templates[name] = shoots, triangles[:, :3]
    return bark, wood, templates, names, matrices, skin, len(bones)


def blend(pose, joints, weights):
    w = weights[:, None, None] / 255.
    return pose[joints[:, 0]] * w + pose[joints[:, 1]] * (1 - w)


def deform(bark, matrices, skin, pose):
    """Perform the same two-bone blend as visDeformTreeVertex, before the basis change."""
    wood = blend(pose, bark['bones'], bark['weight'])
    points = (wood[:, :, :3] @ bark['position'][:, :, None])[:, :, 0] + wood[:, :, 3]
    branches = blend(pose, skin[:, :2], skin[:, 2])
    placed = branches[:, :, :3] @ matrices
    placed[:, :, 3] += branches[:, :, 3]
    world = np.tile(np.eye(4), (len(placed), 1, 1))
    world[:, :3, :3] = AXES.T @ placed[:, :, :3] @ AXES
    world[:, :3, 3] = placed[:, :, 3] @ AXES / 100
    return points @ AXES / 100, world


def material(folder, name):
    import bpy

    twig = name == 'twigs'
    mat = bpy.data.materials.new(name)
    atlas = 'boughs' if twig else name
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    surface = nodes['Principled BSDF']

    def texture(kind):
        tex = nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(str(folder / f'{atlas}-{kind}.dds'), check_existing=True)
        if not tex.image.size[0]:
            raise ValueError(f'Cannot decode {tex.image.filepath}')
        if kind != 'albedo':
            tex.image.colorspace_settings.name = 'Non-Color'
        return tex

    colour = texture('albedo')
    links.new(colour.outputs['Color'], surface.inputs['Base Color'])
    if name == 'boughs':
        # Each needle has a single opaque colour sample. No cutout or sheet normal.
        colour.interpolation = 'Linear'
        surface.inputs['Roughness'].default_value = .64
        surface.inputs['Specular IOR Level'].default_value = .18
        surface.inputs['Subsurface Weight'].default_value = .18
        surface.inputs['Subsurface Scale'].default_value = .00042
        surface.inputs['Subsurface Radius'].default_value = (.7, 1., .42)
        # Needle microrelief follows the shoot in the wind.
        coords = nodes.new('ShaderNodeTexCoord')
        grain = nodes.new('ShaderNodeTexNoise')
        grain.inputs['Scale'].default_value = 540.
        grain.inputs['Detail'].default_value = 3.
        links.new(coords.outputs['Object'], grain.inputs['Vector'])
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Distance'].default_value = .00026
        links.new(grain.outputs['Fac'], bump.inputs['Height'])
        links.new(bump.outputs['Normal'], surface.inputs['Normal'])
    else:
        if twig:
            surface.inputs['Specular IOR Level'].default_value = .23
        roughness = nodes.new('ShaderNodeSeparateColor')
        links.new(texture('orm').outputs[0], roughness.inputs[0])
        links.new(roughness.outputs[1], surface.inputs['Roughness'])
        # Decode the game's DXT5nm (X in alpha, inverted Y in green).
        normal = texture('normal')
        packed = normal.image
        packed.alpha_mode = 'CHANNEL_PACKED'
        pixels = np.empty((packed.size[1], packed.size[0], 4), np.float32)
        packed.pixels.foreach_get(pixels.ravel())
        pixels[..., 0] = pixels[..., 3]
        pixels[..., 1] = 1 - pixels[..., 1]
        z2 = 1 - np.sum((2 * pixels[..., :2] - 1) ** 2, axis=2)
        pixels[..., 2] = .5 + .5 * np.sqrt(np.maximum(0, z2))
        pixels[..., 3] = 1
        image = bpy.data.images.new(name + ' tangent normals', *packed.size)
        image.colorspace_settings.name = 'Non-Color'
        image.pixels.foreach_set(pixels.ravel())
        image.pack()
        normal.image = image
        bump = nodes.new('ShaderNodeNormalMap')
        links.new(normal.outputs[0], bump.inputs['Color'])
        links.new(bump.outputs[0], surface.inputs['Normal'])
    return mat


def mesh(name, vertices, triangles, mat, twig=None):
    import bpy

    data = bpy.data.meshes.new(name)
    data.vertices.add(len(vertices))
    data.vertices.foreach_set('co', (vertices['position'] @ AXES / 100).astype('f').ravel())
    data.loops.add(triangles.size)
    data.loops.foreach_set('vertex_index', triangles.astype('i').ravel())
    data.polygons.add(len(triangles))
    data.polygons.foreach_set('loop_start', np.arange(0, triangles.size, 3, dtype='i'))
    data.polygons.foreach_set('use_smooth', np.ones(len(triangles), bool))
    data.update(calc_edges=True)
    uv = vertices['uv'][triangles.ravel()]
    uv[:, 1] = 1 - uv[:, 1]
    data.uv_layers.new().data.foreach_set('uv', uv.ravel())
    data.materials.append(mat)
    if twig is not None:
        # Needles retain a single palette sample. Only woody tubes have a UV chart.
        data.materials.append(twig)
        chart = np.any(uv.reshape(-1, 3, 2) != uv[::3, None], axis=(1, 2))
        data.polygons.foreach_set('material_index', chart.astype('i'))
    return data


def setup(args):
    import bpy
    from mathutils import Vector
    import fir_views

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = args.samples
    scene.cycles.max_bounces = 4
    scene.cycles.use_denoising = True
    layer = scene.view_layers[0]
    layer.cycles.denoising_store_passes = True
    layer.use_pass_z = True
    layer.use_pass_object_index = True
    scene.render.use_persistent_data = True
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = 1.5
    if sys.platform == 'darwin':
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'METAL'
        prefs.get_devices()
        for dev in prefs.devices:
            dev.use = dev.type == 'METAL'
        if any(dev.use for dev in prefs.devices):
            scene.cycles.device = 'GPU'

    scene.world = bpy.data.worlds.new('Sky')
    scene.world.use_nodes = True
    nodes = scene.world.node_tree.nodes
    sky = nodes.new('ShaderNodeTexSky')
    sky.sky_type = 'HOSEK_WILKIE'
    sky.sun_direction = Vector((-.48, -.72, .56)).normalized()
    scene.world.node_tree.links.new(sky.outputs[0], nodes['Background'].inputs['Color'])
    nodes['Background'].inputs['Strength'].default_value = 3.5
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy, sun.data.angle, sun.data.color = 9., math.radians(.55), (1., .91, .76)
    sun.rotation_euler = (-sky.sun_direction).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=600)
    bpy.context.object.data.materials.append(fir_views.flat('Meadow', fir_views.GRASS))
    cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.clip_start = .005
    return scene


def main():
    import bpy
    from mathutils import Matrix, Vector

    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('src', 'materials', 'out'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--views', nargs='+', choices=VIEWS, default=list(VIEWS))
    parser.add_argument('--poses', nargs='+', type=Path, default=[None])
    parser.add_argument('--slender', action='store_true', help='Reshape legacy wide needles only (before the split bake)')
    parser.add_argument('--height', type=int, default=1080)
    parser.add_argument('--samples', type=int, default=32)
    parser.add_argument('--blend', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    args.out.mkdir(parents=True, exist_ok=True)
    scene = setup(args)
    bark, faces, templates, names, matrices, skin, count = read_tree(args.src)
    if args.slender:
        templates = {name: fir_nanite.slender_needles(*part) for name, part in templates.items()}
    crown = material(args.materials, 'boughs')
    twig = material(args.materials, 'twigs')
    meshes = {k: mesh(k, v, f, crown, twig) for k, (v, f) in templates.items()}
    wood = mesh('Wood', bark, faces, material(args.materials, 'bark'))
    trunk = bpy.data.objects.new('Spruce A', wood)
    trunk.pass_index = 1
    scene.collection.objects.link(trunk)
    objects = []
    for i, name in enumerate(names):
        obj = bpy.data.objects.new(f'Shoot {i+1}', meshes[name])
        obj.pass_index = i + 2
        obj.parent = trunk
        scene.collection.objects.link(obj)
        objects.append(obj)
    total = sum(len(templates[k][1]) for k in names)
    print(f'{len(meshes)} templates, {len(objects)} shoots, {total} crown triangles, {len(faces)} wood', flush=True)
    for path in args.poses:
        pose = np.tile(np.eye(3, 4), (count, 1, 1))
        if path:
            pose = np.fromfile(path, '<f4').reshape(count, 3, 4)
            if not np.isfinite(pose).all():
                raise ValueError(f'{path}: invalid pose')
        points, transforms = deform(bark, matrices, skin, pose)
        if not 17 < points[:, 2].max() < 19 or points[:, 2].min() < -1:
            raise ValueError('Spruce A must stand upright in metres')
        wood.vertices.foreach_set('co', points.astype('f').ravel())
        wood.update()
        for obj, transform in zip(objects, transforms):
            # matrix_world decomposes into TRS and drops shear on bent shoots.
            obj.matrix_parent_inverse = Matrix(transform)
        bpy.context.view_layer.update()
        error = np.max(np.abs(np.array([o.matrix_world for o in objects]) - transforms))
        if error > .00001:
            raise ValueError(f'Shoot matrix error {error}')
        for view in args.views:
            eye, target, angle, aspect = VIEWS[view]
            cam = scene.camera
            cam.location = eye
            cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
            cam.data.angle_y = math.radians(angle)
            scene.render.resolution_x = round(args.height * aspect)
            scene.render.resolution_y = args.height
            key = view + ('-' + path.stem if path else '')
            # Keep the noisy linear image, depth and placement IDs separate from the display PNG.
            scene.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'
            scene.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'
            scene.render.image_settings.color_depth = '32'
            scene.render.filepath = str((args.out / f'{key}.exr').resolve())
            start = time.perf_counter()
            bpy.ops.render.render(write_still=True)
            scene.render.image_settings.media_type = 'IMAGE'
            scene.render.image_settings.file_format = 'PNG'
            scene.render.image_settings.color_depth = '8'
            bpy.data.images['Render Result'].save_render(str((args.out / f'{key}.png').resolve()))
            print(f'{key}: {time.perf_counter() - start:.2f} s, max matrix error {error:.3g}', flush=True)
    if args.blend:
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str((args.out / 'spruce-a.blend').resolve()))


if __name__ == '__main__':
    main()
