"""Bibliothèque Blender pour les épisodes « style jeu en blocs ».

Temps : t en secondes de la voix. Frame Blender = round(t*30) + 1 ; image globale g = round(t*30).
"""
import math
import os
import random
import time
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Euler

FPS = 30
TEX = Path(__file__).resolve().parent / "tex2"
sc = None


def F(t):
    return int(round(t * FPS)) + 1


def srgb(r, g, b):
    f = lambda c: (c / 255) ** 2.2
    return (f(r), f(g), f(b))


# ------------------------------------------------------------------ scène / matériaux
_M = {}


def reset():
    global sc, _M
    _LAST_EUL.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    _M = {}
    return sc


def mat(name, color=None, rough=0.8, emit=None, strength=0.0, sample=True):
    if name in _M:
        return _M[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    if color:
        b.inputs["Base Color"].default_value = (*srgb(*color), 1)
    b.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.15
    if emit:
        b.inputs["Emission Color"].default_value = (*srgb(*emit), 1)
        b.inputs["Emission Strength"].default_value = strength
        if not sample:
            m.cycles.emission_sampling = "NONE"
    _M[name] = m
    return m


def img_mat(name, path, emit=0.0):
    if name in _M:
        return _M[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(path), check_existing=True)
    t.interpolation = "Cubic"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    if emit:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    b.inputs["Roughness"].default_value = 0.85
    if "Specular IOR Level" in b.inputs:
        b.inputs["Specular IOR Level"].default_value = 0.1
    m.cycles.emission_sampling = "NONE"
    _M[name] = m
    return m


def assign(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


def _world(o):
    """Matrice monde calculée à la main (matrix_world n'est à jour qu'après une mise à jour du depsgraph)."""
    m = o.matrix_basis.copy()
    if o.parent:
        m = _world(o.parent) @ o.matrix_parent_inverse @ m
    return m


def _parent(o, p):
    if p:
        o.parent = p
        o.matrix_parent_inverse = _world(p).inverted()


_CUBE_F = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]


def box(name, size, loc, m, parent=None, rot=(0, 0, 0), bev=0.015):
    """Cube créé directement en données (bien plus rapide que bpy.ops sur une grosse scène)."""
    x, y, z = (size[0] / 2, size[1] / 2, size[2] / 2)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], _CUBE_F)
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for k, li in enumerate(poly.loop_indices):
            uv.data[li].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][k]
    me.update()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    assign(o, m)
    if bev:
        md = o.modifiers.new("b", "BEVEL"); md.width = bev; md.segments = 1
    _parent(o, parent)
    return o


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    sc.collection.objects.link(o)
    o.location = loc
    _parent(o, parent)
    return o


def plane(name, size, loc, m, rot, parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    assign(o, m)
    _parent(o, parent)
    return o


def prism(name, x0, x1, y0, y1, z0, h, m):
    me = bpy.data.meshes.new(name)
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), ((x0 + x1) / 2, y0, z0 + h), ((x0 + x1) / 2, y1, z0 + h)]
    me.from_pydata(v, [], [(0, 1, 4), (3, 5, 2), (0, 4, 5, 3), (1, 2, 5, 4), (0, 3, 2, 1)])
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    assign(o, m)
    return o


def pyramid(name, loc, r, h, m, verts=4, rot=(0, 0, math.pi / 4), parent=None):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    assign(o, m)
    _parent(o, parent)
    return o


def star_obj(name, r_out, r_in, depth, m, points=5):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(((r_out if k % 2 == 0 else r_in) * math.cos(math.pi / 2 + k * math.pi / points), 0,
                        (r_out if k % 2 == 0 else r_in) * math.sin(math.pi / 2 + k * math.pi / points)))
          for k in range(points * 2)]
    bm.faces.new(vs)
    bm.to_mesh(me)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    assign(o, m)
    md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = depth
    return o


def key(o, path, t, value=None, interp=None):
    if value is not None:
        setattr(o, path, value)
    o.keyframe_insert(path, frame=F(t))


def rot(o, t, deg):
    o.rotation_euler = [math.radians(a) for a in deg]
    o.keyframe_insert("rotation_euler", frame=F(t))


def loc(o, t, xyz):
    o.location = xyz
    o.keyframe_insert("location", frame=F(t))


def linear_all():
    for o in list(bpy.data.objects) + list(bpy.data.materials) + list(bpy.data.cameras):
        ad = getattr(o, "animation_data", None)
        acts = []
        if ad and ad.action:
            acts.append(ad.action)
        nt = getattr(o, "node_tree", None)
        if nt and nt.animation_data and nt.animation_data.action:
            acts.append(nt.animation_data.action)
        for a in acts:
            try:
                for fc in a.fcurves:
                    for kp in fc.keyframe_points:
                        if kp.interpolation == "BEZIER":
                            kp.interpolation = "LINEAR"
            except AttributeError:
                for layer in getattr(a, "layers", []):
                    for strip in layer.strips:
                        for cb in strip.channelbags:
                            for fc in cb.fcurves:
                                for kp in fc.keyframe_points:
                                    if kp.interpolation == "BEZIER":
                                        kp.interpolation = "LINEAR"


# ------------------------------------------------------------------ personnages
STATES = ["neutral", "blink", "talk", "up", "up_blink", "up_talk", "worried", "worried_blink",
          "smile", "blank", "shock", "kiss", "growl", "sleep", "peek", "glint"]

PAL = {
    "skin_lino": (236, 190, 150), "skin_double": (228, 186, 152), "skin_mother": (240, 198, 162),
    "skin_keeper": (232, 196, 170), "skin_friend": (190, 135, 95), "skin_girl": (245, 205, 170),
    "skin_kid2": (225, 175, 135), "skin_baby": (250, 210, 180),
    "skin_jules": (238, 196, 160), "skin_father": (226, 180, 140),
}


