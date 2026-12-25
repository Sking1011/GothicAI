"""Interactive, position-only world editing in Blender. See docs/remaster-pipeline.md."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import time

import bpy
from mathutils import Matrix, Vector
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chunk_canon
import chunk_glb
import world_census
import world_classes
import world_region
import world_reseat

# Gothic and the converted GLB use centimetres. Keep that precision in Edit Mode.
GOTHIC = Matrix(((-1, 0, 0), (0, 0, -1), (0, 1, 0)))
GLTF = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], dtype=np.float32)


def sources(base, content, region):
    world, (x0, z0, x1, z1) = world_region.parse_region(region)
    files = world_census.chunk_files(base, world, content)
    selected = [f for f in files if x0 <= f.coords[0] <= x1 and z0 <= f.coords[1] <= z1]
    if not selected:
        raise ValueError(f'No cells in {region}')
    if any(f.path.name != f.name+'.glb' or f.path.parent.name != 'chunks' for f in selected):
        raise ValueError('Expected chunks/<x>_<z>.glb')
    neighbours = [f for f in files if f not in selected and
                  x0-1 <= f.coords[0] <= x1+1 and z0-1 <= f.coords[1] <= z1+1]
    inputs = [f.path for f in selected+neighbours]
    for root in (base, content):
        folder = root/'worlds'/world
        inputs.extend(p for p in (folder/'scene.json', folder/'world.json') if p.is_file())
        inputs.extend(sorted((folder/'vobs.d').glob('*.json')))
    digest = hashlib.sha256()
    for path in inputs:
        digest.update(path.name.encode())
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return world, selected, neighbours, digest.hexdigest()


def collection(name):
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


def materials(base):
    textures = base/'textures'
    index = json.loads((textures/'textures.json').read_text())['textures']
    cache = {}

    def get(row):
        name = row['name']
        if name in cache:
            return cache[name]
        mat = cache[name] = bpy.data.materials.new(name)
        kind = world_classes.material_class(name, row.get('group'))
        mat['class'] = kind
        if kind == 'water' or name.startswith('OWN_WFALL'):
            mat.diffuse_color = (.065, .38, .52, 1)
        else:
            mat.diffuse_color = [max(.02, (x/255)**2.2) for x in row.get('color', [150]*3)[:3]]+[1.]
            tex = Path(row.get('texture') or name).stem.upper()
            if tex in index and (textures/index[tex]).is_file():
                if mat.node_tree is None:
                    mat.use_nodes = True
                nodes = mat.node_tree.nodes
                image = nodes.new('ShaderNodeTexImage')
                image.image = bpy.data.images.load(str(textures/index[tex]), check_existing=True)
                mat.node_tree.links.new(image.outputs['Color'], nodes.get('Principled BSDF').inputs['Base Color'])
                nodes.active = image
        return mat
    return get


def geometry(name, points, faces, slots, get_material):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points.tolist(), [], faces.tolist())
    slots = list(slots)
    for row, _ in slots:
        mesh.materials.append(get_material(row))
    indices = np.repeat(np.arange(len(slots), dtype='i4'), [len(uv) for _, uv in slots])
    mesh.polygons.foreach_set('material_index', indices)
    values = np.concatenate([uv for _, uv in slots]).reshape(-1, 2)
    values[:, 1] = 1-values[:, 1]
    mesh.uv_layers.new().data.foreach_set('uv', values.ravel())
    mesh.update()
    return mesh


def signature(mesh, positions=False):
    """Reject topology edits, material reassignment and changes to a VOB's local mesh."""
    h = hashlib.sha256()
    for seq, field, size, dtype in ((mesh.loops, 'vertex_index', 1, 'i4'),
                                    (mesh.polygons, 'material_index', 1, 'i4'),
                                    (mesh.uv_layers[0].data, 'uv', 2, 'f4')):
        values = np.empty(len(seq)*size, dtype=dtype)
        seq.foreach_get(field, values)
        h.update(values.tobytes())
    h.update(str((len(mesh.vertices), len(mesh.edges), [m.name for m in mesh.materials])).encode())
    if positions:
        h.update(coords(mesh).tobytes())
    return h.hexdigest()


def coords(mesh):
    points = np.empty(3*len(mesh.vertices), 'f4')
    mesh.vertices.foreach_get('co', points)
    return points.reshape(-1, 3)


