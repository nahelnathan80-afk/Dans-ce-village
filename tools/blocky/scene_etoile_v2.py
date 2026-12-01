"""Test « style jeu en blocs » (comme l'exemple) : Lino à sa fenêtre, l'étoile clignote et s'éteint.

  /home/user/bvenv/bin/python tools/blocky/scene_etoile_v2.py --out DIR [--frames a-b | f1,f2] [--samples 10]
Temps voix t -> frame f = round((t - T0) * 30) + 1. Les plans sont rendus séparément puis montés
(flashs blancs, bandeau, sous-titres) par tools/blocky/post_test.py.
"""
import argparse, math, random, sys, time
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Euler

T0, FPS = 30.30, 30
TEX = Path(__file__).resolve().parent / "tex"


def F(t):
    return int(round((t - T0) * FPS)) + 1


ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--frames", default=None)
ap.add_argument("--samples", type=int, default=10)
ap.add_argument("--bounces", type=int, default=2)
ap.add_argument("--fastgi", action="store_true")
ap.add_argument("--threshold", type=float, default=0.08)
args = ap.parse_args(sys.argv[1:])

random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS


def mat(name, color, rough=0.8, emit=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.15
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def img_mat(name, path):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(path))
    t.interpolation = "Cubic"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.1
    return m


def srgb(r, g, b):
    f = lambda c: (c / 255) ** 2.2
    return (f(r), f(g), f(b))


M = {
    "skin": mat("skin", srgb(236, 190, 150)),
    "hair": mat("hair", srgb(70, 42, 26)),
    "sweater": mat("sweater", srgb(40, 62, 130)),
    "pants": mat("pants", srgb(80, 55, 40)),
    "scarf": mat("scarf", srgb(240, 190, 30)),
    "gold": mat("gold", srgb(255, 200, 70), 0.3, emit=srgb(255, 190, 60), strength=1.2),
    "wall": mat("wall", srgb(176, 190, 214)),
    "wall2": mat("wall2", srgb(214, 180, 150)),
    "wall3": mat("wall3", srgb(150, 170, 200)),
    "trim": mat("trim", srgb(120, 80, 50)),
    "roof": mat("roof", srgb(70, 60, 120)),
    "roof2": mat("roof2", srgb(150, 70, 60)),
    "street": mat("street", srgb(110, 112, 125)),
    "stone": mat("stone", srgb(95, 97, 110)),
    "inside": mat("inside", srgb(230, 170, 110)),
    "winglow": mat("winglow", srgb(255, 200, 120), emit=srgb(255, 180, 90), strength=4),
    "lamp": mat("lamp", srgb(255, 210, 120), emit=srgb(255, 190, 90), strength=18),
    "iron": mat("iron", srgb(40, 40, 50), 0.5),
    "moon": mat("moon", srgb(255, 235, 170), emit=srgb(255, 225, 150), strength=1.6),
    "mount": mat("mount", srgb(45, 50, 95)),
}