class Char:
    def __init__(self, name, faces, root, waist, neck, arms, legs, head_h):
        self.name, self.faces, self.root, self.waist, self.neck = name, faces, root, waist, neck
        self.arms, self.legs, self.head_h = arms, legs, head_h
        self._face_keys = []

    # --- visage
    def face(self, t, state):
        if state not in self.faces:
            state = "neutral"
        self._face_keys.append((t, state))

    def talk(self, t0, t1, base="neutral", rate=0.13):
        talk = {"neutral": "talk", "up": "up_talk", "worried": "talk", "smile": "talk", "blank": "talk"}.get(base, "talk")
        t = t0
        k = 0
        while t < t1:
            self.face(t, talk if k % 2 == 0 else base)
            t += rate * (1.0 if k % 2 == 0 else 0.8)
            k += 1
        self.face(t1, base)

    def finalize_faces(self, t_start, t_end, blinks=True):
        keys = sorted(self._face_keys)
        if blinks:
            # clignement toutes les ~2,5 s si l'état le permet
            bl = {"neutral": "blink", "up": "up_blink", "worried": "worried_blink", "smile": "blink", "shock": "blink"}
            t = t_start + 0.9
            extra = []
            while t < t_end:
                cur = [s for tt, s in keys if tt <= t]
                st = cur[-1] if cur else "neutral"
                nxt = [tt for tt, s in keys if tt > t]
                if st in bl and (not nxt or nxt[0] - t > 0.2):
                    extra += [(t, bl[st]), (t + 0.12, st)]
                t += 2.6
            keys = sorted(keys + extra)
        if not keys or keys[0][0] > t_start:
            keys = [(t_start - 1, keys[0][1] if keys else "neutral")] + keys
        for t, st in keys:
            for s, p in self.faces.items():
                p.hide_render = s != st
                p.keyframe_insert("hide_render", frame=F(t))

    # --- mouvements
    def walk(self, t0, t1, p0, p1, step=0.5, amp=28, run=False):
        """Marche/course en ligne droite de p0 à p1 (orientation automatique)."""
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        yaw = math.atan2(d.x, -d.y)  # le personnage regarde -Y par défaut
        self.root.rotation_euler = (0, 0, yaw)
        self.root.keyframe_insert("rotation_euler", frame=F(t0))
        self.root.keyframe_insert("rotation_euler", frame=F(t1))
        loc(self.root, t0, p0)
        loc(self.root, t1, p1)
        if run:
            rot(self.waist, t0, (14, 0, 0)); rot(self.waist, t1, (14, 0, 0))
        n = max(1, int((t1 - t0) / step * 2))
        for k in range(n + 1):
            t = t0 + (t1 - t0) * k / n
            s = 1 if k % 2 == 0 else -1
            for side, hip in self.legs.items():
                rot(hip, t, (amp * s * side, 0, 0))
            for side, sh in self.arms.items():
                rot(sh, t, (-amp * 1.1 * s * side, 0, 0))
        for side, hip in self.legs.items():
            rot(hip, t1 + 0.15, (0, 0, 0))
        for side, sh in self.arms.items():
            rot(sh, t1 + 0.15, (0, 0, 0))

    def breathe(self, t0, t1, amp=0.012):
        z0 = self.waist.location.z
        k = 0
        t = t0
        while t <= t1:
            self.waist.location.z = z0 + (amp if k % 2 else 0)
            self.waist.keyframe_insert("location", frame=F(t))
            t += 0.9; k += 1


def _face_planes(name, prefix, hc, size, neck, front=-1):
    faces = {}
    for st in STATES:
        p = TEX / f"{prefix}_{st}.png"
        if not p.exists():
            continue
        fm = img_mat(f"{prefix}_{st}", p)
        pl = plane(f"{name}_face_{st}", (size[0], size[1]), hc + Vector((0, front * (size[2] + 0.006), -0.02)), fm,
                   (math.pi / 2, 0, 0), neck)
        pl.hide_render = st != "neutral"
        faces[st] = pl
    return faces