def firs(obj):
    """Each fir is a detached trunk with several disconnected tiers of branches."""
    links, trunks = {}, set()
    for face in obj.data.polygons:
        material = obj.data.materials[face.material_index].name
        if material not in ('NW_NATURE_TREE_NEEDLE_03', 'NW_NATURE_BARK_02'):
            continue
        if material == 'NW_NATURE_BARK_02':
            trunks.update(face.vertices)
        for i in face.vertices:
            links.setdefault(i, set()).update(face.vertices)
    points = coords(obj.data)
    islands = []
    while links:
        seen, todo = set(), {next(iter(links))}
        while todo:
            i = todo.pop()
            seen.add(i)
            todo.update(links.pop(i)-seen)
        islands.append((points[list(seen), :2].mean(0), seen))
    for center, trunk in islands:
        if not trunk & trunks:
            continue
        group = set().union(*(ids for p, ids in islands if np.linalg.norm(p-center) < 60))
        if len(group) in (49, 86) and group & trunks == trunk:
            obj.vertex_groups.new(name=f'Fir {round(-center[0])}, {round(-center[1])}').add(list(group), 1., 'REPLACE')


def terrain(files, neighbours, get_material, recorded):
    parts = [p for f in files for p in chunk_glb.read_chunk(f.path).primitives]
    points, inverse = np.unique(np.concatenate([p.positions for p in parts]).reshape(-1, 3),
                                axis=0, return_inverse=True)
    faces = inverse.reshape(-1, 3)
    # Show each triangle once. Export uses the original corner stream including hidden duplicates.
    ordered = np.sort(faces, axis=1)
    keep = np.zeros(len(faces), bool)
    keep[np.unique(ordered, axis=0, return_index=True)[1]] = True
    keep &= np.all(np.diff(ordered, axis=1) != 0, axis=1)
    slots, offset = [], 0
    for p in parts:
        mask = keep[offset:offset+len(p.positions)]
        if recorded and p.material['name'].startswith('OWN_WFALL_XARDAS_') and 'BOWL' not in p.material['name']:
            mask[:] = False
        if mask.any():
            slots.append((p.material, p.uvs[mask]))
        offset += len(mask)
    mesh = geometry('Landscape', points@GLTF.T, faces[keep], slots, get_material)
    obj = bpy.data.objects.new('Landscape', mesh)
    collection('01 · Landscape').objects.link(obj)
    obj.lock_location = obj.lock_rotation = obj.lock_scale = (True,)*3
    original = mesh.attributes.new('gothic_source', 'FLOAT_VECTOR', 'POINT')
    original.data.foreach_set('vector', points.ravel())
    obj['shape'] = signature(mesh)
    obj['source'] = hashlib.sha256(points.tobytes()).hexdigest()
    shared = set()
    for f in neighbours:
        shared.update(map(tuple, chunk_glb.read_chunk(f.path).corners()[0]))
    border = [i for i, p in enumerate(points) if tuple(p) in shared]
    obj.vertex_groups.new(name='Outer boundary').add(border, 1., 'REPLACE')
    obj['border'] = border
    firs(obj)
    return obj


def objects(base, content, world, cells, get_material):
    nodes, _, removed, _, _, layers = world_reseat.load_vob_state(base, world, content, None)
    if any(row['rejected'] for row in layers):
        raise ValueError('A VOB layer was rejected. Check the source content.')
    rules = world_reseat.load_movable_rules()
    group, meshes = collection('02 · Static objects'), {}
    for key, node in nodes.items():
        name = node.visual_name.upper()
        if (key in removed or not node.show_visual or not name.endswith(world_reseat.MESH_EXTS)
                or world_census.vob_chunk(node) not in cells or node.children
                or world_reseat.save_bound_reason(node, removed, rules)):
            continue
        path = base/'meshes'/(Path(name).stem+'.glb')
        rotation, _, error = world_reseat.prepare_rotation(node.rotation)
        if error or not path.is_file():
            continue
        if name not in meshes:
            parts = chunk_glb.read_chunk(path).primitives
            points = np.concatenate([p.positions for p in parts]).reshape(-1, 3)
            mesh = geometry(name, points@GLTF.T, np.arange(len(points)).reshape(-1, 3),
                            [(p.material, p.uvs) for p in parts], get_material)
            mesh['shape'] = signature(mesh, True)
            meshes[name] = mesh
        obj = bpy.data.objects.new(f'{key} · {name}', meshes[name])
        group.objects.link(obj)
        obj.location = GOTHIC @ Vector(node.position)
        obj.rotation_euler = (GOTHIC @ Matrix(rotation) @ GOTHIC.transposed()).to_euler()
        obj.lock_scale = (True,)*3
        obj['vob_id'] = key
    bpy.context.view_layer.update()
    for obj in group.objects:
        obj['rest'] = [v for row in obj.matrix_world for v in row]
    return sorted(o['vob_id'] for o in group.objects)