def assign(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o


def bevel(o, w=0.02):
    md = o.modifiers.new("b", "BEVEL"); md.width = w; md.segments = 1; return o


def box(name, size, loc, m, parent=None, rot=(0, 0, 0), bev=0.015):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    assign(o, m)
    if bev:
        bevel(o, bev)
    if parent:
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc
    if parent:
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def plane(name, size, loc, m, rot, parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = (size[0], size[1], 1)
    assign(o, m)
    if parent:
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


# ------------------------------------------------------------------ personnage en blocs
FACES = ["neutral", "blink", "talk", "up", "up_blink", "up_talk", "worried", "worried_blink"]


def build_kid(name, loc, scarf_m, prefix="lino"):
    L = Vector(loc)
    root = empty(name, L)
    waist = empty(name + "_waist", L + Vector((0, 0, 0.9)), root)
    for sx in (-1, 1):
        box(f"{name}_leg{sx}", (0.36, 0.4, 0.9), L + Vector((0.21 * sx, 0, 0.45)), M["pants"], root)
    box(name + "_torso", (0.92, 0.52, 0.95), L + Vector((0, 0, 1.37)), M["sweater"], waist)
    neck = empty(name + "_neck", L + Vector((0, 0, 1.86)), waist)
    hc = L + Vector((0, 0, 2.33))
    box(name + "_head", (0.92, 0.88, 0.88), hc, M["skin"], neck, bev=0.03)
    faces = {}
    for st in FACES:
        fm = img_mat(f"{prefix}_{st}", TEX / f"{prefix}_{st}.png")
        p = plane(f"{name}_face_{st}", (0.86, 0.82), hc + Vector((0, -0.446, -0.02)), fm, (math.pi / 2, 0, 0), neck)
        p.hide_render = st != "neutral"
        faces[st] = p
    # cheveux en blocs, avec quelques « boucles » cubiques
    box(name + "_hair_top", (1.0, 0.96, 0.26), hc + Vector((0, 0.02, 0.52)), M["hair"], neck)
    box(name + "_hair_back", (1.0, 0.22, 0.75), hc + Vector((0, 0.42, 0.15)), M["hair"], neck)
    for sx in (-1, 1):
        box(f"{name}_hair_side{sx}", (0.12, 0.9, 0.42), hc + Vector((0.49 * sx, 0.02, 0.3)), M["hair"], neck)
    box(name + "_fringe", (0.96, 0.14, 0.2), hc + Vector((0, -0.43, 0.38)), M["hair"], neck)
    for k, (x, y) in enumerate([(-0.32, -0.25), (0.05, -0.3), (0.34, -0.15), (-0.12, 0.1), (0.25, 0.3), (-0.35, 0.3)]):
        box(f"{name}_curl{k}", (0.26, 0.26, 0.2), hc + Vector((x, y, 0.7)), M["hair"], neck, rot=(0, 0, 0.3 * k))
    # écharpe : anneau de blocs + pan qui pend
    for k, (sz, off) in enumerate([((1.0, 0.18, 0.22), (0, -0.31, 0)), ((1.0, 0.18, 0.22), (0, 0.31, 0)),
                                   ((0.18, 0.8, 0.22), (-0.46, 0, 0)), ((0.18, 0.8, 0.22), (0.46, 0, 0))]):
        box(f"{name}_scarf{k}", sz, L + Vector((0, 0, 1.92)) + Vector(off), scarf_m, waist)
    box(name + "_scarftail", (0.22, 0.12, 0.55), L + Vector((0.24, -0.36, 1.62)), scarf_m, waist, rot=(0.12, 0, 0.08))
    # pendentif étoile (petit, doré)
    me = bpy.data.meshes.new("pend"); bm = bmesh.new(); vs = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5; r = 0.1 if k % 2 == 0 else 0.045
        vs.append(bm.verts.new((r * math.cos(a), 0, r * math.sin(a))))
    bm.faces.new(vs); bm.to_mesh(me)
    st = bpy.data.objects.new(name + "_pendant", me); sc.collection.objects.link(st); assign(st, M["gold"])
    sol = st.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.04
    st.location = L + Vector((-0.15, -0.275, 1.5)); st.parent = waist
    st.matrix_parent_inverse = waist.matrix_world.inverted()
    arms = {}
    for sx in (-1, 1):
        sh = empty(f"{name}_sh{sx}", L + Vector((0.6 * sx, 0, 1.75)), waist)
        box(f"{name}_arm{sx}", (0.3, 0.32, 0.8), L + Vector((0.6 * sx, 0, 1.38)), M["sweater"], sh)
        box(f"{name}_hand{sx}", (0.28, 0.3, 0.24), L + Vector((0.6 * sx, 0, 0.88)), M["skin"], sh)
        arms[sx] = sh
    return root, waist, neck, faces, arms


def set_face(faces, t_from, state):
    f = F(t_from)
    for st, p in faces.items():
        p.hide_render = st != state
        p.keyframe_insert("hide_render", frame=f)


def key_rot(o, t, deg):
    o.rotation_euler = [math.radians(a) for a in deg]; o.keyframe_insert("rotation_euler", frame=F(t))


# ------------------------------------------------------------------ décor
def roof(name, x0, x1, y0, y1, z0, h, m):
    me = bpy.data.meshes.new(name)
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), ((x0 + x1) / 2, y0, z0 + h), ((x0 + x1) / 2, y1, z0 + h)]
    me.from_pydata(v, [], [(0, 1, 4), (3, 5, 2), (0, 4, 5, 3), (1, 2, 5, 4), (0, 3, 2, 1)])
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); assign(o, m)
    return o