def kid(name, pos, face="lino", sweater=(40, 62, 130), pants=(80, 55, 40), scarf=(240, 190, 30),
        hair=(70, 42, 26), hair_style="curly", cap=None, pendant=True, scale=1.0, shoes=None):
    L = Vector(pos)
    root = empty(name, L)
    holder = empty(name + "_s", L, root)
    holder.scale = (scale, scale, scale)
    waist = empty(name + "_waist", L + Vector((0, 0, 0.9)), holder)
    legs = {}
    for sx in (-1, 1):
        hip = empty(f"{name}_hip{sx}", L + Vector((0.21 * sx, 0, 0.9)), holder)
        box(f"{name}_leg{sx}", (0.36, 0.4, 0.9), L + Vector((0.21 * sx, 0, 0.45)), mat(f"pants_{name}", pants), hip)
        box(f"{name}_shoe{sx}", (0.38, 0.5, 0.14), L + Vector((0.21 * sx, -0.05, 0.07)),
            mat(f"shoe_{name}", shoes) if shoes else mat("shoe", (60, 40, 30)), hip)
        legs[sx] = hip
    box(name + "_torso", (0.92, 0.52, 0.95), L + Vector((0, 0, 1.37)), mat(f"sw_{name}", sweater), waist)
    neck = empty(name + "_neck", L + Vector((0, 0, 1.86)), waist)
    hc = L + Vector((0, 0, 2.33))
    skin = mat(f"skin_{face}", PAL.get(f"skin_{face}", (236, 190, 150)))
    box(name + "_head", (0.92, 0.88, 0.88), hc, skin, neck, bev=0.03)
    faces = _face_planes(name, face, hc, (0.86, 0.82, 0.44), neck)
    hm = mat(f"hair_{name}", hair)
    box(name + "_hair_top", (1.0, 0.96, 0.26), hc + Vector((0, 0.02, 0.52)), hm, neck)
    box(name + "_hair_back", (1.0, 0.22, 0.75), hc + Vector((0, 0.42, 0.15)), hm, neck)
    for sx in (-1, 1):
        box(f"{name}_hair_side{sx}", (0.12, 0.9, 0.42), hc + Vector((0.49 * sx, 0.02, 0.3)), hm, neck)
    box(name + "_fringe", (0.96, 0.14, 0.2), hc + Vector((0, -0.43, 0.38)), hm, neck)
    if hair_style == "curly":
        for k, (x, y) in enumerate([(-0.32, -0.25), (0.05, -0.3), (0.34, -0.15), (-0.12, 0.1), (0.25, 0.3), (-0.35, 0.3)]):
            box(f"{name}_curl{k}", (0.26, 0.26, 0.2), hc + Vector((x, y, 0.7)), hm, neck, rot=(0, 0, 0.3 * k))
    elif hair_style == "pigtails":
        for sx in (-1, 1):
            box(f"{name}_tail{sx}", (0.22, 0.22, 0.5), hc + Vector((0.62 * sx, 0.1, 0.05)), hm, neck)
    if cap:
        box(name + "_cap", (1.04, 1.0, 0.24), hc + Vector((0, 0.0, 0.6)), mat(f"cap_{name}", cap), neck)
        box(name + "_visor", (0.9, 0.4, 0.06), hc + Vector((0, -0.6, 0.5)), mat(f"cap_{name}", cap), neck)
    if scarf:
        sm = mat(f"scarf_{name}", scarf, rough=0.95)
        for k, (sz, off) in enumerate([((1.0, 0.18, 0.22), (0, -0.31, 0)), ((1.0, 0.18, 0.22), (0, 0.31, 0)),
                                       ((0.18, 0.8, 0.22), (-0.46, 0, 0)), ((0.18, 0.8, 0.22), (0.46, 0, 0))]):
            box(f"{name}_scarf{k}", sz, L + Vector((0, 0, 1.92)) + Vector(off), sm, waist)
        box(name + "_scarftail", (0.22, 0.12, 0.55), L + Vector((0.24, -0.36, 1.62)), sm, waist, rot=(0.12, 0, 0.08))
    if pendant:
        st = star_obj(name + "_pendant", 0.1, 0.045, 0.04, mat("gold", (255, 200, 70), 0.3, emit=(255, 190, 60), strength=1.2))
        st.location = L + Vector((-0.15, -0.275, 1.5))
        _parent(st, waist)
    arms = {}
    for sx in (-1, 1):
        sh = empty(f"{name}_sh{sx}", L + Vector((0.6 * sx, 0, 1.75)), waist)
        box(f"{name}_arm{sx}", (0.3, 0.32, 0.8), L + Vector((0.6 * sx, 0, 1.38)), mat(f"sw_{name}", sweater), sh)
        box(f"{name}_hand{sx}", (0.28, 0.3, 0.24), L + Vector((0.6 * sx, 0, 0.88)), skin, sh)
        arms[sx] = sh
    return Char(name, faces, root, waist, neck, arms, legs, 2.33 * scale)


def adult(name, pos, face="mother", dress=(235, 225, 205), hair=(110, 70, 40), hair_style="bun", cape=False,
          braid=None, glasses=False):
    L = Vector(pos)
    root = empty(name, L)
    waist = empty(name + "_waist", L + Vector((0, 0, 1.2)), root)
    legs = {}
    for sx in (-1, 1):
        hip = empty(f"{name}_hip{sx}", L + Vector((0.24 * sx, 0, 1.2)), root)
        box(f"{name}_leg{sx}", (0.4, 0.44, 1.2), L + Vector((0.24 * sx, 0, 0.6)), mat(f"leg_{name}", dress), hip)
        legs[sx] = hip
    dm = mat(f"dress_{name}", dress)
    # robe longue (chemise de nuit) : tronc + jupe évasée
    box(name + "_torso", (1.05, 0.6, 1.15), L + Vector((0, 0, 1.78)), dm, waist)
    box(name + "_skirt", (1.25, 0.72, 1.3), L + Vector((0, 0, 0.75)), dm, root)
    neck = empty(name + "_neck", L + Vector((0, 0, 2.36)), waist)
    hc = L + Vector((0, 0, 2.88))
    skin = mat(f"skin_{face}", PAL.get(f"skin_{face}", (236, 195, 165)))
    box(name + "_head", (1.0, 0.95, 0.95), hc, skin, neck, bev=0.03)
    faces = _face_planes(name, face, hc, (0.94, 0.9, 0.475), neck)
    hm = mat(f"hair_{name}", hair)
    box(name + "_hair_top", (1.08, 1.04, 0.24), hc + Vector((0, 0.02, 0.56)), hm, neck)
    box(name + "_hair_back", (1.08, 0.22, 0.9), hc + Vector((0, 0.47, 0.1)), hm, neck)
    for sx in (-1, 1):
        box(f"{name}_hair_side{sx}", (0.12, 0.98, 0.5), hc + Vector((0.53 * sx, 0.02, 0.28)), hm, neck)
    if hair_style == "bun":
        box(name + "_bun", (0.45, 0.4, 0.42), hc + Vector((0, 0.68, 0.0)), hm, neck)
    if braid:
        bm_ = mat(f"braid_{name}", braid)
        for k in range(7):
            box(f"{name}_braid{k}", (0.24, 0.24, 0.26), hc + Vector((0.42, -0.25, -0.35 - 0.26 * k)), bm_, neck,
                rot=(0, 0, 0.4 * (k % 2)))
    if cape:
        cm = img_mat("cape", TEX / "cape.png")
        box(name + "_cape", (1.5, 0.9, 2.3), L + Vector((0, 0.18, 1.5)), cm, waist, bev=0.03)
        box(name + "_collar", (1.6, 1.0, 0.25), L + Vector((0, 0.1, 2.38)), cm, waist)
    arms = {}
    sleeve = mat("cape", None) if cape else dm
    for sx in (-1, 1):
        sh = empty(f"{name}_sh{sx}", L + Vector((0.72 * sx, 0, 2.25)), waist)
        box(f"{name}_arm{sx}", (0.34, 0.36, 0.95), L + Vector((0.72 * sx, -0.05, 1.8)),
            _M["cape"] if cape else dm, sh)
        box(f"{name}_hand{sx}", (0.3, 0.32, 0.26), L + Vector((0.72 * sx, -0.05, 1.22)), skin, sh)
        arms[sx] = sh
    return Char(name, faces, root, waist, neck, arms, legs, 2.88)


