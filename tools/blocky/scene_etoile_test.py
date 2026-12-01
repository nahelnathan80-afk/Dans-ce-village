"""Scène 3D « en blocs » : Lino à sa fenêtre, l'étoile qui clignote et s'éteint.

Lancer avec le Python qui contient bpy :
  /home/user/bvenv/bin/python tools/blocky/scene_etoile_test.py --out DIR [--frames 1,120] [--samples 20]
Le temps t (secondes de la voix) correspond à la frame f = round((t - T0) * 30) + 1.
"""
import argparse, math, random, sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Euler

T0 = 30.30
FPS = 30


def F(t):
    return int(round((t - T0) * FPS)) + 1


ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--frames", default=None, help="liste f1,f2 ou plage a-b")
ap.add_argument("--samples", type=int, default=20)
ap.add_argument("--res", type=float, default=1.0)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS


# ------------------------------------------------------------------ matériaux
def mat(name, color, rough=0.6, emit=None, strength=0.0, metal=0.0, spec=0.4):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def brick_mat(name, c1, c2, mortar, scale=3.0, rough=0.85, vertical=True):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = (*c1, 1)
    br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (*mortar, 1)
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.03
    br.inputs["Brick Width"].default_value = 0.6
    br.inputs["Row Height"].default_value = 0.3
    if vertical:
        sp = nt.nodes.new("ShaderNodeSeparateXYZ")
        ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"
        cb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(tc.outputs["Object"], sp.inputs[0])
        nt.links.new(sp.outputs["X"], ad.inputs[0]); nt.links.new(sp.outputs["Y"], ad.inputs[1])
        nt.links.new(ad.outputs[0], cb.inputs["X"]); nt.links.new(sp.outputs["Z"], cb.inputs["Y"])
        nt.links.new(cb.outputs[0], br.inputs["Vector"])
    else:
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    nt.links.new(br.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough
    return m


def knit_mat(name, color):
    m = mat(name, color, rough=0.9, spec=0.2)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    w = nt.nodes.new("ShaderNodeTexWave")
    w.inputs["Scale"].default_value = 18
    w.inputs["Distortion"].default_value = 2
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    nt.links.new(w.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


M = {
    "skin": mat("skin", (0.95, 0.72, 0.56), 0.45, spec=0.3),
    "hair": mat("hair", (0.18, 0.09, 0.04), 0.55),
    "eye": mat("eye", (0.02, 0.015, 0.01), 0.08, spec=0.8),
    "eyehl": mat("eyehl", (1, 1, 1), emit=(1, 1, 1), strength=2.0),
    "brow": mat("brow", (0.15, 0.08, 0.04), 0.7),
    "mouth": mat("mouth", (0.35, 0.08, 0.08), 0.5),
    "cheek": mat("cheek", (0.95, 0.45, 0.45), 0.6),
    "sweater": knit_mat("sweater", (0.06, 0.10, 0.30)),
    "scarf": knit_mat("scarf", (0.95, 0.70, 0.08)),
    "pendant": mat("pendant", (1.0, 0.75, 0.25), 0.25, emit=(1.0, 0.75, 0.3), strength=1.5, metal=1.0),
    "wall": brick_mat("wall", (0.62, 0.52, 0.42), (0.52, 0.43, 0.35), (0.30, 0.26, 0.24), 2.2),
    "wall2": brick_mat("wall2", (0.48, 0.44, 0.52), (0.40, 0.37, 0.45), (0.22, 0.2, 0.25), 2.2),
    "ground": brick_mat("ground", (0.30, 0.30, 0.34), (0.24, 0.24, 0.28), (0.12, 0.12, 0.14), 1.2, vertical=False),
    "roof": mat("roof", (0.20, 0.12, 0.28), 0.7),
    "roof2": mat("roof2", (0.35, 0.12, 0.10), 0.7),
    "wood": mat("wood", (0.30, 0.17, 0.08), 0.7),
    "interior": mat("interior", (0.55, 0.32, 0.15), 0.8),
    "lamp": mat("lamp", (1, 0.7, 0.3), emit=(1.0, 0.62, 0.22), strength=25),
    "winglow": mat("winglow", (1, 0.7, 0.3), emit=(1.0, 0.58, 0.2), strength=6),
    "iron": mat("iron", (0.05, 0.05, 0.06), 0.4, metal=1.0),
    "moon": mat("moon", (1, 0.93, 0.72), emit=(1.0, 0.88, 0.62), strength=1.8),
}


def assign(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


def bevel(o, w=0.04, seg=3):
    md = o.modifiers.new("bevel", "BEVEL")
    md.width = w
    md.segments = seg
    md.limit_method = "ANGLE"
    return o


def box(name, size, loc, m, parent=None, rot=(0, 0, 0), bev=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    assign(o, m)
    if bev:
        bevel(o, bev)
    if parent:
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def sphere(name, r, loc, m, parent=None, scale=(1, 1, 1), sub=3):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    assign(o, m)
    bpy.ops.object.shade_smooth()
    if parent:
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    sc.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def star_mesh(name, r_out, r_in, depth, m, points=5):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = []
    for k in range(points * 2):
        a = math.pi / 2 + k * math.pi / points
        r = r_out if k % 2 == 0 else r_in
        vs.append(bm.verts.new((r * math.cos(a), 0, r * math.sin(a))))
    f = bm.faces.new(vs)
    bmesh.ops.extrude_face_region(bm, geom=[f])
    bm.verts.ensure_lookup_table()
    for v in bm.verts[points * 2:]:
        v.co.y += depth
    bm.normal_update()
    bm.to_mesh(me)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    assign(o, m)
    return o


# ------------------------------------------------------------------ Lino
def build_kid(name, loc, scarf_mat):
    root = empty(name, loc)
    waist = empty(name + "_waist", Vector(loc) + Vector((0, 0, 0.65)), root)
    box(name + "_torso", (0.80, 0.50, 0.80), Vector(loc) + Vector((0, 0, 1.05)), M["sweater"], waist, bev=0.06)
    neck = empty(name + "_neck", Vector(loc) + Vector((0, 0, 1.47)), waist)
    hz = Vector(loc) + Vector((0, 0, 1.90))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.42, depth=0.85, location=hz, vertices=48)
    head = bpy.context.object
    head.name = name + "_head"
    assign(head, M["skin"])
    bevel(head, 0.08, 4)
    bpy.ops.object.shade_smooth()
    head.parent = neck
    head.matrix_parent_inverse = neck.matrix_world.inverted()
    parts = {}
    for sx in (-1, 1):
        e = sphere(f"{name}_eye{sx}", 0.085, hz + Vector((0.15 * sx, -0.405, 0.04)), M["eye"], neck, (1, 0.45, 1.25))
        sphere(f"{name}_hl{sx}", 0.022, hz + Vector((0.15 * sx - 0.03, -0.445, 0.09)), M["eyehl"], neck)
        parts[f"eye{sx}"] = e
        br = box(f"{name}_brow{sx}", (0.15, 0.03, 0.035), hz + Vector((0.15 * sx, -0.415, 0.20)), M["brow"], neck, bev=0.01)
        parts[f"brow{sx}"] = br
        sphere(f"{name}_cheek{sx}", 0.07, hz + Vector((0.27 * sx, -0.37, -0.08)), M["cheek"], neck, (1, 0.3, 0.7))
    parts["mouth"] = box(name + "_mouth", (0.13, 0.03, 0.035), hz + Vector((0, -0.418, -0.15)), M["mouth"], neck, bev=0.012)
    # cheveux bouclés : grappes de sphères
    for k in range(14):
        a = k / 14 * 2 * math.pi
        sphere(f"{name}_hairA{k}", 0.15, hz + Vector((0.35 * math.cos(a), 0.35 * math.sin(a), 0.42)), M["hair"], neck)
    for k in range(7):
        a = k / 7 * 2 * math.pi + 0.3
        sphere(f"{name}_hairB{k}", 0.16, hz + Vector((0.17 * math.cos(a), 0.17 * math.sin(a), 0.52)), M["hair"], neck)
    for k in range(9):  # arrière et côtés
        a = math.pi * (0.05 + 0.9 * k / 8)
        sphere(f"{name}_hairC{k}", 0.14, hz + Vector((0.40 * math.cos(a), 0.40 * math.sin(a), 0.22)), M["hair"], neck)
    for k, x in enumerate((-0.22, -0.07, 0.08, 0.22)):  # frange
        sphere(f"{name}_fringe{k}", 0.11, hz + Vector((x, -0.33, 0.36 - 0.03 * (k % 2))), M["hair"], neck)
    # écharpe
    bpy.ops.mesh.primitive_torus_add(major_radius=0.33, minor_radius=0.11, location=Vector(loc) + Vector((0, 0, 1.47)))
    sc_ = bpy.context.object
    sc_.name = name + "_scarf"
    sc_.scale = (1, 0.8, 0.9)
    assign(sc_, scarf_mat)
    bpy.ops.object.shade_smooth()
    sc_.parent = waist
    sc_.matrix_parent_inverse = waist.matrix_world.inverted()
    box(name + "_scarftail", (0.16, 0.08, 0.45), Vector(loc) + Vector((0.2, -0.3, 1.22)), scarf_mat, waist,
        rot=(0.15, 0, 0.1), bev=0.03)
    # pendentif étoile
    st = star_mesh(name + "_pendant", 0.09, 0.04, 0.03, M["pendant"])
    st.location = Vector(loc) + Vector((-0.12, -0.28, 1.15))
    st.parent = waist
    st.matrix_parent_inverse = waist.matrix_world.inverted()
    # bras posés vers l'avant (sur le rebord)
    for sx in (-1, 1):
        box(f"{name}_arm{sx}", (0.22, 0.22, 0.62), Vector(loc) + Vector((0.52 * sx, -0.25, 1.1)), M["sweater"], waist,
            rot=(math.radians(55), 0, 0), bev=0.05)
        sphere(f"{name}_hand{sx}", 0.12, Vector(loc) + Vector((0.52 * sx, -0.55, 0.92)), M["skin"], waist)
    return root, waist, neck, parts


# ------------------------------------------------------------------ décor
def prism_roof(name, x0, x1, y0, y1, z0, h, m):
    me = bpy.data.meshes.new(name)
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), ((x0 + x1) / 2, y0, z0 + h), ((x0 + x1) / 2, y1, z0 + h)]
    f = [(0, 1, 4), (3, 5, 2), (0, 4, 5, 3), (1, 2, 5, 4), (0, 3, 2, 1)]
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    assign(o, m)
    md = o.modifiers.new("sol", "SOLIDIFY"); md.thickness = 0.15
    bevel(o, 0.03, 2)
    return o


def house(name, x, y, w, d, h, roof_h, wall_m, roof_m, windows=()):
    box(name, (w, d, h), (x, y + d / 2, h / 2), wall_m, bev=0.05)
    prism_roof(name + "_roof", x - w / 2 - 0.3, x + w / 2 + 0.3, y - 0.3, y + d + 0.3, h, roof_h, roof_m)
    for k, (wx, wz) in enumerate(windows):
        box(f"{name}_win{k}", (0.7, 0.05, 0.9), (x + wx, y - 0.02, wz), M["winglow"], bev=0.0)
        box(f"{name}_winf{k}", (0.85, 0.08, 1.05), (x + wx, y + 0.01, wz), M["wood"], bev=0.02)


# maison de Lino : façade avant à y = -2, fenêtre ronde centrée (0, -2, 4.5)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 1.0, 3.0))
wall = bpy.context.object
wall.name = "lino_house"
wall.scale = (6, 6, 6)
bpy.ops.object.transform_apply(scale=True)
assign(wall, M["wall"])
bpy.ops.mesh.primitive_cylinder_add(radius=1.25, depth=2.0, location=(0, -2, 4.5), rotation=(math.pi / 2, 0, 0), vertices=48)
cutter = bpy.context.object
cutter.display_type = "WIRE"
cutter.hide_render = True
bo = wall.modifiers.new("hole", "BOOLEAN")
bo.object = cutter
bo.operation = "DIFFERENCE"
# pièce intérieure (creuse) : on vide une boîte derrière la fenêtre
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.5, 4.2))
cut2 = bpy.context.object
cut2.scale = (4.5, 4.0, 3.0)
cut2.hide_render = True
cut2.display_type = "WIRE"
bo2 = wall.modifiers.new("room", "BOOLEAN")
bo2.object = cut2
bo2.operation = "DIFFERENCE"
bevel(wall, 0.04, 2)
box("room_back", (4.5, 0.1, 2.6), (0, 2.45, 4.2), M["interior"], bev=0)
box("room_floor", (4.5, 4.0, 0.1), (0, 0.5, 2.6), M["wood"], bev=0)
prism_roof("lino_roof", -3.4, 3.4, -2.4, 4.4, 6.0, 3.2, M["roof"])
bpy.ops.mesh.primitive_torus_add(major_radius=1.3, minor_radius=0.13, location=(0, -2.05, 4.5), rotation=(math.pi / 2, 0, 0))
fr = bpy.context.object
assign(fr, M["wood"])
bpy.ops.object.shade_smooth()
box("sill", (2.6, 0.55, 0.15), (0, -2.2, 3.22), M["wood"], bev=0.03)
# porte
box("door", (1.2, 0.1, 2.0), (1.6, -2.03, 1.0), M["wood"], bev=0.03)
# lanterne à droite de la fenêtre
box("lantern_arm", (0.08, 0.6, 0.08), (1.6, -2.3, 5.4), M["iron"], bev=0.01)
box("lantern_cage", (0.34, 0.34, 0.46), (1.6, -2.6, 5.1), M["iron"], bev=0.02)
box("lantern_glow", (0.26, 0.26, 0.38), (1.6, -2.6, 5.1), M["lamp"], bev=0.02)
bpy.ops.object.light_add(type="POINT", location=(1.6, -2.75, 5.05))
L = bpy.context.object; L.data.energy = 60; L.data.color = (1.0, 0.62, 0.25); L.data.shadow_soft_size = 0.2