def house(name, x, y, w, d, h, rh, wm, rm, wins=()):
    box(name, (w, d, h), (x, y + d / 2, h / 2), wm)
    roof(name + "_r", x - w / 2 - 0.35, x + w / 2 + 0.35, y - 0.35, y + d + 0.35, h, rh, rm)
    box(name + "_band", (w + 0.1, d + 0.1, 0.25), (x, y + d / 2, h - 0.12), M["trim"])
    for k, (wx, wz) in enumerate(wins):
        box(f"{name}_w{k}", (0.8, 0.06, 0.95), (x + wx, y - 0.02, wz), M["winglow"], bev=0)
        box(f"{name}_wf{k}", (1.0, 0.08, 1.15), (x + wx, y + 0.0, wz), M["trim"], bev=0)
        box(f"{name}_wc{k}", (0.08, 0.1, 0.95), (x + wx, y - 0.04, wz), M["trim"], bev=0)


# maison de Lino : façade à y=-2, fenêtre carrée (largeur 2.2, de z=3.4 à 5.4)
box("lh_left", (2.9, 6, 6), (-2.55, 1, 3), M["wall"])
box("lh_right", (2.9, 6, 6), (2.55, 1, 3), M["wall"])
box("lh_bottom", (2.2, 6, 3.4), (0, 1, 1.7), M["wall"])
box("lh_top", (2.2, 6, 0.6), (0, 1, 5.7), M["wall"])
box("lh_inside_back", (2.2, 0.2, 2.0), (0, 2.6, 4.4), M["inside"], bev=0)
_rw = mat("roomwall", srgb(120, 150, 205))
box("room_l", (0.1, 4.6, 2.0), (-1.06, 0.3, 4.4), _rw, bev=0)
box("room_r", (0.1, 4.6, 2.0), (1.06, 0.3, 4.4), _rw, bev=0)
box("room_b", (2.1, 0.1, 2.0), (0, 2.5, 4.4), _rw, bev=0)
box("shelf", (1.2, 0.3, 0.08), (-0.3, 2.35, 4.9), M["trim"])
for _k in range(6):
    box(f"book{_k}", (0.12, 0.22, 0.3 + 0.04 * (_k % 3)), (-0.75 + 0.15 * _k, 2.33, 5.1), mat(f"bk{_k}", srgb(*[(220,80,80),(80,170,90),(240,200,70),(90,120,220),(200,120,200),(240,150,60)][_k])), bev=0.005)
box("poster", (0.7, 0.05, 0.5), (0.55, 2.43, 4.65), mat("poster", srgb(250, 220, 120), emit=srgb(250, 210, 110), strength=0.3), bev=0)
box("bed", (1.2, 1.4, 0.4), (0.4, 1.4, 3.6), mat("bed", srgb(220, 90, 80)))
box("lh_floor", (2.2, 4.6, 0.1), (0, 0.3, 3.35), M["trim"], bev=0)
box("lh_ceiling", (2.2, 4.6, 0.1), (0, 0.3, 5.45), M["inside"], bev=0)
box("lh_band", (8.1, 6.1, 0.3), (0, 1, 6.0), M["trim"])
roof("lh_roof", -4.4, 4.4, -2.45, 4.45, 6.0, 3.4, M["roof"])
# cadre de fenêtre, volets, rebord
box("wf_top", (2.6, 0.25, 0.25), (0, -2.05, 5.52), M["trim"])
box("wf_bot", (2.8, 0.55, 0.22), (0, -2.15, 3.3), M["trim"])
for sx in (-1, 1):
    box(f"wf_side{sx}", (0.25, 0.25, 2.35), (1.22 * sx, -2.05, 4.42), M["trim"])
    box(f"shutter{sx}", (0.9, 0.12, 2.1), (1.85 * sx, -2.12, 4.42), mat(f"sh{sx}", srgb(90, 130, 90)))
box("door", (1.3, 0.12, 2.3), (-2.2, -2.05, 1.15), M["trim"])
box("lantern_arm", (0.1, 0.7, 0.1), (2.3, -2.35, 5.3), M["iron"])
box("lantern", (0.4, 0.4, 0.55), (2.3, -2.7, 4.95), M["lamp"])
box("lantern_cap", (0.5, 0.5, 0.12), (2.3, -2.7, 5.28), M["iron"])
bpy.ops.object.light_add(type="POINT", location=(2.3, -3.0, 4.9))
lp = bpy.context.object; lp.data.energy = 120; lp.data.color = (1.0, 0.7, 0.35); lp.data.shadow_soft_size = 0.3
bpy.ops.object.light_add(type="POINT", location=(0, 1.0, 4.6))
li = bpy.context.object; li.data.energy = 140; li.data.color = (1.0, 0.72, 0.45); li.data.shadow_soft_size = 0.6