def cat(name, pos, yaw=0):
    L = Vector(pos)
    root = empty(name, L)
    m = mat("catfur", (30, 30, 36))
    box(name + "_body", (0.34, 0.7, 0.34), L + Vector((0, 0.2, 0.42)), m, root)
    for k, (x, y) in enumerate([(-0.12, -0.05), (0.12, -0.05), (-0.12, 0.45), (0.12, 0.45)]):
        box(f"{name}_leg{k}", (0.1, 0.1, 0.3), L + Vector((x, y, 0.15)), m, root)
    neck = empty(name + "_neck", L + Vector((0, -0.12, 0.6)), root)
    hc = L + Vector((0, -0.2, 0.78))
    box(name + "_head", (0.44, 0.4, 0.4), hc, m, neck)
    faces = _face_planes(name, "cat", hc, (0.42, 0.38, 0.2), neck)
    for sx in (-1, 1):
        pyramid(f"{name}_ear{sx}", hc + Vector((0.14 * sx, 0, 0.28)), 0.1, 0.18, m, parent=neck)
    for k in range(5):
        box(f"{name}_tail{k}", (0.07, 0.07, 0.14), L + Vector((0, 0.58 + 0.03 * k, 0.5 + 0.13 * k)), m, root,
            rot=(-0.3 * k, 0, 0))
    root.rotation_euler = (0, 0, yaw)
    return Char(name, faces, root, root, neck, {}, {}, 0.78)


def dog(name, pos, yaw=0):
    L = Vector(pos)
    root = empty(name, L)
    m = mat("dogfur", (214, 180, 130)); m2 = mat("dogear", (140, 95, 60))
    box(name + "_body", (0.55, 1.0, 0.5), L + Vector((0, 0.25, 0.6)), m, root)
    for k, (x, y) in enumerate([(-0.18, -0.12), (0.18, -0.12), (-0.18, 0.62), (0.18, 0.62)]):
        box(f"{name}_leg{k}", (0.16, 0.16, 0.38), L + Vector((x, y, 0.19)), m, root)
    neck = empty(name + "_neck", L + Vector((0, -0.25, 0.85)), root)
    hc = L + Vector((0, -0.38, 1.0))
    box(name + "_head", (0.6, 0.55, 0.55), hc, m, neck)
    faces = _face_planes(name, "dog", hc, (0.58, 0.53, 0.275), neck)
    for sx in (-1, 1):
        box(f"{name}_ear{sx}", (0.14, 0.2, 0.4), hc + Vector((0.34 * sx, 0.05, 0.05)), m2, neck)
    box(name + "_tail", (0.1, 0.1, 0.35), L + Vector((0, 0.8, 0.9)), m, root, rot=(-0.6, 0, 0))
    root.rotation_euler = (0, 0, yaw)
    return Char(name, faces, root, root, neck, {}, {}, 1.0)


def baby(name, pos, parent=None):
    L = Vector(pos)
    root = empty(name, L, parent)
    box(name + "_bundle", (0.5, 0.42, 0.62), L, mat("blanket", (250, 240, 220)), root, bev=0.06)
    neck = empty(name + "_neck", L + Vector((0, 0, 0.3)), root)
    hc = L + Vector((0, -0.02, 0.5))
    box(name + "_head", (0.42, 0.4, 0.4), hc, mat("skin_baby", PAL["skin_baby"]), neck, bev=0.03)
    faces = _face_planes(name, "baby", hc, (0.4, 0.38, 0.2), neck)
    return Char(name, faces, root, root, neck, {}, {}, 0.5)


# ------------------------------------------------------------------ ciel
MOON_DIR = Vector((0.05, -0.74, 0.67)).normalized()