# voisins
house("hL", -7.2, -1.2, 5.0, 6, 5.0, 2.6, M["wall2"], M["roof2"], [(-1.2, 3.6), (1.2, 3.6), (0, 1.4)])
house("hR", 7.0, -1.6, 5.5, 6, 6.5, 3.0, M["wall"], M["roof"], [(-1.3, 4.6), (1.3, 4.6), (-1.3, 2.0)])
house("hFar1", -14, 4, 5, 5, 7.5, 3.0, M["wall2"], M["roof"], [(0, 5.5), (-1.2, 3)])
house("hFar2", 14, 3, 5, 5, 8.5, 3.4, M["wall2"], M["roof2"], [(1, 6.2), (-1, 3.5)])
# rue pavée
box("street", (60, 30, 0.2), (0, -12, -0.1), M["ground"], bev=0)
# maisons en face (vues depuis la fenêtre, en bas du cadre)
for k, x in enumerate((-12, -5.5, 1, 7.5, 14)):
    hh = 4.5 + (k % 3) * 1.2
    house(f"hOpp{k}", x, -20, 5.5, 5, hh, 2.6, M["wall2"] if k % 2 else M["wall"], M["roof2"] if k % 2 else M["roof"],
          [(-1.2, hh - 1.5), (1.2, hh - 1.5)])