house("hL", -8.2, -1.0, 6.0, 6, 5.0, 2.8, M["wall2"], M["roof2"], [(-1.4, 3.6), (1.4, 3.6), (0, 1.5)])
house("hR", 8.4, -1.4, 6.2, 6, 6.8, 3.2, M["wall3"], M["roof"], [(-1.5, 4.8), (1.5, 4.8), (-1.5, 2.0)])
house("hF1", -16, 4, 6, 5, 8, 3.0, M["wall"], M["roof2"], [(0, 6), (-1.4, 3)])
house("hF2", 16.5, 3, 6, 5, 9, 3.4, M["wall2"], M["roof"], [(1.2, 6.6), (-1.2, 3.6)])
for k, x in enumerate((-13, -6.5, 0, 6.5, 13)):
    hh = 4.5 + (k % 3) * 1.3
    house(f"hO{k}", x, -24, 6, 5, hh, 2.8, [M["wall2"], M["wall3"], M["wall"]][k % 3], M["roof2"] if k % 2 else M["roof"],
          [(-1.4, hh - 1.6), (1.4, hh - 1.6)])
box("street", (80, 40, 0.2), (0, -12, -0.1), M["street"], bev=0)
for k in range(40):  # pavés en relief
    box(f"pave{k}", (random.uniform(0.6, 1.2), random.uniform(0.6, 1.2), 0.08),
        (random.uniform(-10, 10), random.uniform(-20, -3), 0.02), M["stone"], bev=0)
# tour de la Gardienne au loin + montagne en blocs
box("tower", (3, 3, 26), (-26, 44, 13), M["wall3"])
roof("tower_r", -28, -24, 42.5, 45.5, 26, 4, M["roof"])
box("tower_w", (1.2, 0.1, 1.4), (-26, 42.45, 22), M["winglow"], bev=0)
for k in range(16):
    x = -70 + k * 9
    hgt = 12 + 16 * math.exp(-((x + 26) / 26) ** 2) + random.uniform(0, 5)
    box(f"mt{k}", (9.2, 14, hgt * 2), (x, 54, 0), M["mount"], bev=0)

# ------------------------------------------------------------------ ciel
bpy.ops.mesh.primitive_uv_sphere_add(radius=160, segments=48, ring_count=24)
dome = bpy.context.object
dm = bpy.data.materials.new("sky"); dm.use_nodes = True; nt = dm.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
o_ = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ")
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -10; mr.inputs["From Max"].default_value = 120
cr = nt.nodes.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].color = (*srgb(120, 80, 170), 1)
cr.color_ramp.elements[1].color = (*srgb(18, 28, 80), 1)
e = cr.color_ramp.elements.new(0.3); e.color = (*srgb(55, 55, 140), 1)
nt.links.new(tc.outputs["Object"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
nt.links.new(mr.outputs["Result"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], em.inputs["Color"])
nt.links.new(em.outputs[0], o_.inputs["Surface"])
assign(dome, dm); dome.visible_shadow = False

# étoiles = petits cubes dorés qui scintillent
smat = bpy.data.materials.new("stars"); smat.use_nodes = True; nt = smat.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
o_ = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (*srgb(255, 215, 120), 1)
oi = nt.nodes.new("ShaderNodeObjectInfo"); tv = nt.nodes.new("ShaderNodeValue")
m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; m1.inputs[1].default_value = 40
a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = "ADD"
s1 = nt.nodes.new("ShaderNodeMath"); s1.operation = "SINE"
ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = 4; ma.inputs[2].default_value = 7
nt.links.new(oi.outputs["Random"], m1.inputs[0]); nt.links.new(m1.outputs[0], a1.inputs[0])
nt.links.new(tv.outputs[0], a1.inputs[1]); nt.links.new(a1.outputs[0], s1.inputs[0])
nt.links.new(s1.outputs[0], ma.inputs[0]); nt.links.new(ma.outputs[0], em.inputs["Strength"])
nt.links.new(em.outputs[0], o_.inputs["Surface"])
tv.outputs[0].default_value = 0; tv.outputs[0].keyframe_insert("default_value", frame=1)
tv.outputs[0].default_value = 3.0 * 400 / FPS; tv.outputs[0].keyframe_insert("default_value", frame=400)
for fc in (dm.node_tree.animation_data.action.fcurves if dm.node_tree.animation_data else []):
    pass
bpy.ops.mesh.primitive_cube_add(size=1); proto = bpy.context.object; assign(proto, smat)
proto.hide_render = True; proto.hide_viewport = True
MOON = Vector((0.05, -0.74, 0.67)).normalized() * 125
for k in range(520):
    while True:
        d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0.03, 1)))
        if 0.1 < d.length <= 1:
            break
    p = d.normalized() * 140
    if (p - MOON).length < 26:
        continue
    s = bpy.data.objects.new(f"st{k}", proto.data); sc.collection.objects.link(s)
    s.location = p; z = random.uniform(0.35, 0.8) * (1.8 if random.random() < 0.07 else 1)
    s.scale = (z, z, z); s.rotation_euler = (random.random() * 3, random.random() * 3, random.random() * 3)
    s.visible_shadow = False