def sky(center=(0, 0, 0), radius=160, stars=520, moon=True, dead_star=True, seed=3,
        colors=((120, 80, 170), (55, 55, 140), (18, 28, 80))):
    """Dôme dégradé violet→bleu nuit, étoiles (un seul maillage, scintillement par îlot), lune."""
    C = Vector(center)
    random.seed(seed)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, segments=48, ring_count=24, location=C)
    dome = bpy.context.object
    dome.name = "sky"
    dm = bpy.data.materials.new("sky"); dm.use_nodes = True; nt = dm.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o_ = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -10
    mr.inputs["From Max"].default_value = radius * 0.75
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (*srgb(*colors[0]), 1)
    cr.color_ramp.elements[1].color = (*srgb(*colors[2]), 1)
    e = cr.color_ramp.elements.new(0.3); e.color = (*srgb(*colors[1]), 1)
    nt.links.new(tc.outputs["Object"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], o_.inputs["Surface"])
    dm.cycles.emission_sampling = "NONE"
    assign(dome, dm)
    dome.visible_shadow = False
    dome.visible_diffuse = False
    _M["sky_mat"] = dm
    # étoiles : un seul maillage de petits cubes
    smat = bpy.data.materials.new("stars"); smat.use_nodes = True; nt = smat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o_ = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*srgb(255, 215, 120), 1)
    geo = nt.nodes.new("ShaderNodeNewGeometry"); tv = nt.nodes.new("ShaderNodeValue")
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; m1.inputs[1].default_value = 40
    a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = "ADD"
    s1 = nt.nodes.new("ShaderNodeMath"); s1.operation = "SINE"
    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"
    ma.inputs[1].default_value = 4; ma.inputs[2].default_value = 7
    nt.links.new(geo.outputs["Random Per Island"], m1.inputs[0]); nt.links.new(m1.outputs[0], a1.inputs[0])
    nt.links.new(tv.outputs[0], a1.inputs[1]); nt.links.new(a1.outputs[0], s1.inputs[0])
    nt.links.new(s1.outputs[0], ma.inputs[0]); nt.links.new(ma.outputs[0], em.inputs["Strength"])
    nt.links.new(em.outputs[0], o_.inputs["Surface"])
    tv.outputs[0].default_value = 0; tv.outputs[0].keyframe_insert("default_value", frame=1)
    tv.outputs[0].default_value = 400.0; tv.outputs[0].keyframe_insert("default_value", frame=4000)
    smat.cycles.emission_sampling = "NONE"
    moon_pos = C + MOON_DIR * radius * 0.78
    me = bpy.data.meshes.new("stars"); bm = bmesh.new()
    for k in range(stars):
        while True:
            d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0.03, 1)))
            if 0.1 < d.length <= 1:
                break
        p = C + d.normalized() * radius * 0.88
        if (p - moon_pos).length < radius * 0.16:
            continue
        z = random.uniform(0.35, 0.8) * (1.8 if random.random() < 0.07 else 1) * radius / 160
        res = bmesh.ops.create_cube(bm, size=z)
        rmat = Euler((random.random() * 3, random.random() * 3, random.random() * 3)).to_matrix()
        for v in res["verts"]:
            v.co = rmat @ v.co + p
    bm.to_mesh(me)
    so = bpy.data.objects.new("stars", me); sc.collection.objects.link(so); assign(so, smat)
    so.visible_shadow = False; so.visible_diffuse = False
    out = {"moon_pos": moon_pos, "dome": dome}
    if dead_star:
        box("dead_star", (1.1, 1.1, 1.1), moon_pos + Vector((17, 0, 16)) * (radius / 160),
            mat("dead", (70, 72, 85)), bev=0, rot=(0.5, 0.6, 0.2))
    if moon:
        bpy.ops.mesh.primitive_ico_sphere_add(radius=7 * radius / 160, subdivisions=2, location=moon_pos)
        mo = bpy.context.object; mo.name = "moon"
        assign(mo, mat("moon", (255, 235, 170), emit=(255, 225, 150), strength=1.6, sample=False))
        mo.visible_shadow = False
        out["moon"] = mo
    return out


def hero_star(moon_pos, eye, radius=160, color=(255, 200, 60), name="hero", strength=16, offset=17):
    """L'étoile de Lino : croix de cubes dorée, juste à droite de la lune vue depuis `eye`."""
    eye = Vector(eye)
    dv = (moon_pos - eye).normalized()
    right = dv.cross(Vector((0, 0, 1))).normalized()
    upv = right.cross(dv).normalized()
    pos = moon_pos + right * offset * radius / 160 + upv * 1.5
    hm = mat(name, color, emit=color, strength=strength, sample=False)
    h = empty(name, pos)
    h.rotation_euler = (eye - pos).normalized().to_track_quat("-Y", "Z").to_euler()
    s = radius / 160
    for k, sz in enumerate([(3.0, 0.6, 3.0), (1.0, 0.6, 9.0), (9.0, 0.6, 1.0)]):
        b = box(f"{name}{k}", tuple(c * s for c in sz), pos, hm, bev=0)
        _parent(b, h)
        b.visible_shadow = False
    return h, hm, right, upv


def star_anim(h, hm, keys):
    s = hm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for t, v, sz in keys:
        s.default_value = v
        s.keyframe_insert("default_value", frame=F(t))
        h.scale = (sz, sz, sz)
        h.keyframe_insert("scale", frame=F(t))


# ------------------------------------------------------------------ décors
WALLS = [(176, 190, 214), (214, 180, 150), (150, 170, 200), (200, 200, 170), (190, 160, 190)]
ROOFS = [(70, 60, 120), (150, 70, 60), (60, 90, 110)]


def house(name, x, y, w, d, h, rh, wc, rc, wins=(), face=-1, z=0.0, glow=True):
    """Maison en blocs. face=-1 : façade vers -Y (à y), face=+1 : façade vers +Y (à y+d)."""
    wm = mat(f"wall{wc}", WALLS[wc]); rm = mat(f"roof{rc}", ROOFS[rc])
    trim = mat("trim", (120, 80, 50))
    box(name, (w, d, h), (x, y + d / 2, z + h / 2), wm)
    prism(name + "_r", x - w / 2 - 0.35, x + w / 2 + 0.35, y - 0.35, y + d + 0.35, z + h, rh, rm)
    box(name + "_band", (w + 0.1, d + 0.1, 0.25), (x, y + d / 2, z + h - 0.12), trim, bev=0)
    fy = y if face < 0 else y + d
    for k, (wx, wz) in enumerate(wins):
        gm = mat("winglow", (255, 200, 120), emit=(255, 180, 90), strength=4, sample=False) if glow else mat("windark", (40, 50, 80), 0.3)
        box(f"{name}_w{k}", (0.8, 0.06, 0.95), (x + wx, fy + 0.02 * face, z + wz), gm, bev=0)
        box(f"{name}_wf{k}", (1.0, 0.08, 1.15), (x + wx, fy, z + wz), trim, bev=0)
        box(f"{name}_wc{k}", (0.08, 0.1, 0.95), (x + wx, fy + 0.04 * face, z + wz), trim, bev=0)