# la tour d'observation au loin (sur la montagne)
bpy.ops.mesh.primitive_cylinder_add(radius=1.6, depth=16, location=(-24, 40, 14), vertices=12)
tw = bpy.context.object; assign(tw, M["wall2"])
bpy.ops.mesh.primitive_cone_add(radius1=2.4, depth=4, location=(-24, 40, 24), vertices=12)
assign(bpy.context.object, M["roof"])
box("tower_win", (1.0, 0.1, 1.2), (-24, 38.35, 19.5), M["winglow"], bev=0)
# montagne en blocs
for k in range(14):
    x = -60 + k * 9
    hgt = 10 + 14 * math.exp(-((x + 24) / 25) ** 2) + random.uniform(0, 4)
    box(f"mount{k}", (9.5, 12, hgt * 2), (x, 48, 0), mat(f"mnt{k}", (0.10, 0.10, 0.20), 0.9), bev=0.2)

# ------------------------------------------------------------------ ciel
bpy.ops.mesh.primitive_uv_sphere_add(radius=150, location=(0, 0, 0), segments=64, ring_count=32)
dome = bpy.context.object
dm = bpy.data.materials.new("sky")
dm.use_nodes = True
nt = dm.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new("ShaderNodeOutputMaterial")
em = nt.nodes.new("ShaderNodeEmission")
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value = -10
mr.inputs["From Max"].default_value = 110
cr = nt.nodes.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].color = (0.22, 0.08, 0.32, 1)   # violet à l'horizon
cr.color_ramp.elements[1].color = (0.010, 0.016, 0.07, 1)  # bleu nuit profond en haut
e = cr.color_ramp.elements.new(0.35)
e.color = (0.05, 0.04, 0.17, 1)
nt.links.new(tc.outputs["Object"], sep.inputs[0])
nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
nt.links.new(cr.outputs["Color"], em.inputs["Color"])
em.inputs["Strength"].default_value = 1.0
nt.links.new(em.outputs[0], out.inputs["Surface"])
assign(dome, dm)
dome.visible_shadow = False