def waterfall(folder, get_material):
    path = folder/'waterfall-streams.json'
    if not path.is_file():
        return False
    data = json.loads(path.read_text())
    if not data.get('surface'):
        return False
    n, t = data['surface'][0]
    with path.with_suffix('.surface').open('rb') as src:
        p = np.fromfile(src, 'u1', 12*n).reshape(n, 12)[:, :6].copy().view('<i2')+data['pool'][:3]
        faces = np.fromfile(src, '<u2', 3*t).reshape(t, 3)
    mesh = bpy.data.meshes.new('Recorded water')
    mesh.from_pydata((p[:, [0, 2, 1]]*[-1, -1, 1]).tolist(), [], faces.tolist())
    mesh.materials.append(get_material({'name': 'Recorded water', 'group': 5}))
    obj = bpy.data.objects.new('ST-FLIP · first frame', mesh)
    obj.hide_select = True
    obj['reference'] = True
    collection('03 · Water reference').objects.link(obj)
    return True


def changes(scene, *, landscape_mesh=None):
    land = scene.objects.get('Landscape')
    if land is None or 'shape' not in land or land.matrix_world != Matrix.Identity(4):
        raise ValueError('Keep Landscape in place. Move vertices in Edit Mode.')
    mesh = land.data if landscape_mesh is None else landscape_mesh
    if (land.modifiers or mesh.shape_keys or not mesh.uv_layers or 'gothic_source' not in mesh.attributes
            or signature(mesh) != land['shape']):
        raise ValueError('Landscape topology, materials or UVs changed. Undo or reopen the project.')
    src = np.empty(len(mesh.vertices)*3, 'f4')
    mesh.attributes['gothic_source'].data.foreach_get('vector', src)
    if hashlib.sha256(src.tobytes()).hexdigest() != land['source']:
        raise ValueError('Original vertex mapping changed. Reopen the project.')
    src = src.reshape(-1, 3)
    dst = coords(mesh)@GLTF
    unchanged = np.all(np.abs(dst-src) <= chunk_canon.POSITION_CM, axis=1)
    moved = np.flatnonzero(~unchanged)
    dst[unchanged] = src[unchanged]
    if not np.isfinite(dst).all() or len(np.unique(dst, axis=0)) != len(dst):
        raise ValueError('Invalid or overlapping vertices')
    locked = set(land['border']).intersection(moved)
    if locked:
        raise ValueError(f'Vertex {min(locked)} is shared with another region. Undo or open a larger region.')
    positions = {tuple(src[i]): dst[i] for i in moved}
    layer = {'format': 1, 'move': [], 'add': []}
    seen = []
    for obj in scene.objects:
        if obj == land or obj.get('reference'):
            continue
        if 'vob_id' not in obj or obj.type != 'MESH':
            raise ValueError(f'Unsupported object {obj.name}. Use Place Copy for new objects.')
        if (obj.modifiers or obj.parent or obj.data.shape_keys or not obj.data.uv_layers
                or signature(obj.data, True) != obj.data.get('shape')):
            raise ValueError(f'{obj.name}: only object translation and rotation are supported')
        matrix = obj.matrix_world
        if not obj.get('placed'):
            seen.append(obj['vob_id'])
            if np.allclose(np.array(matrix).ravel(), obj['rest'], atol=.00001, rtol=0):
                continue
        rotation = GOTHIC.transposed() @ matrix.to_3x3() @ GOTHIC
        rot, adjusted, error = world_reseat.prepare_rotation([list(row) for row in rotation])
        if error or adjusted:
            raise ValueError(f'{obj.name}: scale and shear are unsupported')
        transform = {'position': list(GOTHIC.transposed() @ matrix.translation), 'rotation': rot}
        if obj.get('placed'):
            layer['add'].append(dict(transform, kind='mesh', visual=obj.data.name,
                                     key=obj['placed'], collision=obj['collision']))
        else:
            layer['move'].append(dict(transform, key=obj['vob_id']))
    if sorted(seen) != list(scene['vobs']):
        raise ValueError('Existing VOB deleted or duplicated. Undo and use Place Copy instead.')
    return positions, layer