def window_box(name, x, y, z, face=1):
    """Jardinière devant une fenêtre : cache le bas du corps d'un enfant penché."""
    box(name, (1.5, 0.6, 1.3), (x, y + 0.3 * face, z), mat("trim", (120, 80, 50)))
    for k in range(4):
        box(f"{name}_f{k}", (0.25, 0.25, 0.25), (x - 0.5 + k * 0.33, y + 0.3 * face, z + 0.75),
            mat(f"flower{k % 2}", [(230, 90, 110), (250, 210, 80)][k % 2]), bev=0)


def lino_house(window_glow=True):
    """Maison de Lino : façade à y=-2, fenêtre carrée (x -1.1..1.1, z 3.4..5.4) avec la chambre derrière."""
    wall = mat("wall0", WALLS[0]); trim = mat("trim", (120, 80, 50))
    box("lh_left", (2.9, 6, 6), (-2.55, 1, 3), wall)
    box("lh_right", (2.9, 6, 6), (2.55, 1, 3), wall)
    box("lh_bottom", (2.2, 6, 3.4), (0, 1, 1.7), wall)
    box("lh_top", (2.2, 6, 0.6), (0, 1, 5.7), wall)
    rw = mat("roomwall", (120, 150, 205))
    box("room_l", (0.1, 4.6, 2.0), (-1.06, 0.3, 4.4), rw, bev=0)
    box("room_r", (0.1, 4.6, 2.0), (1.06, 0.3, 4.4), rw, bev=0)
    box("room_b", (2.1, 0.1, 2.0), (0, 2.5, 4.4), rw, bev=0)
    box("lh_floor", (2.2, 4.6, 0.1), (0, 0.3, 3.35), trim, bev=0)
    box("lh_ceiling", (2.2, 4.6, 0.1), (0, 0.3, 5.45), mat("inside", (230, 170, 110)), bev=0)
    box("shelf", (1.2, 0.3, 0.08), (-0.3, 2.35, 4.9), trim)
    cols = [(220, 80, 80), (80, 170, 90), (240, 200, 70), (90, 120, 220), (200, 120, 200), (240, 150, 60)]
    for k in range(6):
        box(f"book{k}", (0.12, 0.22, 0.3 + 0.04 * (k % 3)), (-0.75 + 0.15 * k, 2.33, 5.1), mat(f"bk{k}", cols[k]), bev=0.005)
    box("poster", (0.7, 0.05, 0.5), (0.55, 2.43, 4.65), mat("poster", (250, 220, 120)), bev=0)
    box("bed", (1.2, 1.4, 0.4), (0.4, 1.4, 3.6), mat("bedred", (220, 90, 80)))
    box("lh_band", (8.1, 6.1, 0.3), (0, 1, 6.0), trim)
    prism("lh_roof", -4.4, 4.4, -2.45, 4.45, 6.0, 3.4, mat("roof0", ROOFS[0]))
    box("wf_top", (2.6, 0.25, 0.25), (0, -2.05, 5.52), trim)
    box("wf_bot", (2.8, 0.55, 0.22), (0, -2.15, 3.3), trim)
    for sx in (-1, 1):
        box(f"wf_side{sx}", (0.25, 0.25, 2.35), (1.22 * sx, -2.05, 4.42), trim)
        box(f"shutter{sx}", (0.9, 0.12, 2.1), (1.85 * sx, -2.12, 4.42), mat("shutter", (90, 130, 90)))
    box("door", (1.3, 0.12, 2.3), (-2.2, -2.05, 1.15), trim)
    box("lantern_arm", (0.1, 0.7, 0.1), (2.3, -2.35, 5.3), mat("iron", (40, 40, 50), 0.5))
    box("lantern", (0.4, 0.4, 0.55), (2.3, -2.7, 4.95), mat("lamp", (255, 210, 120), emit=(255, 190, 90), strength=18))
    box("lantern_cap", (0.5, 0.5, 0.12), (2.3, -2.7, 5.28), mat("iron", (40, 40, 50), 0.5))
    bpy.ops.object.light_add(type="POINT", location=(2.3, -3.0, 4.9))
    lp = bpy.context.object; lp.data.energy = 120; lp.data.color = (1.0, 0.7, 0.35); lp.data.shadow_soft_size = 0.3
    if window_glow:
        bpy.ops.object.light_add(type="POINT", location=(0, 1.0, 4.6))
        li = bpy.context.object; li.data.energy = 140; li.data.color = (1.0, 0.72, 0.45); li.data.shadow_soft_size = 0.6
    bpy.ops.object.light_add(type="POINT", location=(0.5, -5.5, 5.2))
    lf = bpy.context.object; lf.data.energy = 70; lf.data.color = (0.75, 0.8, 1.0); lf.data.shadow_soft_size = 1.0


TOWER = Vector((-18, -70, 0))
TOWER_H = 26.0