# étoiles scintillantes (une seule matière, phase aléatoire par objet)
smat = bpy.data.materials.new("stars")
smat.use_nodes = True
nt = smat.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new("ShaderNodeOutputMaterial")
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1.0, 0.82, 0.42, 1)
oi = nt.nodes.new("ShaderNodeObjectInfo")
tval = nt.nodes.new("ShaderNodeValue")
tval.name = "TIME"
mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 37.0
add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
sin = nt.nodes.new("ShaderNodeMath"); sin.operation = "SINE"
mad = nt.nodes.new("ShaderNodeMath"); mad.operation = "MULTIPLY_ADD"
mad.inputs[1].default_value = 7.0; mad.inputs[2].default_value = 12.0
nt.links.new(oi.outputs["Random"], mul.inputs[0])
nt.links.new(mul.outputs[0], add.inputs[0])
nt.links.new(tval.outputs[0], add.inputs[1])
nt.links.new(add.outputs[0], sin.inputs[0])
nt.links.new(sin.outputs[0], mad.inputs[0])
nt.links.new(mad.outputs[0], em.inputs["Strength"])
nt.links.new(em.outputs[0], out.inputs["Surface"])
tval.outputs[0].default_value = 0.0
tval.outputs[0].keyframe_insert("default_value", frame=1)
tval.outputs[0].default_value = 3.2 * 400 / FPS
tval.outputs[0].keyframe_insert("default_value", frame=400)