# indice : une deuxième étoile déjà éteinte (cube gris terne)
box("dead_star", (1.1, 1.1, 1.1), MOON + Vector((17, 0, 16)), mat("dead", srgb(70, 72, 85)), bev=0, rot=(0.5, 0.6, 0.2))
bpy.ops.mesh.primitive_ico_sphere_add(radius=7, subdivisions=2, location=MOON)
moon = bpy.context.object; assign(moon, M["moon"]); moon.visible_shadow = False
eye = Vector((0, -2.9, 5.0))
dv = (MOON - eye).normalized(); right = dv.cross(Vector((0, 0, 1))).normalized(); upv = right.cross(dv).normalized()
HERO = MOON + right * 17 + upv * 1.5
hm = mat("hero", srgb(255, 200, 60), emit=srgb(255, 185, 50), strength=16)
hero = empty("hero", HERO)
look = (eye - HERO).normalized().to_track_quat("-Y", "Z").to_euler()
hero.rotation_euler = look
for k, (sz, rot) in enumerate([((3.0, 0.6, 3.0), (0, 0, 0)), ((1.0, 0.6, 9.0), (0, 0, 0)), ((9.0, 0.6, 1.0), (0, 0, 0))]):
    b = box(f"hero{k}", sz, HERO, hm, bev=0)
    b.parent = hero; b.matrix_parent_inverse = hero.matrix_world.inverted(); b.visible_shadow = False
hs = hm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for t, v, s in [(30.3, 16, 1), (36.40, 16, 1), (36.52, 2, 0.5), (36.66, 16, 1), (36.80, 4, 0.6), (36.95, 16, 1),
                (37.95, 16, 1), (38.10, 0.4, 0.25), (38.45, 15, 1),
                (39.05, 15, 1), (39.22, 0.3, 0.2), (39.60, 12, 0.9),
                (40.70, 11, 0.9), (40.95, 3, 0.5), (41.08, 7, 0.7), (41.40, 0, 0.001), (44, 0, 0.001)]:
    hs.default_value = v; hs.keyframe_insert("default_value", frame=F(t))
    hero.scale = (s, s, s); hero.keyframe_insert("scale", frame=F(t))