def village(lino=True, far=True, tower=True, slope_houses=True, seed=5, lantern_lights=True):
    """Rue de Lino (le long de X), maisons en face, pente vers la tour (côté -Y), montagnes."""
    random.seed(seed)
    if lino:
        lino_house()
    house("hL", -8.2, -1.0, 6.0, 6, 5.0, 2.8, 1, 1, [(-1.4, 3.6), (1.4, 3.6), (0, 1.5)])
    house("hR", 8.4, -1.4, 6.2, 6, 6.8, 3.2, 2, 0, [(-1.5, 4.8), (1.5, 4.8), (-1.5, 2.0)])
    house("hF1", -16, 0, 6, 5, 8, 3.0, 0, 1, [(0, 6), (-1.4, 3)])
    house("hF2", 16.5, -0.5, 6, 5, 9, 3.4, 1, 0, [(1.2, 6.6), (-1.2, 3.6)])
    house("hF3", -23.5, 0.5, 6, 5, 6, 3.0, 3, 2, [(0, 4.5)])
    house("hF4", 24, 0, 6, 5, 7, 3.0, 4, 1, [(0, 5)])
    # côté sud de la rue (façades vers +Y)
    for k, x in enumerate((-19.5, -13, -6.5, 0, 6.5, 13, 19.5)):
        hh = 4.5 + (k % 3) * 1.3
        house(f"hO{k}", x, -21, 6, 5, hh, 2.8, k % 5, k % 3, [(-1.4, hh - 1.6), (1.4, hh - 1.6)], face=1)
    stone = mat("street", (110, 112, 125))
    box("street", (90, 40, 0.2), (0, -10, -0.1), stone, bev=0)
    pav = mat("stone", (95, 97, 110))
    for k in range(60):
        box(f"pave{k}", (random.uniform(0.6, 1.2), random.uniform(0.6, 1.2), 0.08),
            (random.uniform(-16, 16), random.uniform(-15, -3), 0.02), pav, bev=0)
    # réverbères (lanternes dorées)
    for k, x in enumerate((-11, 5.5, 18)):
        box(f"post{k}", (0.15, 0.15, 3.2), (x, -4.0, 1.6), mat("iron", (40, 40, 50), 0.5), bev=0)
        box(f"plamp{k}", (0.45, 0.45, 0.55), (x, -4.0, 3.45), mat("lamp", (255, 210, 120), emit=(255, 190, 90), strength=18))
        if lantern_lights:
            bpy.ops.object.light_add(type="POINT", location=(x, -4.3, 3.3))
            l = bpy.context.object; l.data.energy = 90; l.data.color = (1, 0.7, 0.35); l.data.shadow_soft_size = 0.3
    grass = mat("hill", (60, 75, 110))
    if slope_houses:
        # terrasses qui montent vers la tour
        for row in range(4):
            yb = -32 - row * 9
            zb = 2.0 + row * 3.2
            box(f"terrace{row}", (70, 9, zb * 2), (0, yb, 0), grass, bev=0)
            for k in range(6):
                x = -30 + k * 11 + (row % 2) * 4 + random.uniform(-1, 1)
                if abs(x - TOWER.x - 3) < 5 and row >= 2:
                    continue
                hh = random.uniform(4, 6.5)
                house(f"hS{row}_{k}", x, yb - 2.5, 5.5, 5, hh, 2.6, (row + k) % 5, (row * 2 + k) % 3,
                      [(-1.3, hh - 1.6), (1.3, hh - 1.6)], face=1, z=zb)
    if tower:
        tower_block()
    if far:
        mm = mat("mount", (45, 50, 95))
        for k in range(18):
            x = -80 + k * 9.5
            hgt = 14 + random.uniform(0, 8)
            box(f"mtS{k}", (9.7, 14, hgt * 2), (x, -100, 0), mm, bev=0)
            box(f"mtN{k}", (9.7, 14, (hgt - 2) * 2), (x, 60, 0), mm, bev=0)


def tower_block():
    """La tour d'observation (extérieur) et son balcon au sommet."""
    T = TOWER
    w3 = mat("wall2", WALLS[2]); stone = mat("towerstone", (120, 125, 150))
    box("tower_base", (18, 14, 23.2), (T.x, T.y, 0), mat("hill", (60, 75, 110)), bev=0)  # colline (sommet z=11.6)
    box("tower_path", (3, 9, 0.3), (T.x + 3, T.y + 10, 11.75), mat("stone", (95, 97, 110)), bev=0)
    box("tower", (4.5, 4.5, TOWER_H), (T.x, T.y, TOWER_H / 2), stone)
    for k in range(6):  # bandes de pierre
        box(f"tw_band{k}", (4.7, 4.7, 0.3), (T.x, T.y, 10 + k * 3), mat("trim", (120, 80, 50)), bev=0)
    # balcon
    box("balcony", (7, 7, 0.4), (T.x, T.y, TOWER_H), stone)
    rail = mat("iron", (40, 40, 50), 0.5)
    for sx in (-1, 1):
        box(f"rail_x{sx}", (7, 0.15, 0.15), (T.x, T.y + 3.4 * sx, TOWER_H + 1.1), rail, bev=0)
        box(f"rail_y{sx}", (0.15, 7, 0.15), (T.x + 3.4 * sx, T.y, TOWER_H + 1.1), rail, bev=0)
        for k in range(8):
            box(f"bal_{sx}_{k}", (0.12, 0.12, 1.1), (T.x - 3.4 + k * 0.97, T.y + 3.4 * sx, TOWER_H + 0.55), rail, bev=0)
            box(f"bal2_{sx}_{k}", (0.12, 0.12, 1.1), (T.x + 3.4 * sx, T.y - 3.4 + k * 0.97, TOWER_H + 0.55), rail, bev=0)
    # observatoire (dôme en blocs) au milieu du balcon
    box("obs", (3, 3, 3), (T.x, T.y, TOWER_H + 1.7), w3)
    pyramid("obs_roof", (T.x, T.y, TOWER_H + 4.4), 2.4, 2.4, mat("roof0", ROOFS[0]))
    box("obs_door", (1.0, 0.1, 1.9), (T.x, T.y - 1.52, TOWER_H + 1.15), mat("winglow", (255, 200, 120), emit=(255, 180, 90), strength=4, sample=False), bev=0)
    box("tower_win", (1.2, 0.1, 1.4), (T.x, T.y - 2.28, 20), mat("winglow", (255, 200, 120), emit=(255, 180, 90), strength=4, sample=False), bev=0)
    box("tower_win2", (1.2, 0.1, 1.4), (T.x, T.y + 2.28, 14), mat("winglow", (255, 200, 120), emit=(255, 180, 90), strength=4, sample=False), bev=0)
    # chemin vers la tour
    for k in range(12):
        box(f"path{k}", (2.2, 3.2, 0.3), (T.x + 6 + k * 0.2, T.y + 9 + k * 2.6, 8.5 - k * 0.65), mat("stone", (95, 97, 110)), bev=0)