bpy.ops.mesh.primitive_ico_sphere_add(radius=1, subdivisions=1)
proto = bpy.context.object
proto.name = "star_proto"
assign(proto, smat)
proto.hide_render = True
proto.hide_viewport = True
MOON_DIR = Vector((0.06, -0.72, 0.69)).normalized()
moon_pos = MOON_DIR * 120
for k in range(650):
    while True:
        d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0.02, 1)))
        if 0.1 < d.length <= 1:
            break
    d.normalize()
    p = d * 135
    if (p - moon_pos).length < 22:  # garder un ciel propre autour de la lune
        continue
    s = bpy.data.objects.new(f"star{k}", proto.data)
    sc.collection.objects.link(s)
    s.location = p
    sz = random.uniform(0.18, 0.55) * (2.2 if random.random() < 0.06 else 1)
    s.scale = (sz, sz, sz)
    s.visible_shadow = False
# indice : une deuxième étoile déjà éteinte (gris terne), en haut à gauche de la lune
dead = sphere("dead_star", 0.75, moon_pos + Vector((15, 0, 15)), mat("dead", (0.18, 0.18, 0.22), 0.9))

# lune
moon = sphere("moon", 6.0, moon_pos, M["moon"])
_nt = M["moon"].node_tree
_nz = _nt.nodes.new("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 3.0
_cr = _nt.nodes.new("ShaderNodeValToRGB")
_cr.color_ramp.elements[0].color = (0.55, 0.50, 0.42, 1); _cr.color_ramp.elements[1].color = (1.0, 0.90, 0.66, 1)
_cr.color_ramp.elements[0].position = 0.42; _cr.color_ramp.elements[1].position = 0.6
_nt.links.new(_nz.outputs["Fac"], _cr.inputs["Fac"])
_nt.links.new(_cr.outputs["Color"], _nt.nodes["Principled BSDF"].inputs["Emission Color"])
moon.visible_shadow = False
# l'étoile de Lino : juste à droite de la lune (vue de la fenêtre)
cam_eye = Vector((0, -2.6, 5.0))
dvec = (moon_pos - cam_eye).normalized()
right = dvec.cross(Vector((0, 0, 1))).normalized()
up = right.cross(dvec).normalized()
hero_pos = moon_pos + right * 15 + up * 1.5
hmat = mat("hero", (1, 0.85, 0.5), emit=(1.0, 0.80, 0.38), strength=30)
hero = sphere("hero_star", 0.9, hero_pos, hmat)
hero.visible_shadow = False
spark = star_mesh("hero_spark", 4.2, 0.55, 0.05, hmat, points=4)
spark.location = hero_pos
spark.visible_shadow = False


def hero_strength(t, v):
    s = hmat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    s.default_value = v
    s.keyframe_insert("default_value", frame=F(t))


# clignote (« clignoté »), une fois, deux fois, puis s'éteint
for t, v in [(30.3, 30), (36.40, 30), (36.52, 3), (36.66, 30), (36.78, 6), (36.95, 30),
             (37.95, 30), (38.10, 1.0), (38.45, 28),
             (39.05, 28), (39.22, 0.6), (39.60, 22),
             (40.70, 20), (40.95, 5), (41.08, 12), (41.40, 0.0), (43.5, 0.0)]:
    hero_strength(t, v)
# taille de l'étincelle qui suit la luminosité
for t, s_ in [(30.3, 1.0), (36.52, 0.35), (36.66, 1.0), (38.10, 0.15), (38.45, 0.95), (39.22, 0.12),
              (39.6, 0.85), (40.95, 0.4), (41.08, 0.6), (41.40, 0.0), (43.5, 0.0)]:
    for ob in (spark, hero):
        ob.scale = (s_, s_, s_) if ob is spark else (max(s_, 0.001),) * 3
        ob.keyframe_insert("scale", frame=F(t))
# l'étincelle fait face à la caméra du ciel
spark.rotation_euler = (0, 0, 0)
lookdir = (cam_eye - hero_pos).normalized()
spark.rotation_euler = lookdir.to_track_quat("-Y", "Z").to_euler()

# ------------------------------------------------------------------ lumières
bpy.ops.object.light_add(type="SUN", rotation=Euler((math.radians(55), 0, math.radians(200))))
sun = bpy.context.object; sun.data.energy = 0.9; sun.data.color = (0.55, 0.65, 1.0); sun.data.angle = math.radians(3)
bpy.ops.object.light_add(type="AREA", location=(0, 1.2, 4.6), rotation=(math.radians(-90), 0, 0))
ins = bpy.context.object; ins.data.energy = 260; ins.data.size = 2.5; ins.data.color = (1.0, 0.6, 0.28)
bpy.ops.object.light_add(type="AREA", location=(0.5, -6, 6.5), rotation=(math.radians(60), 0, math.radians(10)))
fill = bpy.context.object; fill.data.energy = 120; fill.data.size = 4; fill.data.color = (0.45, 0.55, 1.0)
w = bpy.data.worlds.new("w"); sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.025, 0.06, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6

# ------------------------------------------------------------------ Lino et animation
lino, waist, neck, P = build_kid("lino", (0, -1.6, 2.6), M["scarf"])


def key_rot(o, t, deg_xyz):
    o.rotation_euler = [math.radians(a) for a in deg_xyz]
    o.keyframe_insert("rotation_euler", frame=F(t))


# se penche à la fenêtre puis lève la tête vers le ciel
key_rot(waist, 30.3, (0, 0, 0)); key_rot(waist, 31.4, (0, 0, 0)); key_rot(waist, 32.8, (30, 0, 0))
key_rot(waist, 43.0, (30, 0, -3))
key_rot(neck, 30.3, (0, 0, 0)); key_rot(neck, 32.6, (0, 0, 0)); key_rot(neck, 33.6, (-24, 0, 4))
key_rot(neck, 36.0, (-26, 0, 2)); key_rot(neck, 39.5, (-24, 0, 0)); key_rot(neck, 40.4, (-14, 0, -2))
key_rot(neck, 43.0, (-14, 0, -3))
# bouche : « J'ai dit bonne nuit… »
mo = P["mouth"]


def key_scale(o, t, s):
    o.scale = s
    o.keyframe_insert("scale", frame=F(t))


key_scale(mo, 30.3, (1, 1, 1))
for t0, t1 in [(33.83, 34.0), (34.11, 34.24), (34.57, 34.73), (34.81, 35.05)]:
    key_scale(mo, t0 - 0.03, (1, 1, 1)); key_scale(mo, (t0 + t1) / 2, (0.8, 1, 3.2)); key_scale(mo, t1 + 0.03, (1, 1, 1))
# inquiétude : bouche en « o », sourcils levés
key_scale(mo, 39.45, (1, 1, 1)); key_scale(mo, 39.7, (0.55, 1, 2.6)); key_scale(mo, 43, (0.55, 1, 2.6))
for sx in (-1, 1):
    b = P[f"brow{sx}"]
    b.rotation_euler = (0, 0, 0); b.keyframe_insert("rotation_euler", frame=F(39.4))
    b.location.z += 0.0; b.keyframe_insert("location", frame=F(39.4))
    b.rotation_euler = (0, math.radians(-18 * sx), 0); b.keyframe_insert("rotation_euler", frame=F(39.7))
    b.location.z += 0.05; b.keyframe_insert("location", frame=F(39.7))
# clignements d'yeux
for sx in (-1, 1):
    e = P[f"eye{sx}"]
    base = tuple(e.scale)
    for tb in (31.0, 34.3, 37.3, 40.0):
        e.scale = base; e.keyframe_insert("scale", frame=F(tb) - 2)
        e.scale = (base[0], base[1], base[2] * 0.1); e.keyframe_insert("scale", frame=F(tb))
        e.scale = base; e.keyframe_insert("scale", frame=F(tb) + 2)
    # yeux plus grands à la fin (peur)
    e.scale = base; e.keyframe_insert("scale", frame=F(39.45))
    e.scale = (base[0] * 1.15, base[1], base[2] * 1.2); e.keyframe_insert("scale", frame=F(39.7))

# ------------------------------------------------------------------ caméras et plans
def camera(name, loc, target, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36
    cd.clip_end = 400
    o = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def key_cam(o, t, loc, target, lens=None):
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", frame=F(t))
    if lens:
        o.data.lens = lens
        o.data.keyframe_insert("lens", frame=F(t))


camA = camera("camA", (2.6, -12.5, 1.6), (0, -2, 4.6), 30)
key_cam(camA, 30.3, (2.6, -12.5, 1.6), (0, -2, 4.9), 30)
key_cam(camA, 33.7, (2.0, -10.8, 1.9), (0, -2, 4.8), 30)
camB = camera("camB", (0.9, -5.6, 3.6), (0, -2.5, 4.75), 50)
key_cam(camB, 33.7, (0.9, -5.7, 3.5), (0, -2.5, 4.8), 50)
key_cam(camB, 36.0, (0.8, -5.3, 3.6), (0, -2.5, 4.8), 54)
camC = camera("camC", tuple(cam_eye), tuple(moon_pos + right * 7), 32)
key_cam(camC, 36.0, tuple(cam_eye), tuple(moon_pos + right * 7.5 + up * -6), 30)
key_cam(camC, 39.5, tuple(cam_eye), tuple(moon_pos + right * 7.5 + up * -6), 34)
key_cam(camC, 40.35, tuple(cam_eye), tuple(moon_pos + right * 7.5 + up * -6), 34)
key_cam(camC, 42.95, tuple(cam_eye), tuple(moon_pos + right * 9 + up * -5), 40)
camD = camera("camD", (-0.5, -5.6, 4.3), (0, -2.5, 4.65), 70)
key_cam(camD, 39.5, (-0.5, -5.7, 4.3), (0, -2.5, 4.65), 70)
key_cam(camD, 40.35, (-0.45, -5.4, 4.35), (0, -2.5, 4.65), 80)

for cam, t in [(camA, 30.3), (camB, 33.7), (camC, 36.0), (camD, 39.5), (camC, 40.35)]:
    mk = sc.timeline_markers.new(f"m{t}", frame=F(t))
    mk.camera = cam
sc.camera = camA
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        pass

# ------------------------------------------------------------------ rendu
r = sc.render
r.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = args.samples
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.06
r.use_persistent_data = True
sc.cycles.use_light_tree = True
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3
sc.cycles.diffuse_bounces = 1
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 0
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
r.resolution_x = int(1080 * args.res)
r.resolution_y = int(1920 * args.res)
r.resolution_percentage = 100
r.image_settings.file_format = "PNG"
try:
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
sc.view_settings.exposure = 0.3
sc.frame_start = 1
sc.frame_end = F(42.95)

out = Path(args.out)
out.mkdir(parents=True, exist_ok=True)
if args.frames:
    if "-" in args.frames:
        a, b = map(int, args.frames.split("-"))
        frames = range(a, b + 1)
    else:
        frames = [int(x) for x in args.frames.split(",")]
else:
    frames = range(sc.frame_start, sc.frame_end + 1)
import time
for f in frames:
    p = out / f"f{f:04d}.png"
    if p.exists():
        continue
    sc.frame_set(f)
    # caméra active selon les marqueurs
    cams = [m for m in sorted(sc.timeline_markers, key=lambda m: m.frame) if m.frame <= f]
    if cams:
        sc.camera = cams[-1].camera
    r.filepath = str(p)
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"frame {f} ({sc.camera.name}) {time.time() - t:.1f}s", flush=True)