def inherit(content, out, world, changed):
    """Reuse read-only content, never write through an inherited link or carry stale cooked data."""
    def link(folder, skip):
        src, dest = content/folder, out/folder
        dest.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            for path in src.iterdir():
                if path.name not in skip:
                    (dest/path.name).symlink_to(path, target_is_directory=path.is_dir())

    root = Path('worlds')/world
    link(Path(), {'worlds'})
    link(Path('worlds'), {world})
    link(root, {'chunks', 'vobs.d', 'chunks.wci', 'cloth.wcl', 'fartiles.wft', 'collision.wcol'})
    link(root/'vobs.d', set())
    link(root/'chunks', changed | {p.name for p in (content/root/'chunks').glob('*.wcb')})


def export(scene, base, content, project, converter):
    world, files, _, digest = sources(base, content, scene['region'])
    if digest != scene['source_digest']:
        raise ValueError('Source region changed. Open a new project before editing this version.')
    moves, layer = changes(scene)
    root = Path('worlds')/world
    with tempfile.TemporaryDirectory(dir=project) as tmp:
        output = Path(tmp)/'content'
        folder = output/root
        (folder/'chunks').mkdir(parents=True)
        changed = set()
        for cell in files if moves else []:
            target = folder/'chunks'/cell.path.name
            if not chunk_canon.move_positions(cell.path, target, moves):
                continue
            changed.add(target.name)
            # The source position map is injective, so open edges follow the same
            # vertices, including generated vertices without a Gothic vertex ID.
            index = content/'materials/materials.json'
            check = chunk_glb.check(cell.path, target, shared=set(), judge_open_edges=False,
                                    world_json=base/root/'world.json',
                                    material_indexes=[index] if index.is_file() else [])
            if not check.ok:
                raise ValueError(check.problems[0])
        if moves and not changed:
            raise ValueError('No matching source vertices')
        inherit(content, output, world, changed)
        if layer['move'] or layer['add']:
            path = folder/'vobs.d'/'zz-world-editor.json'
            if path.is_symlink() or path.exists():
                raise ValueError(f'{path.name} already exists in the source content')
            path.write_text(json.dumps(layer, allow_nan=False, indent=1)+'\n')
            ok, reason = world_reseat.verify_layer(base, world, path, content, converter)
            if not ok:
                raise ValueError(reason)
        version = project/datetime.now().strftime('preview-%Y%m%d-%H%M%S-%f')
        latest = project/'latest'
        if latest.exists() and not latest.is_symlink():
            raise ValueError(f'Expected a preview link at {latest}')
        output.rename(version)
        link = Path(tmp)/'latest'
        link.symlink_to(version.name, target_is_directory=True)
        link.replace(latest)
    return f'{len(moves)} vertices, {len(layer["move"])} moved, {len(layer["add"])} added'


def focus(point, distance):
    for area in bpy.context.window_manager.windows[0].screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active.region_3d
            view.view_location = point
            view.view_distance = distance
            view.view_rotation = Vector((.32, .88, -.8)).to_track_quat('-Z', 'Y')
            view.view_perspective = 'PERSP'


