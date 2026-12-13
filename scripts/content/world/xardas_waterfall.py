"""Replace Xardas' Tower Waterfall (NEWWORLD/4,-4,5,-4) with the ST-FLIP baked envelope mesh and bowl flow UV.

Usage via world_edit.py:
    python3 scripts/content/world/world_edit.py build-region xardas-waterfall-1 \\
        --set xardas-waterfall --region NEWWORLD/4,-4,5,-4 \\
        --edit scripts/content/world/xardas_waterfall.py

Reads `envelope_sheet_world.obj` and `hotspots.json` from $XARDAS_WATERFALL_BAKED
(default: ~/.local/share/gothic-ai/content-staging/xardas-waterfall/baked).
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

import world_bpy

INPUTS: list[Path] = []
PARAMETERS = {
    'site': 'xardas-tower-waterfall',
    'box_gothic_cm': [28500.0, 3000.0, -25500.0, 33000.0, 7800.0, -21000.0],
    'remove_materials': ['OWODWFALL_WATERFALL_01', 'OWODWFALL_HITSURFACE_A0'],
    'envelope_material': 'OWN_WFALL_XARDAS_01',
    'veil_material': 'OWN_WFALL_XARDAS_VEIL',
    'crown_material': 'OWN_WFALL_XARDAS_CROWN',
    'trickle_material': 'OWN_WFALL_XARDAS_TRICKLE',
    'collar_material': 'OWN_WFALL_XARDAS_COLLAR',
    'crown_rock_material': 'OWN_WFALL_WETROCK_01',
    'bowl_material': 'OWN_WFALL_XARDAS_BOWL',
    'pool_source_material': 'NW_MISC_SWAMPWATER_SEA_01',
    'rock_template_material': 'NW_MISC_CAVEWALL_02',
    'bowl_target_edge_cm': 48.0,
}

DEFAULT_BAKED = Path.home() / '.local/share/gothic-ai/content-staging/xardas-waterfall/baked'


def _in_box_cm(co_blender: Vector, box_cm: list[float]) -> bool:
    g = world_bpy.to_gothic(co_blender)
    return (box_cm[0] <= g.x <= box_cm[3]
            and box_cm[1] <= g.y <= box_cm[4]
            and box_cm[2] <= g.z <= box_cm[5])


def _load_obj(path: Path) -> tuple[list[tuple[float, float, float]], list[tuple[float, float]], list[tuple[tuple[int, int], ...]]]:
    verts: list[tuple[float, float, float]] = []
    uvs: list[tuple[float, float]] = []
    faces: list[tuple[tuple[int, int], ...]] = []
    for line in path.read_text().splitlines():
        if line.startswith('v '):
            p = line.split()
            # envelope_sheet_world.obj is in Blender meters; world_edit chunks are in Blender cm.
            verts.append((float(p[1]) * 100.0, float(p[2]) * 100.0, float(p[3]) * 100.0))
        elif line.startswith('vt '):
            p = line.split()
            uvs.append((float(p[1]), float(p[2])))
        elif line.startswith('f '):
            corners = []
            for tok in line.split()[1:]:
                parts = tok.split('/')
                vi = int(parts[0]) - 1
                ti = int(parts[1]) - 1 if len(parts) > 1 and parts[1] else vi
                corners.append((vi, ti))
            if len(corners) >= 3:
                faces.append(tuple(corners))
    return verts, uvs, faces


def _ensure_material(me: bpy.types.Mesh, name: str, texture: str, template_name: str,
                     *, disable_collision: bool | None = None, clear_ani: bool = False,
                     fallback_solid: bool = False) -> int:
    for idx, mat in enumerate(me.materials):
        if world_bpy.gothic_name(mat) == name:
            return idx
    template = next((m for m in me.materials if world_bpy.gothic_name(m) == template_name), None)
    if template and template.get('gothic'):
        record = template['gothic'].to_dict()
    elif fallback_solid:
        # Solid cliff rock fallback (group=2 stone, alpha_func=1 SOLID) so Material::loadAlphaFunc
        # classifies OWN_WFALL_WETROCK_01 as Material::Solid even on minimal synthetic chunks.
        record = {'name': name, 'group': 2, 'alpha_func': 1}
    else:
        record = {'name': name}
    record.pop('index', None)
    record['name'] = name
    record['texture'] = texture
    if disable_collision is not None:
        record['disable_collision'] = bool(disable_collision)
    if clear_ani:
        record['tex_ani_map_dir'] = [0.0, 0.0]
        record['tex_ani_fps'] = 0.0
    mat = bpy.data.materials.new(name)
    mat['gothic'] = record
    me.materials.append(mat)
    return len(me.materials) - 1


def edit(ctx) -> None:
    baked_dir = Path(os.environ.get('XARDAS_WATERFALL_BAKED', str(DEFAULT_BAKED))).expanduser().resolve()
    obj_path = baked_dir / 'envelope_sheet_world.obj'
    hotspots_path = baked_dir / 'hotspots.json'
    if not obj_path.is_file() or not hotspots_path.is_file():
        raise RuntimeError(f'Missing ST-FLIP baked files in {baked_dir} (run stflip_bake.py extract + pack first)')

    hotspots = json.loads(hotspots_path.read_text())
    # (path, mat_name, open_reason, template_name, is_solid_rock)
    layers_to_add = [
        (obj_path, PARAMETERS['envelope_material'], 'xardas-waterfall-stflip-envelope', 'OWODWFALL_WATERFALL_01', False),
    ]
    for fname, param_key, reason, tpl, is_solid in (
        ('envelope_veil_world.obj', 'veil_material', 'xardas-waterfall-stflip-veil', 'OWODWFALL_WATERFALL_01', False),
        ('envelope_crown_world.obj', 'crown_material', 'xardas-waterfall-stflip-crown', 'OWODWFALL_WATERFALL_01', False),
        ('envelope_trickles_world.obj', 'trickle_material', 'xardas-waterfall-stflip-trickles', 'OWODWFALL_WATERFALL_01', False),
        ('envelope_collar_world.obj', 'collar_material', 'xardas-waterfall-stflip-collar', 'OWODWFALL_WATERFALL_01', False),
        ('envelope_crown_rock_world.obj', 'crown_rock_material', 'xardas-waterfall-stflip-crown-rock',
         PARAMETERS['rock_template_material'], True),
    ):
        lpath = baked_dir / fname
        if lpath.is_file():
            layers_to_add.append((lpath, PARAMETERS[param_key], reason, tpl, is_solid))

    box_cm = PARAMETERS['box_gothic_cm']

    me = ctx.mesh
    layer_slots = {}
    for _, mat_name, _, tpl_name, is_solid in layers_to_add:
        layer_slots[mat_name] = _ensure_material(
            me,
            mat_name,
            f"{mat_name}.TGA",
            tpl_name,
            disable_collision=True,
            clear_ani=True,
            fallback_solid=is_solid,
        )
    bowl_slot = _ensure_material(
        me,
        PARAMETERS['bowl_material'],
        f"{PARAMETERS['bowl_material']}.TGA",
        PARAMETERS['pool_source_material'],
        disable_collision=False,
        clear_ani=True,
    )

    mat_names = [world_bpy.gothic_name(m) for m in me.materials]
    remove_slots = {i for i, n in enumerate(mat_names) if n in PARAMETERS['remove_materials']}
    pool_slots = {i for i, n in enumerate(mat_names) if n == PARAMETERS['pool_source_material']}

    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bm.verts.ensure_lookup_table()

    uv_layer = bm.loops.layers.uv.verify()
    vid_layer = bm.verts.layers.int.get('_VERTEX')
    fid_layer = bm.verts.layers.int.get('_FEATURE')

    # 1. Remove old flat waterfall sheet & vertical spray skirt inside site box
    to_remove = [
        f for f in bm.faces
        if f.material_index in remove_slots and _in_box_cm(f.calc_center_median(), box_cm)
    ]
    if to_remove:
        ctx.allow_open(to_remove, 'xardas-waterfall-legacy-removed')
        if hasattr(ctx, 'allow_remove_duplicates'):
            ctx.allow_remove_duplicates(bm, to_remove)
        bmesh.ops.delete(bm, geom=to_remove, context='FACES')
        bm.faces.ensure_lookup_table()

    # 2. Add ST-FLIP baked layers (core envelope + outer spray veil + 3D churning splash crown)
    chunk_layer = ctx.chunk_layer(bm) if hasattr(ctx, 'chunk_layer') else None
    chunk_num = ctx.chunk_number('4_-4') if hasattr(ctx, 'chunk_number') else None

    added_faces = []
    all_new_verts = []
    for layer_path, mat_name, open_reason, _, _ in layers_to_add:
        l_verts, l_uvs, l_faces = _load_obj(layer_path)
        bm_verts = [bm.verts.new(Vector(co)) for co in l_verts]
        all_new_verts.extend(bm_verts)
        slot = layer_slots[mat_name]
        layer_faces = []
        for tri in l_faces:
            vs = [bm_verts[vi] for vi, _ in tri]
            if len(set(vs)) < 3:
                continue
            try:
                f = bm.faces.new(vs)
            except ValueError:
                continue
            f.material_index = slot
            f.smooth = True
            if chunk_layer is not None and chunk_num is not None:
                f[chunk_layer] = chunk_num
            for loop, (_, ti) in zip(f.loops, tri):
                loop[uv_layer].uv = l_uvs[ti]
            layer_faces.append(f)
        if layer_faces:
            ctx.allow_open(layer_faces, open_reason)
            added_faces.extend(layer_faces)

    if hasattr(ctx, 'mark_new'):
        ctx.mark_new(bm, all_new_verts)
    else:
        for v in all_new_verts:
            if vid_layer is not None:
                v[vid_layer] = -1
            if fid_layer is not None:
                v[fid_layer] = -1

    # 3. Assign OWN_WFALL_XARDAS_BOWL + radial flow UV onto plunge-pool faces
    bb = hotspots['bowl_bounds']
    cx_cm = float(bb['center_world_xy_m'][0]) * 100.0
    cy_cm = float(bb['center_world_xy_m'][1]) * 100.0
    rad_cm = float(bb['radius_m']) * 100.0
    fx, fy = [float(x) for x in hotspots['flow_dir_blender_xy']]
    rx, ry = [float(x) for x in hotspots['right_dir_blender_xy']]

    bowl_count = 0
    for f in bm.faces:
        if f.material_index not in pool_slots:
            continue
        c = f.calc_center_median()
        if not _in_box_cm(c, box_cm):
            continue
        # Include any pool triangle that touches the bowl circle so the circular foam fade never clips on a triangle edge.
        if not any((v.co.x - cx_cm) ** 2 + (v.co.y - cy_cm) ** 2 <= (rad_cm * 1.15) ** 2 for v in f.verts):
            continue
        f.material_index = bowl_slot
        bowl_count += 1

    # 3b. Subdivide OWN_WFALL_XARDAS_BOWL faces to ~0.40-0.60 m edges for 3D boil & radial waves on Apple Metal
    #     (where tesselationShader == false), strictly preserving RegionContext border & mark_new invariants.
    border_layer = ctx.border_layer(bm) if hasattr(ctx, 'border_layer') else None
    fid_loop_layer = bm.loops.layers.float.get('_FEATURE')
    vid_vert_layer = bm.verts.layers.float.get('_VERTEX')
    target_edge_cm = float(PARAMETERS.get('bowl_target_edge_cm', 48.0))
    water_slots = pool_slots | {bowl_slot}

    def _vkey(co) -> tuple[int, int, int]:
        return (int(round(co.x * 100.0)), int(round(co.y * 100.0)), int(round(co.z * 100.0)))

    # Record original water vertex coords + exact (vid, feature) BEFORE subdivision (safe across bmesh ops!)
    orig_water_coords: set[tuple[int, int, int]] = set()
    orig_feat_by_key: dict[tuple[int, int, int], float] = {}
    for f in bm.faces:
        if f.material_index in water_slots:
            for loop in f.loops:
                k = _vkey(loop.vert.co)
                orig_water_coords.add(k)
                if fid_loop_layer is not None and k not in orig_feat_by_key:
                    orig_feat_by_key[k] = loop[fid_loop_layer]

    def _is_region_border_edge(edge) -> bool:
        if border_layer is None:
            return False
        return bool(edge.verts[0][border_layer] == 1 and edge.verts[1][border_layer] == 1)

    for _pass in range(3):
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        edges_to_split = [
            e for e in bm.edges
            if len(e.link_faces) >= 1
            and any(f.material_index == bowl_slot for f in e.link_faces)
            and all(f.material_index in water_slots for f in e.link_faces)
            and e.calc_length() > target_edge_cm
            and not _is_region_border_edge(e)
            and not e.is_boundary
        ]
        if not edges_to_split:
            break
        bmesh.ops.subdivide_edges(
            bm,
            edges=edges_to_split,
            cuts=1,
            use_grid_fill=True,
            use_single_edge=True,
        )
        # Immediately triangulate any non-triangle water faces (including perimeter transition faces) -> zero T-junctions!
        ngons = [f for f in bm.faces if f.material_index in water_slots and len(f.verts) > 3]
        if ngons:
            bmesh.ops.triangulate(bm, faces=ngons)

    # Mark ONLY newly created water vertices (positions absent from orig_water_coords) via ctx.mark_new
    new_subdiv_verts = []
    seen_new: set = set()
    for f in bm.faces:
        if f.material_index in water_slots:
            for v in f.verts:
                if v not in seen_new and _vkey(v.co) not in orig_water_coords:
                    seen_new.add(v)
                    new_subdiv_verts.append(v)
    if new_subdiv_verts:
        if hasattr(ctx, 'mark_new'):
            ctx.mark_new(bm, new_subdiv_verts)
        else:
            for v in new_subdiv_verts:
                if vid_vert_layer is not None:
                    v[vid_vert_layer] = -1.0
                if fid_loop_layer is not None:
                    for loop in v.link_loops:
                        loop[fid_loop_layer] = -1.0
    if fid_loop_layer is not None:
        # Restore exact base _FEATURE on original water vertices touched by subdivision/triangulation
        for f in bm.faces:
            if f.material_index in water_slots:
                for loop in f.loops:
                    k = _vkey(loop.vert.co)
                    if k in orig_feat_by_key:
                        loop[fid_loop_layer] = orig_feat_by_key[k]
                    elif k not in orig_water_coords:
                        loop[fid_loop_layer] = -1.0

    # Assign exact linear un-clamped flow UV onto all OWN_WFALL_XARDAS_BOWL loops AFTER subdivision
    bm.faces.ensure_lookup_table()
    bowl_tris_final = 0
    for f in bm.faces:
        if f.material_index != bowl_slot:
            continue
        for loop in f.loops:
            vx = loop.vert.co.x - cx_cm
            vy = loop.vert.co.y - cy_cm
            # Linear un-clamped UV: mainWater & water_boil mask flow/foam cleanly outside [0, 1]^2 for zero seam.
            u_g = (vx * rx + vy * ry + rad_cm) / (2.0 * rad_cm)
            v_g = (vx * fx + vy * fy + rad_cm) / (2.0 * rad_cm)
            # Blender V = 1 - v_gltf so glTF export writes TEXCOORD_0 = (u_g, v_g)
            loop[uv_layer].uv = (u_g, 1.0 - v_g)
        bowl_tris_final += 1

    # Purge orphaned vertices left by face removal
    orphan = [v for v in bm.verts if not v.link_faces]
    if orphan:
        bmesh.ops.delete(bm, geom=orphan, context='VERTS')

    bm.to_mesh(me)
    bm.free()
    me.update()
    print(f'[xardas_waterfall] removed={len(to_remove)} legacy faces, added={len(added_faces)} ST-FLIP faces, bowl_faces={bowl_count} -> {bowl_tris_final} subdivided tris')