# ------------------------------------------------------------------ lumière (claire, façon jeu)
bpy.ops.object.light_add(type="SUN", rotation=Euler((math.radians(50), 0, math.radians(205))))
sun = bpy.context.object; sun.data.energy = 2.2; sun.data.color = srgb(170, 190, 255); sun.data.angle = math.radians(8)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (*srgb(110, 120, 190), 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9

# ------------------------------------------------------------------ Lino + animation
lino, waist, neck, faces, arms = build_kid("lino", (0, -1.25, 3.4 - 0.9 - 0.55), M["scarf"])
# mains posées sur le rebord
for sx in (-1, 1):
    arms[sx].rotation_euler = (math.radians(70), 0, 0)
key_rot(waist, 30.3, (0, 0, 0)); key_rot(waist, 31.2, (0, 0, 0)); key_rot(waist, 32.6, (24, 0, 0)); key_rot(waist, 43, (24, 0, -3))
key_rot(neck, 30.3, (0, 0, 0)); key_rot(neck, 32.4, (0, 0, 0)); key_rot(neck, 33.4, (-22, 0, 4))
key_rot(neck, 39.4, (-20, 0, 2)); key_rot(neck, 39.7, (-8, 0, -4)); key_rot(neck, 43, (-8, 0, -6))
# petit balancement de respiration
for k, t in enumerate([30.3 + 0.8 * i for i in range(17)]):
    lino.location.z = (3.4 - 0.9 - 0.55) + (0.015 if k % 2 else 0); lino.keyframe_insert("location", frame=F(t))
seq = [(30.3, "neutral"), (31.0, "blink"), (31.12, "neutral"), (32.6, "up"), (33.83, "up_talk"), (34.0, "up"),
       (34.11, "up_talk"), (34.24, "up"), (34.4, "up_blink"), (34.52, "up"), (34.57, "up_talk"), (34.73, "up"),
       (34.81, "up_talk"), (35.05, "up"), (37.2, "up_blink"), (37.32, "up"), (39.45, "worried"),
       (40.1, "worried_blink"), (40.22, "worried")]
for t, stt in seq:
    set_face(faces, t, stt)
for fc in []:
    pass

# ------------------------------------------------------------------ caméras
def camera(name, lens):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36; cd.clip_end = 500
    o = bpy.data.objects.new(name, cd); sc.collection.objects.link(o); return o


def key_cam(o, t, loc, tgt, lens):
    o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.keyframe_insert("location", frame=F(t)); o.keyframe_insert("rotation_euler", frame=F(t))
    o.data.lens = lens; o.data.keyframe_insert("lens", frame=F(t))


camA = camera("camA", 28)
key_cam(camA, 30.3, (2.4, -13.0, 2.2), (0, -2, 4.6), 28)
key_cam(camA, 33.7, (1.6, -10.2, 2.9), (0, -2, 4.7), 28)
camB = camera("camB", 45)
key_cam(camB, 33.7, (0.7, -6.4, 4.3), (0, -2.4, 4.6), 42)
key_cam(camB, 36.0, (0.6, -5.8, 4.35), (0, -2.4, 4.6), 45)
camC = camera("camC", 30)
key_cam(camC, 36.0, tuple(eye), tuple(MOON + right * 8.5 - upv * 7), 30)
key_cam(camC, 39.5, tuple(eye), tuple(MOON + right * 8.5 - upv * 7), 33)
camD = camera("camD", 60)
key_cam(camD, 39.5, (-0.6, -6.2, 4.5), (0, -2.4, 4.5), 55)
key_cam(camD, 40.35, (-0.5, -5.6, 4.55), (0, -2.4, 4.5), 62)
camE = camera("camE", 34)
key_cam(camE, 40.35, tuple(eye), tuple(MOON + right * 8.5 - upv * 7), 34)
key_cam(camE, 42.95, tuple(eye), tuple(MOON + right * 11 - upv * 5), 42)
SHOTS = [(camA, 30.3), (camB, 33.7), (camC, 36.0), (camD, 39.5), (camE, 40.35)]

# interpolation linéaire pour les caméras (mouvement régulier, sans à-coups)
for o in bpy.data.objects:
    ad = o.animation_data
    if o.type == "CAMERA" and ad and ad.action:
        try:
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
        except AttributeError:
            pass

# ------------------------------------------------------------------ rendu
for _m in bpy.data.materials:
    if _m.name in ("stars", "sky", "hero", "moon", "winglow", "gold", "dead") or _m.name.startswith("lino_"):
        try:
            _m.cycles.emission_sampling = "NONE"
        except Exception:
            pass
r = sc.render
r.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = args.samples
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = args.threshold
sc.cycles.use_denoising = True; sc.cycles.max_bounces = args.bounces; sc.cycles.diffuse_bounces = min(1, args.bounces)
if args.fastgi:
    sc.cycles.use_fast_gi = True; sc.world.light_settings.ao_factor = 1.0 if hasattr(sc.world, "light_settings") else 0; sc.cycles.ao_bounces_render = 1
sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 0
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.image_settings.file_format = "PNG"
try:
    sc.view_settings.view_transform = "Standard"
except Exception:
    pass
sc.frame_start, sc.frame_end = 1, F(42.95)
out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
if args.frames and "-" in args.frames:
    a, b = map(int, args.frames.split("-")); frames = range(a, b + 1)
elif args.frames:
    frames = [int(x) for x in args.frames.split(",")]
else:
    frames = range(sc.frame_start, sc.frame_end + 1)
for f in frames:
    p = out / f"f{f:04d}.png"
    if p.exists():
        continue
    sc.frame_set(f)
    sc.camera = [c for c, t in SHOTS if F(t) <= f][-1]
    r.filepath = str(p)
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"frame {f} ({sc.camera.name}) {time.time() - t:.1f}s", flush=True)