def setup(base, content, region):
    world, files, neighbours, digest = sources(base, content, region)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = .01
    scene['region'] = region
    scene['source_digest'] = digest
    cells = {f.coords for f in files}
    get_material = materials(base)
    recorded = False
    info = content/'worlds'/world/'waterfall-streams.json'
    if info.exists():
        pool = json.loads(info.read_text()).get('pool')
        if pool and (int(pool[0]//6400), int(pool[2]//6400)) in cells:
            recorded = waterfall(info.parent, get_material)
    land = terrain(files, neighbours, get_material, recorded)
    scene['vobs'] = objects(base, content, world, cells, get_material)
    for area in bpy.context.window_manager.windows[0].screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.clip_start, space.clip_end = 3, 100000
            space.shading.color_type = 'TEXTURE'
            space.shading.show_cavity = True
            space.overlay.show_floor = False
            space.overlay.show_axis_x = space.overlay.show_axis_y = False
    if recorded:
        water = next(obj for obj in scene.objects if obj.get('reference'))
        center = np.mean(coords(water.data), axis=0)
        center[2] = max(v.co.z for v in water.data.vertices)
        focus(center, 3600)
    else:
        focus(np.mean(coords(land.data), axis=0), 6200)


def activate(obj):
    if bpy.context.mode != 'OBJECT':
        bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)


class GOTHIC_OT_land(bpy.types.Operator):
    bl_idname = 'gothic.land'
    bl_label = 'Edit landscape'
    bl_options = {'UNDO'}
    part: bpy.props.StringProperty()

    def execute(self, context):
        obj = context.scene.objects['Landscape']
        activate(obj)
        if self.part == 'all':
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.reveal(select=False)
            bpy.ops.mesh.select_all(action='DESELECT')
            return {'FINISHED'}
        mesh = obj.data
        selected = set()
        if self.part == 'fir':
            hits = {g.group for v in mesh.vertices if v.select for g in v.groups
                    if obj.vertex_groups[g.group].name.startswith('Fir ')}
            if len(hits) != 1:
                self.report({'ERROR'}, 'Select one vertex or face of a fir in Edit Mode')
                bpy.ops.object.mode_set(mode='EDIT')
                return {'CANCELLED'}
            selected = {v.index for v in mesh.vertices if any(g.group in hits for g in v.groups)}
        else:
            for face in mesh.polygons:
                if mesh.materials[face.material_index].get('class') == self.part:
                    selected.update(face.vertices)
        if not selected:
            self.report({'ERROR'}, 'No matching vertices here')
            return {'CANCELLED'}
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.reveal(select=False)
        bpy.ops.mesh.select_mode(type='VERT')
        bpy.ops.mesh.select_all(action='DESELECT')
        bpy.ops.object.mode_set(mode='OBJECT')
        for v in mesh.vertices:
            v.select = v.index in selected
        bpy.ops.object.mode_set(mode='EDIT')
        if self.part == 'fir':
            context.scene.tool_settings.use_proportional_edit = False
        else:
            bpy.ops.mesh.hide(unselected=True)
            bpy.ops.mesh.select_all(action='DESELECT')
        return {'FINISHED'}


class GOTHIC_OT_place(bpy.types.Operator):
    bl_idname = 'gothic.place'
    bl_label = 'Place Copy at Cursor'
    bl_options = {'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT' and context.object is not None and 'vob_id' in context.object

    def execute(self, context):
        obj = context.object.copy()
        context.object.users_collection[0].objects.link(obj)
        obj['placed'] = 'editor-'+datetime.now().strftime('%Y%m%d%H%M%S%f')
        obj['collision'] = 'mesh' if context.scene.editor_collision else 'none'
        obj.location = context.scene.cursor.location
        activate(obj)
        return {'FINISHED'}


class GOTHIC_OT_ground(bpy.types.Operator):
    bl_idname = 'gothic.ground'
    bl_label = 'Set on Ground'
    bl_options = {'UNDO'}

    @classmethod
    def poll(cls, context):
        return GOTHIC_OT_place.poll(context)

    def execute(self, context):
        obj = context.object
        bottom = min((obj.matrix_world @ v.co).z for v in obj.data.vertices)
        start = Vector((obj.location.x, obj.location.y, max(bottom+200, obj.location.z+100)))
        hit, p, _, _ = context.scene.objects['Landscape'].ray_cast(start, (0, 0, -1))
        if not hit:
            self.report({'ERROR'}, 'No surface under this object')
            return {'CANCELLED'}
        obj.location.z += p.z-bottom
        return {'FINISHED'}


def queue_save(_=None):
    global backup_error
    try:
        storage.capture()
        backup_error = ''
    except Exception as exc:
        backup_error = str(exc)
        print(f'World snapshot failed: {exc}', flush=True)


def backup_status(ui):
    from world_store import read
    path = storage.state/'status.json'
    pending = len(list(storage.pending.glob('*.json')))
    info = read(path) if path.exists() else {}
    stamp = time.strftime('%d.%m %H:%M', time.localtime(info['last'])) if info.get('last') else '—'
    row = ui.row()
    row.alert = bool(backup_error or info.get('error'))
    row.label(text=f'NAS · {stamp} · в очереди {pending}', icon='ERROR' if row.alert else 'DISK_DRIVE')
    if row.alert:
        ui.label(text='Ошибка копирования · см. журнал', icon='ERROR')


class GOTHIC_OT_export(bpy.types.Operator):
    bl_idname = 'gothic.preview'
    bl_label = 'Export Preview'

    def execute(self, context):
        if context.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')
        try:
            result = export(context.scene, args.base, args.content, storage.previews if storage else args.project, args.converter)
        except (RuntimeError, ValueError, OSError, KeyError) as err:
            self.report({'ERROR'}, str(err))
            return {'CANCELLED'}
        if storage:
            queue_save()
        context.scene['last_preview'] = result
        self.report({'INFO'}, result)
        return {'FINISHED'}


class GOTHIC_PT_world(bpy.types.Panel):
    bl_label = 'Gothic · Мир'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Tool'
    bl_order = -1

    @classmethod
    def poll(cls, context):
        return 'region' in context.scene and 'source_digest' in context.scene

    def draw(self, context):
        ui = self.layout
        ui.label(text=context.scene['region'], icon='WORLD')
        if storage:
            backup_status(ui)
        if args.live:
            import world_live_bpy
            world_live_bpy.draw(ui)
        box = ui.box()
        box.label(text='Рельеф и вода', icon='MESH_GRID')
        box.operator('gothic.land', text='Редактировать весь участок', icon='EDITMODE_HLT').part = 'all'
        row = box.row(align=True)
        for part, title in [('ground', 'Земля'), ('rock', 'Скалы'), ('water', 'Вода')]:
            row.operator('gothic.land', text=title).part = part
        box.label(text='G — двигать · O — плавная правка')
        box.label(text='Tab — режим объектов')
        box.operator('gothic.land', text='Выделить ель целиком', icon='OUTLINER_OB_CURVES').part = 'fir'
        box = ui.box()
        box.label(text='Объекты', icon='OBJECT_DATA')
        box.label(text='Shift + ПКМ — поставить курсор')
        box.prop(context.scene, 'editor_collision', text='Коллизия новой копии')
        box.operator('gothic.place', text='Копия в точку курсора', icon='DUPLICATE')
        box.operator('gothic.ground', text='Опустить на поверхность', icon='SNAP_FACE')
        ui.operator('wm.save_mainfile', text='Сохранить проект', icon='FILE_BLEND')
        ui.operator('gothic.preview', text='Выгрузить для игры', icon='EXPORT')
        if context.scene.get('last_preview'):
            ui.label(text=context.scene['last_preview'])


def main():
    global args, storage, backup_error, project_lock
    storage, backup_error = None, ""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--region', required=True)
    cli.add_argument('--base', required=True, type=Path)
    cli.add_argument('--content', required=True, type=Path)
    cli.add_argument('--project', required=True, type=Path)
    cli.add_argument('--converter', type=Path)
    cli.add_argument('--live', action='store_true', help='Accept local Codex edits in the open project')
    args = cli.parse_args(sys.argv[sys.argv.index('--')+1:])
    args.base = world_census.resolve_base(str(args.base.resolve()))
    args.content = args.content.resolve(strict=True)
    args.project = args.project.resolve()
    if args.project.is_relative_to(args.content) or args.project.is_relative_to(args.base):
        raise ValueError('Keep the editor project outside the source data')
    args.project.mkdir(parents=True, exist_ok=True)
    if (args.project/'project.json').exists():
        from world_store import WorldStore, exclusive
        storage = WorldStore(args.project.parents[1])
        if storage.project != args.project or storage.content != args.content:
            raise ValueError('Use the configured world project and source content')
        project_lock = exclusive(storage.state/'editor.lock', wait=False)
        project_lock.__enter__()
    if args.live:
        if bpy.app.background:
            raise ValueError('Live editing requires the Blender UI')
        from world_live import Mailbox
        mailbox = Mailbox(args.project)
    path = args.project/'world.blend'
    if path.exists():
        bpy.ops.wm.open_mainfile(filepath=str(path))
        if bpy.context.scene.get('region') != args.region:
            raise ValueError('Use a separate project directory for each region')
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        setup(args.base, args.content, args.region)
        bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
    for cls in (GOTHIC_OT_land, GOTHIC_OT_place, GOTHIC_OT_ground, GOTHIC_OT_export, GOTHIC_PT_world):
        bpy.utils.register_class(cls)
    bpy.types.Scene.editor_collision = bpy.props.BoolProperty(default=False)
    if storage:
        if bpy.app.version_string != storage.config['tools']['blender']:
            raise ValueError('This project requires the pinned Blender version')
        bpy.app.handlers.save_post.append(queue_save)
        bpy.app.handlers.load_pre.append(lambda _: project_lock.__exit__(None, None, None))
    if args.live:
        import world_live_bpy
        world_live_bpy.start(mailbox, coords, changes)
    if not bpy.app.background:
        bpy.context.preferences.view.show_splash = False
        bpy.app.timers.register(open_panel, first_interval=.5)


def open_panel():
    window = bpy.context.window_manager.windows[0]
    for area in window.screen.areas:
        if area.type == 'VIEW_3D':
            with bpy.context.temp_override(window=window, area=area):
                area.spaces.active.show_region_ui = True


if __name__ == '__main__':
    main()
