"""Main-thread end of the optional local world editor bridge."""
import hashlib
import json
import math
from pathlib import Path
from types import SimpleNamespace
import uuid

import bmesh
import bpy
import numpy as np
from mathutils import Vector


def snapshot(ctx, full=False):
    land = ctx.scene.objects['Landscape']
    if land.mode == 'EDIT':
        land.update_from_editmode()
    mesh = land.data
    points = live.coords(mesh)
    selected = []
    if land.mode == 'EDIT':
        mask = np.empty(len(points), '?')
        mesh.vertices.foreach_get('select', mask)
        selected = np.flatnonzero(mask)
    objects = [dict(name=o.name, location=list(o.location), rotation=list(o.rotation_euler),
                    id=o.get('placed', o['vob_id'])) for o in ctx.scene.objects if 'vob_id' in o]
    firs = {g.index: [] for g in land.vertex_groups if g.name.startswith('Fir ')}
    for v in mesh.vertices:
        for member in v.groups:
            if member.group in firs:
                firs[member.group].append(v.index)
    state = dict(region=ctx.scene['region'], mode=ctx.mode, cursor=list(ctx.scene.cursor.location),
                 active=ctx.object.name if ctx.object else None, selected=[o.name for o in ctx.selected_objects],
                 vertices=[[int(i), *points[i].tolist()] for i in selected],
                 objects=objects, firs={land.vertex_groups[i].name: ids for i, ids in firs.items()},
                 border=list(land['border']), collision=ctx.scene.editor_collision)
    digest = hashlib.sha256(f'{live.channel.session}/{live.generation}'.encode())
    digest.update(points.tobytes())
    digest.update(json.dumps(state, allow_nan=False).encode())
    state['revision'] = digest.hexdigest()
    if full:
        state.update(points=points.tolist(), faces=[[*p.vertices, p.material_index] for p in mesh.polygons],
                     materials=[dict(name=m.name, kind=m.get('class')) for m in mesh.materials])
    return state


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value) or abs(value) > 100000:
        raise ValueError('Expected a finite number within +/-100000')
    return value


def delta(values):
    x, y, z = values
    return Vector((number(x), number(y), number(z)))


def apply(ctx, body):
    if body.keys() - {'revision', 'label', 'vertices', 'objects'}:
        raise ValueError('Unknown edit field')
    label = body['label']
    if not isinstance(label, str) or not label.strip() or len(label) > 80 or not label.isprintable():
        raise ValueError('Expected a short edit label')
    land = ctx.scene.objects['Landscape']
    editing = ctx.mode == 'EDIT_MESH' and ctx.object == land and len(ctx.objects_in_mode) == 1
    if ctx.mode != 'OBJECT' and not (editing and 'objects' not in body):
        raise ValueError('Use Object Mode or edit Landscape alone for vertex edits')
    if body['revision'] != snapshot(ctx)['revision']:
        raise ValueError('Scene changed. Inspect again before editing.')
    mesh = land.data
    verts = mesh.vertices
    if editing:
        verts = bmesh.from_edit_mesh(mesh).verts
        verts.ensure_lookup_table()
    moves, transforms = {}, {}
    locked = set(land['border'])
    for i, x, y, z in body.get('vertices', []):
        if type(i) is not int or not 0 <= i < len(verts) or i in locked or i in moves:
            raise ValueError(f'Invalid, repeated or protected vertex {i}')
        moves[i] = (verts[i].co.copy(), delta([x, y, z]))
    for row in body.get('objects', []):
        obj = ctx.scene.objects.get(row['name'])
        if (obj is None or 'vob_id' not in obj or obj in transforms or obj.rotation_mode != 'XYZ'
                or row.keys() - {'name', 'delta', 'yaw', 'copy'} or type(row.get('copy', False)) is not bool):
            raise ValueError('Expected a distinct editable static object')
        transforms[obj] = (obj.location.copy(), obj.rotation_euler.copy(), delta(row['delta']),
                           math.radians(number(row.get('yaw', 0))), row.get('copy', False))
    if not moves and not transforms:
        raise ValueError('Empty edit')

    def sync():
        if editing:
            bmesh.update_edit_mesh(mesh, destructive=False)
            land.update_from_editmode()
        elif moves:
            mesh.update()
        ctx.view_layer.update()

    copies = []
    try:
        for i, (start, offset) in moves.items():
            verts[i].co = start+offset
        for obj, (start, rot, offset, yaw, duplicate) in transforms.items():
            if duplicate:
                new = obj.copy()
                copies.append(new)
                obj.users_collection[0].objects.link(new)
                new['placed'] = 'editor-'+uuid.uuid4().hex
                new['collision'] = 'mesh' if ctx.scene.editor_collision else 'none'
                obj = new
            obj.location = start+offset
            obj.rotation_euler.z = rot.z+yaw
        sync()
        if editing:
            # Blender hides UV and source attribute arrays on the active edit mesh.
            frozen = mesh.copy()
            try:
                live.validate(ctx.scene, landscape_mesh=frozen)
            finally:
                bpy.data.meshes.remove(frozen)
        else:
            live.validate(ctx.scene)
    except Exception:
        for i, (start, _) in moves.items():
            verts[i].co = start
        for obj, (start, rot, *_) in transforms.items():
            obj.location, obj.rotation_euler = start, rot
        for obj in copies:
            bpy.data.objects.remove(obj, do_unlink=True)
        sync()
        raise
    return dict(label=label, vertices=len(moves), objects=len(transforms), copies=[o.name for o in copies])