def night_light(sun_energy=2.2, world=0.9, warm=False):
    bpy.ops.object.light_add(type="SUN", rotation=Euler((math.radians(50), 0, math.radians(205))))
    s = bpy.context.object; s.data.energy = sun_energy; s.data.color = srgb(170, 190, 255); s.data.angle = math.radians(8)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*srgb(110, 120, 190), 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = world
    return s


def point(locn, energy, color=(1, 0.72, 0.45), size=0.5):
    bpy.ops.object.light_add(type="POINT", location=locn)
    l = bpy.context.object; l.data.energy = energy; l.data.color = color; l.data.shadow_soft_size = size
    return l


def room(name, origin, w=6, d=6, h=3.2, wall=(120, 150, 205), floor=(150, 100, 60), window=None):
    """Pièce fermée (sans plafond visible côté caméra -Y)."""
    O = Vector(origin)
    wm = mat(f"rw_{name}", wall); fm = mat(f"rf_{name}", floor)
    box(f"{name}_floor", (w, d, 0.2), O + Vector((0, 0, -0.1)), fm, bev=0)
    box(f"{name}_back", (w, 0.2, h), O + Vector((0, d / 2, h / 2)), wm, bev=0)
    box(f"{name}_left", (0.2, d, h), O + Vector((-w / 2, 0, h / 2)), wm, bev=0)
    box(f"{name}_right", (0.2, d, h), O + Vector((w / 2, 0, h / 2)), wm, bev=0)
    box(f"{name}_ceil", (w, d, 0.2), O + Vector((0, 0, h + 0.1)), mat("ceil", (230, 210, 190)), bev=0)
    box(f"{name}_skirt", (w, 0.1, 0.25), O + Vector((0, d / 2 - 0.12, 0.12)), mat("trim", (120, 80, 50)), bev=0)
    if window:
        wx, wz = window
        box(f"{name}_win", (1.4, 0.1, 1.4), O + Vector((wx, d / 2 - 0.12, wz)), mat("nightwin", (30, 40, 100), emit=(40, 50, 130), strength=1.5, sample=False), bev=0)
        box(f"{name}_winf", (1.6, 0.14, 1.6), O + Vector((wx, d / 2 - 0.08, wz)), mat("trim", (120, 80, 50)), bev=0)


def bed(name, pos, color=(220, 90, 80), length=2.6, width=1.6):
    P = Vector(pos)
    box(f"{name}_frame", (width + 0.2, length + 0.2, 0.5), P + Vector((0, 0, 0.25)), mat("trim", (120, 80, 50)))
    box(f"{name}_mattress", (width, length, 0.3), P + Vector((0, 0, 0.62)), mat("sheet", (240, 235, 225)))
    box(f"{name}_blanket", (width + 0.04, length * 0.62, 0.34), P + Vector((0, -length * 0.18, 0.66)), mat(f"bl_{name}", color))
    box(f"{name}_pillow", (width * 0.7, 0.45, 0.22), P + Vector((0, length / 2 - 0.35, 0.86)), mat("pillow", (250, 250, 245)))
    box(f"{name}_head", (width + 0.2, 0.2, 1.4), P + Vector((0, length / 2 + 0.1, 0.7)), mat("trim", (120, 80, 50)))


# ------------------------------------------------------------------ caméras + rendu
def camera(name, lens=35):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens; cd.sensor_width = 36; cd.clip_end = 600
    o = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(o)
    sc.camera = o
    return o


_LAST_EUL = {}


def cam_key(o, t, pos, target, lens=None):
    o.location = pos
    q = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y")
    prev = _LAST_EUL.get(o.name)
    e = q.to_euler("XYZ", prev) if prev is not None else q.to_euler("XYZ")
    _LAST_EUL[o.name] = e.copy()
    o.rotation_euler = e
    o.keyframe_insert("location", frame=F(t))
    o.keyframe_insert("rotation_euler", frame=F(t))
    if lens:
        o.data.lens = lens
        o.data.keyframe_insert("lens", frame=F(t))


def render(out_dir, t0, t1, samples=4, only=None):
    linear_all()
    r = sc.render
    r.engine = "CYCLES"
    c = sc.cycles
    c.device = "CPU"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.08
    c.use_denoising = True; c.denoising_quality = "FAST"; c.denoising_prefilter = "NONE"
    c.max_bounces = 1; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transmission_bounces = 0
    c.caustics_reflective = False; c.caustics_refractive = False
    try:
        c.use_light_tree = True
    except Exception:
        pass
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
    r.image_settings.file_format = "PNG"
    r.image_settings.compression = 15
    try:
        sc.view_settings.view_transform = "Standard"
    except Exception:
        pass
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    g0, g1 = int(round(t0 * FPS)), int(round(t1 * FPS))
    frames = range(g0, g1) if only is None else [g for g in only if g0 <= g < g1]
    for g in frames:
        p = out / f"g{g:05d}.png"
        if p.exists():
            continue
        sc.frame_set(g + 1)
        r.filepath = str(out / f"g{g:05d}.{os.getpid()}.tmp.png")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        Path(r.filepath).rename(p)
        print(f"g{g} {time.time() - t:.1f}s", flush=True)
