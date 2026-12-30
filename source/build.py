"""Rebuilds every .blend file in this repository.

Run from the repository folder:
    blender -b --factory-startup --python-exit-code 1 -P source/build.py

It needs metal-sheet in a folder beside this one, and links to its node group.
Edit the shape in leather_strap.py, or the ready-made sizes below. Don't edit the ready-made files by hand.
"""
import bpy, bmesh, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('OUT', os.path.dirname(HERE)); sys.path.insert(0, HERE)
import leather_strap as model

NAME = 'Leather strap'
MATERIALS = {'Leather': ((.15, .07, .035), 0, .5), 'Thread': ((.6, .52, .4), 0, .9)}   # socket: (base colour, metallic, roughness), plain placeholders only
DEFAULT = dict(Stitched=True, Holes=5)
ALL = ('Hero', 'Standard', 'Background')
READY_MADE = [   # name, settings, levels
    ('Holed strap 600', dict(Holes=6, Stitched=True), ALL),
    ('Plain strap 600', dict(End_2='Square'), ALL),
    ('Belt 1000', dict(Length=1., Width=.034, Holes=6, Hole_spacing=.028, First_hole=.07), ALL),
    ('Thin strap 300', dict(Length=.3, Width=.016, Thickness=.0025, Edge_radius=.0008, Tip_length=.018, Holes=4, Hole_size=.004, Hole_spacing=.018, First_hole=.035, Stitch_inset=.003), ALL),
    ('Wide strap 500', dict(Length=.5, Width=.06, Thickness=.0045, End_1='Rounded', End_2='Rounded', Stitched=True, Stitch_inset=.006), ALL),
]
FILES = [(l, l, lambda n: True) for l in ALL]   # file suffix, level, which ready-made pieces


SHAPES = {}   # name: how many holes and separate parts Hero has, so a hole can't go missing at Standard


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.unit_settings.system = 'METRIC'; s.unit_settings.length_unit = 'MILLIMETERS'; mats = {}
    for n, (c, metal, rough) in MATERIALS.items():
        m = bpy.data.materials.new(n); m.use_nodes = True; m.diffuse_color = (*c, 1); b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; mats[n] = m
    return s, mats


def parts():
    found = []
    for repo, name in (('metal-sheet', 'Metal sheet'),):
        path = os.path.join(os.path.dirname(os.path.dirname(HERE)), repo, name + '.blend')
        if not os.path.exists(path): sys.exit(f'Missing {name}.blend. Clone {repo} into a folder beside this one.')
        with bpy.data.libraries.load(path, link=True) as (src, dst): dst.node_groups = [name]   # linked, so a part is only stored once
        found.append(dst.node_groups[0])
    return found


def save(suffix=''):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f'{NAME}{suffix}.blend'), compress=True, relative_remap=True)


sockets = lambda mats: {n.replace(' ', '_'): m for n, m in mats.items()}
s, mats = fresh(); g = model.build(*parts()); g.asset_mark()
o = model.new(NAME, g, s.collection, Detail='Standard', **sockets(mats), **DEFAULT); o.asset_mark(); save()
for suffix, level, wanted in FILES:
    s, mats = fresh(); g = model.build(*parts()); col = bpy.data.collections.new(NAME + 's'); s.collection.children.link(col); y = 0
    for i, (n, settings, levels) in enumerate(READY_MADE):
        if level not in levels or not wanted(n): continue
        k = {'Seed': i + 1, **settings}; o = model.new(n, g, col, Detail=level, **sockets(mats), **k); bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        order = [list(mats).index(m.name) if m else 0 for m in me.materials]; idx = [order[p.material_index] if order else 0 for p in me.polygons]
        o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old); me.name = n; me.materials.clear(); [me.materials.append(m) for m in mats.values()]
        me.polygons.foreach_set('material_index', idx); me.uv_layers.active = me.uv_layers['UVMap']; me.update()
        bm = bmesh.new(); bm.from_mesh(me); gaps = sum(len(e.link_faces) != 2 for e in bm.edges); vol = bm.calc_volume(signed=True) * 1e6; bm.free()
        o.location = (0, y, 0); y += max(o.dimensions.y, .02) + .03; o.asset_mark()
        print('BAKED', level, n, len(me.polygons), 'faces', [round(v * 1000, 1) for v in o.dimensions], 'mm, gaps', gaps, f'volume {vol:.2f} cm3', 'INVALID' if me.validate() else 'ok')
        if gaps or vol <= 0: sys.exit(f'{n} is not a closed surface')
        count = len(me.vertices) - len(me.edges) + len(me.polygons)
        if level != 'Background' and SHAPES.setdefault(n, count) != count: sys.exit(f'{n} has a different number of holes at {level}')
    for x in [x for x in bpy.data.node_groups if not x.library]: bpy.data.node_groups.remove(x)
    bpy.data.orphans_purge(do_recursive=True); [bpy.data.libraries.remove(x) for x in list(bpy.data.libraries) if not x.users_id]
    save(f' - {suffix}')
