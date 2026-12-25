"""Sahuseon v2 -> v3: a trap door in the cabin roof and props from the shared Korean props library (KR-PROPS-01).
blender -b sahuseon-v2.blend --factory-startup -P add_props.py -- props-r6.1/Korean_Props_LIBRARY_r6.1.blend OUT.blend   (maps/ beside the library)
Audit (Blendify issue 3352): the reuse search found the accepted props library (27 props, one page the mod already ships)
and no tool that sets props on a ship's deck, so this only places library meshes; no prop is re-UVed or repainted.
Props are 1 / .88 x because the ship is exported at .88: in the game they have the size they have on the Market."""
import math, os, sys
import bpy, bmesh
from mathutils import Matrix, Vector

LIB, OUT = sys.argv[sys.argv.index('--') + 1:]
D = bpy.data; roof = D.objects['cabin_roof']; rig = roof.parent; col = roof.users_collection[0]; deck = D.objects['deck']; S = 1 / .88


def add(name, me):
    o = D.objects.new(name, me); col.objects.link(o); o.parent = rig; o.matrix_parent_inverse = roof.matrix_parent_inverse.copy()
    o.modifiers.new('Armature', 'ARMATURE').object = rig; o.vertex_groups.new(name='bone_master').add(range(len(me.vertices)), 1, 'REPLACE'); return o


# --- trap door: frame of four beams, a lid of crosswise planks, two iron straps, a rope ring. UVs on the ship's own page.
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); T = .1425   # page units per metre, as on the roof planks


def box(x0, x1, y0, y1, z0, z1, area, along, turn=0):
    """five-sided box (no underside); area = (u, v, u size, v size) on the page; the grain (u, or v when turn) runs along x or y"""
    c = [[bm.verts.new((x, y, z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))] for z in (z0, z1)]
    for f in [c[1]] + [[c[0][i], c[0][(i + 1) % 4], c[1][(i + 1) % 4], c[1][i]] for i in range(4)]:
        F = bm.faces.new(f); q = [l.vert.co for l in F.loops]; n = (q[1] - q[0]).cross(q[2] - q[0]); k = max(range(3), key=lambda i: abs(n[i]))
        g = along if k != along else 2; h = 3 - k - g; o = [min(p[i] for p in q) for i in range(3)]
        for l, p in zip(F.loops, q):
            a, b = (p[g] - o[g]) * T, (p[h] - o[h]) * T
            if turn: a, b = b, a
            assert a <= area[2] + 1e-6 and b <= area[3] + 1e-6, (area, a, b); l[uv].uv = area[0] + a, area[1] + b


z, cx, cy, half, w = 3.52, 0, 3.15, .56, .085
beam = (.08, .834, .46, .0125)
for s in (-1, 1):
    box(cx - half - w, cx + half + w, *sorted((cy + s * half, cy + s * (half + w))), z, z + .085, beam, 0)
    box(*sorted((cx + s * half, cx + s * (half + w))), cy - half, cy + half, z, z + .075, beam, 1)
box(cx - half + .015, cx + half - .015, cy - half + .015, cy + half - .015, z - .01, z + .045, (.30, .33, .20, .20), 0)
for x in (-.3, .3): box(cx + x - .045, cx + x + .045, cy - half + .06, cy + half - .012, z + .04, z + .062, (.346, .677, .025, .16), 1, 1)
N, n, R, r = 14, 6, .115, .024; c0 = Vector((cx, cy - half + .2, z + .045 + r)); ring = [[bm.verts.new(c0 + Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))) for b in (2 * math.pi * j / n for j in range(n))] for a in (2 * math.pi * i / N for i in range(N))]
for i in range(N):
    for j in range(n):
        F = bm.faces.new((ring[i][j], ring[(i + 1) % N][j], ring[(i + 1) % N][(j + 1) % n], ring[i][(j + 1) % n])); F.smooth = True
        for l, (a, b) in zip(F.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[uv].uv = .2 + a * .008, .8615 + b * .0225 / n
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = D.meshes.new('cabin_trapdoor'); bm.to_mesh(me); bm.free(); me.materials.append(D.materials['mata'])
door = add('cabin_trapdoor', me); assert all(len(p.vertices) == 4 for p in me.polygons)
assert all(p.normal.z > .9 for p in me.polygons if not p.use_smooth and max(me.vertices[i].co.z for i in p.vertices) == min(me.vertices[i].co.z for i in p.vertices)), 'a lid face looks down'

# --- props: name in the library, group (one object per group, one piece in the break-up), place, turn in degrees, height above the deck
P = [('OnggiDok', 'props_midship', (-1.42, -1.25), 200, 0), ('OnggiHangari', 'props_midship', (-1.5, -1.95), 40, 0), ('OnggiHangari', 'props_midship', (-.98, -1.75), 120, 0),
     ('Seom', 'props_midship', (1.52, -1.35), 88, 0), ('Seom', 'props_midship', (1.04, -1.4), 93, 0), ('Seom', 'props_midship', (1.28, -1.37), 90, .35),
     ('FishBasket', 'props_midship', (1.5, -2.35), 20, 0), ('FishBasket', 'props_midship', (.98, -2.3), 140, 0),
     ('AmmoCrate', 'props_aft', (-1.3, .75), 4, 0), ('PowderKeg', 'props_aft', (1.42, .85), 30, 0), ('ShotPile', 'props_aft', (.95, .78), 0, 0),
     ('WoodAnchor', 'props_bow', (-.85, -4.35), 86, 0)]
with D.libraries.load(LIB) as (src, dst): dst.objects = [n for n in src.objects if n.startswith('Props.') and n.split('.')[1] in {p[0] for p in P} | {'Chorong'}]
lib = {}
for o in dst.objects:
    if o.type == 'MESH' and not o.name.split('.')[-1].isdigit() or o.type == 'MESH' and o.data.name == o.name: lib.setdefault(o.name.split('.')[1], []).append(o)


def world(o):   # the library's objects are not in a scene, so walk the parents
    m = o.matrix_basis.copy()
    return (world(o.parent) @ o.matrix_parent_inverse @ m) if o.parent else m


groups = {}


def put(kind, group, at, parts=None):
    obs = [o for o in lib[kind] if parts is None or o.name.split('.')[2] in parts]; ps = [world(o) @ v.co for o in obs for v in o.data.vertices]
    lo, hi = [Vector(f(p[i] for p in ps) for i in range(3)) for f in (min, max)]; mid = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z if parts else lo.z))
    b = groups.setdefault(group, bmesh.new())
    for o in obs:
        m = o.data.copy(); keep = next(l for l in m.uv_layers if l.active_render).name; assert keep == 'UV_Provisional_r2', keep
        for l in [l.name for l in m.uv_layers if l.name != keep]: m.uv_layers.remove(m.uv_layers[l])
        m.uv_layers[0].name = 'UVMap'; m.transform(at @ Matrix.Scale(S, 4) @ Matrix.Translation(-mid) @ world(o)); b.from_mesh(m); D.meshes.remove(m)
    print('PROP', kind, group, 'size', [round(S * v, 2) for v in hi - lo], len(obs), 'parts')