class GOTHIC_OT_live_edit(bpy.types.Operator):
    bl_idname = 'gothic.live_edit'
    bl_label = 'Codex · World edit'
    bl_options = {'INTERNAL', 'UNDO'}

    def execute(self, context):
        try:
            live.result = apply(context, live.pending)
        except Exception as exc:
            live.result = dict(error=str(exc) or type(exc).__name__)
            return {'CANCELLED'}
        live.generation += 1
        live.last = live.result['label']
        return {'FINISHED'}


class GOTHIC_OT_live_pause(bpy.types.Operator):
    bl_idname = 'gothic.live_pause'
    bl_label = 'Pause or resume Codex edits'

    def execute(self, context):
        live.paused = not live.paused
        live.generation += 1
        return {'FINISHED'}


def draw(ui):
    if not bpy.app.timers.is_registered(tick):
        ui.label(text='Codex · отключён', icon='UNLINKED')
        return
    paused = live.paused
    box = ui.box()
    row = box.split(factor=.58)
    row.label(text='Codex · пауза' if paused else 'Codex · Live', icon='LINKED')
    row.operator('gothic.live_pause', text='Включить' if paused else 'Пауза', icon='PLAY' if paused else 'PAUSE')
    box.label(text=live.last, icon='TIME')


def handle(action, body):
    wm = bpy.context.window_manager
    busy = wm.is_interface_locked or any(w.modal_operators for w in wm.windows)
    if action == 'status':
        return dict(paused=live.paused, last=live.last, busy=busy, session=live.channel.session)
    if busy:
        raise ValueError('Blender is busy. Finish the current operation first.')
    if Path(bpy.data.filepath) != live.channel.folder.parent/'world.blend':
        raise ValueError('Reopen the original world editor project')
    window = wm.windows[0]
    area = next((a for a in window.screen.areas if a.type == 'VIEW_3D'), None)
    if not area:
        raise ValueError('Open a 3D View first')
    region = next(r for r in area.regions if r.type == 'WINDOW')
    with bpy.context.temp_override(window=window, area=area, region=region):
        if action in ('inspect', 'mesh'):
            return snapshot(bpy.context, action == 'mesh')
        if action != 'edit':
            raise ValueError('Unknown action')
        if live.paused:
            raise ValueError('Codex edits are paused')
        if not bpy.context.preferences.edit.use_global_undo:
            raise ValueError('Enable Global Undo for live edits')
        live.pending, live.result = body, None
        try:
            bpy.ops.gothic.live_edit('EXEC_DEFAULT', True)
        finally:
            live.pending = None
        area.tag_redraw()
        return live.result or dict(error='Edit cancelled')


def tick():
    live.channel.poll(handle)
    return .15


def disconnect(_):
    if bpy.app.timers.is_registered(tick):
        bpy.app.timers.unregister(tick)
    live.channel.lock.close()


def start(channel, coords, changes):
    global live
    live = SimpleNamespace(channel=channel, coords=coords, validate=changes, paused=False,
                           generation=0, last='Пока нет правок от Codex', pending=None, result=None)
    for cls in (GOTHIC_OT_live_edit, GOTHIC_OT_live_pause):
        bpy.utils.register_class(cls)
    bpy.app.timers.register(tick)
    bpy.app.handlers.load_pre.append(disconnect)