inv = deck.matrix_world.inverted()
for kind, group, (x, y), turn, up in P:
    ok, hit, nor, _ = deck.ray_cast(inv @ Vector((x, y, 3.2)), Vector((0, 0, -1))); assert ok, kind
    nor = Vector((0, nor.y, nor.z)).normalized(); assert nor.z > .9, (kind, nor)
    put(kind, group, Matrix.Translation(deck.matrix_world @ hit + nor * (up - .012)) @ Vector((0, 0, 1)).rotation_difference(nor).to_matrix().to_4x4() @ Matrix.Rotation(math.radians(turn), 4, 'Z'))
for x in (-.62, .62): put('Chorong', 'cabin_lanterns', Matrix.Translation((x, 1.12, 3.40)) @ Matrix.Scale(.82, 4), ('Cord', 'Cap', 'Body', 'Foot'))   # hung under the roof's front beam
mat = D.materials['mata'].copy(); mat.name = 'matc_korean_props'   # the ship's own material set-up with the library's page
none = D.images.new('korean_props_no_player_colour', 8, 8); none.generated_color = (0, 0, 0, 1)
for n in mat.node_tree.nodes:
    if n.type != 'TEX_IMAGE': continue
    k = next(k for k in ('BaseColor', 'Normals', 'Masks', 'Details') if k in n.image.name); space = n.image.colorspace_settings.name
    n.image = none if k == 'Details' else D.images.load(f'{os.path.dirname(LIB)}/maps/KOREAN_PROPS_2048_{k.replace("Normals", "Normal")}.png'); n.image.colorspace_settings.name = space
for g, b in groups.items():
    m = D.meshes.new(g); b.to_mesh(m); b.free(); m.materials.clear(); m.materials.append(mat); m.polygons.foreach_set('material_index', [0] * len(m.polygons)); add(g, m)
for o in list(dst.objects): D.objects.remove(o)
D.orphans_purge(do_recursive=True)

# --- nothing may touch the sails, ropes, masts or cannons in any frame
from mathutils.bvhtree import BVHTree
sc = bpy.context.scene; mine = ['cabin_trapdoor'] + list(groups); rest = [o.name for o in D.objects if o.type == 'MESH' and o.name not in mine + ['deck', 'hull', 'cabin_roof']]; bad = set()
rig.animation_data_create()
for act in D.actions:
    rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]; a, b = map(int, act.frame_range)
    for f in range(a, b, max(1, (b - a) // 10)):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); tree = {}
        for n in mine + rest:
            e = D.objects[n].evaluated_get(dg); m = e.to_mesh(); tree[n] = BVHTree.FromPolygons([e.matrix_world @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear()
        bad |= {(act.name, n, k) for n in mine for k in rest if tree[n].overlap(tree[k])}
print('TOUCH', sorted(bad)); print('TRIS', {n: sum(len(p.vertices) - 2 for p in D.objects[n].data.polygons) for n in mine}, [m.name for m in D.materials], [i.name for i in D.images])
rig.animation_data.action = D.actions['idle']; rig.animation_data.action_slot = D.actions['idle'].slots[0]; sc.frame_set(int(D.actions['idle'].frame_range[0]))
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
