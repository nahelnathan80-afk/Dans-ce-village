"""Doudous en blocs (Pompon, Grand Ours, foule de doudous) + décors de l'épisode doudous
(village de Clairmoulin, moulin, forêt, clairière, puits, horloge, carnet)."""
import math
import random

import bpy
from mathutils import Vector as V

import lib as B
from lib import rot, F

FUR = {
    "pompon": (150, 150, 158), "bear": (200, 145, 75), "teddy": (160, 105, 60), "duck": (250, 215, 70),
    "elephant": (150, 165, 200), "cat": (246, 246, 246), "bunny_pink": (240, 180, 200), "bunny_white": (235, 232, 225),
    "dogplush": (220, 195, 150), "frog": (110, 190, 100), "monkey": (130, 90, 60), "sheep": (245, 240, 230),
}
CROWD_KINDS = ["teddy", "duck", "elephant", "cat", "bunny_pink", "bunny_white", "dogplush", "frog", "monkey", "sheep"]


def _fur(kind, crowd):
    if crowd:
        return B.mat(f"furc_{kind}", FUR[kind], rough=0.95)
    return B.img_mat(f"fur_{kind}", B.TEX / f"fur_{kind}.png")


def plush(name, pos, kind, s=0.6, yaw=0.0, crowd=False, states=None, bear=False):
    """Doudou en blocs, regarde -Y par défaut (avant rotation `yaw`, en radians)."""
    L = V(pos)
    root = B.empty(name, L)
    waist = B.empty(name + "_waist", L + V((0, 0, 0.2 * s)), root)
    fur = _fur(kind, crowd)
    bev = 0 if crowd else 0.02 * s
    legs = {}
    for sx in (-1, 1):
        hip = B.empty(f"{name}_hip{sx}", L + V((0.14 * s * sx, 0, 0.2 * s)), root)
        B.box(f"{name}_leg{sx}", (0.2 * s, 0.26 * s, 0.2 * s), L + V((0.14 * s * sx, -0.02 * s, 0.1 * s)), fur, hip, bev=bev)
        legs[sx] = hip
    B.box(name + "_body", (0.56 * s, 0.42 * s, 0.5 * s), L + V((0, 0, 0.43 * s)), fur, waist, bev=bev)
    neck = B.empty(name + "_neck", L + V((0, 0, 0.68 * s)), waist)
    hc = L + V((0, 0, 0.98 * s))
    B.box(name + "_head", (0.62 * s, 0.56 * s, 0.58 * s), hc, fur, neck, bev=bev)
    faces = {}
    for st in (states or (["neutral"] if crowd else ["neutral", "talk", "smile", "glint"])):
        p = B.TEX / f"plush_{kind}_{st}.png"
        pl = B.plane(f"{name}_face_{st}", (0.6 * s, 0.56 * s), hc + V((0, -(0.28 * s + 0.004), 0)),
                     B.img_mat(f"plush_{kind}_{st}", p), (math.pi / 2, 0, 0), neck)
        pl.hide_render = st != "neutral"
        faces[st] = pl
    arms = {}
    for sx in (-1, 1):
        sh = B.empty(f"{name}_sh{sx}", L + V((0.37 * s * sx, 0, 0.62 * s)), waist)
        B.box(f"{name}_arm{sx}", (0.16 * s, 0.2 * s, 0.34 * s), L + V((0.37 * s * sx, 0, 0.47 * s)), fur, sh, bev=bev)
        arms[sx] = sh
    # --- oreilles / détails selon l'espèce
    if kind in ("pompon", "bunny_pink", "bunny_white"):
        inner = B.mat("earpink", (235, 160, 180))
        for sx in (-1, 1):
            if kind == "pompon" and sx == 1:  # oreille gauche pliée au bout
                B.box(f"{name}_ear{sx}", (0.14 * s, 0.07 * s, 0.34 * s), hc + V((0.17 * s * sx, 0.04 * s, 0.29 * s + 0.17 * s)), fur, neck, bev=bev)
                B.box(f"{name}_eartip", (0.14 * s, 0.07 * s, 0.2 * s), hc + V((0.17 * s, -0.04 * s, 0.29 * s + 0.4 * s)), fur, neck,
                      rot=(-1.1, 0, 0), bev=bev)
            else:
                B.box(f"{name}_ear{sx}", (0.14 * s, 0.07 * s, 0.52 * s), hc + V((0.17 * s * sx, 0.04 * s, 0.29 * s + 0.26 * s)), fur, neck, bev=bev)
                if not crowd:
                    B.box(f"{name}_earin{sx}", (0.07 * s, 0.01 * s, 0.36 * s), hc + V((0.17 * s * sx, 0.0, 0.29 * s + 0.26 * s)), inner, neck, bev=0)
        B.box(name + "_tail", (0.16 * s, 0.16 * s, 0.16 * s), L + V((0, 0.26 * s, 0.3 * s)), B.mat("puff", (235, 235, 235)), waist, bev=bev)
    elif kind in ("bear", "teddy", "monkey"):
        for sx in (-1, 1):
            em = B.img_mat("patch_velvet", B.TEX / "patch_velvet.png") if (bear and sx == 1) else fur
            off = V((0.34 * s * sx, 0.04 * s, 0.05 * s)) if kind == "monkey" else V((0.27 * s * sx, 0.05 * s, 0.31 * s))
            B.box(f"{name}_ear{sx}", (0.2 * s, 0.1 * s, 0.2 * s), hc + off, em, neck, bev=bev)
    elif kind == "dogplush":
        for sx in (-1, 1):
            B.box(f"{name}_ear{sx}", (0.1 * s, 0.24 * s, 0.36 * s), hc + V((0.35 * s * sx, 0.02 * s, 0.04 * s)), B.mat("dogear2", (150, 110, 70)), neck, bev=bev)
    elif kind == "cat":
        for sx in (-1, 1):
            B.pyramid(f"{name}_ear{sx}", hc + V((0.18 * s * sx, 0.04 * s, 0.37 * s)), 0.13 * s, 0.18 * s, fur, parent=neck)
    elif kind == "elephant":
        for sx in (-1, 1):
            B.box(f"{name}_ear{sx}", (0.06 * s, 0.34 * s, 0.44 * s), hc + V((0.34 * s * sx, 0.08 * s, 0.02 * s)), fur, neck, bev=bev)
        B.box(name + "_trunk", (0.13 * s, 0.13 * s, 0.3 * s), hc + V((0, -0.33 * s, -0.24 * s)), fur, neck, rot=(0.35, 0, 0), bev=bev)
    elif kind == "frog":
        for sx in (-1, 1):
            B.box(f"{name}_bump{sx}", (0.2 * s, 0.2 * s, 0.14 * s), hc + V((0.17 * s * sx, -0.08 * s, 0.33 * s)), fur, neck, bev=bev)
    elif kind == "sheep":
        wool = B.mat("wool", (250, 248, 240))
        for k, x in enumerate((-0.2, 0, 0.2)):
            B.box(f"{name}_wool{k}", (0.24 * s, 0.4 * s, 0.16 * s), hc + V((x * s, 0.06 * s, 0.33 * s)), wool, neck, bev=bev)
    elif kind == "duck":
        B.box(name + "_tuft", (0.06 * s, 0.06 * s, 0.14 * s), hc + V((0, 0, 0.35 * s)), fur, neck, bev=0)
    if bear:  # pièces de tissu dépareillées + coutures épaisses
        pt = [("patch_tartan", (0.2, 0.02, 0.18), (-0.13, -0.216, 0.52)), ("patch_floral", (0.17, 0.02, 0.15), (0.14, -0.216, 0.36)),
              ("patch_cord", (0.17, 0.02, 0.12), (0.0, -0.216, 0.25))]
        for k, (tx, sz, off) in enumerate(pt):
            B.box(f"{name}_patch{k}", tuple(c * s for c in sz), L + V(off) * s, B.img_mat(tx, B.TEX / f"{tx}.png"), waist, bev=0)
        B.box(name + "_lpatch", (0.21 * s, 0.02 * s, 0.12 * s), L + V((-0.14, -0.142, 0.1)) * s,
              B.img_mat("patch_cord", B.TEX / "patch_cord.png"), legs[-1], bev=0)
        B.box(name + "_apatch", (0.17 * s, 0.02 * s, 0.14 * s), L + V((0.37, -0.102, 0.45)) * s,
              B.img_mat("patch_tartan", B.TEX / "patch_tartan.png"), arms[1], bev=0)
        th = B.mat("thread", (45, 30, 25))
        for k in range(7):
            B.box(f"{name}_seam{k}", (0.012 * s, 0.02 * s, 0.05 * s), L + V((0.0, -0.212, 0.3 + k * 0.05)) * s, th, waist, bev=0,
                  rot=(0, 0.5, 0))
    root.rotation_euler = (0, 0, yaw)
    return B.Char(name, faces, root, waist, neck, arms, legs, 0.98 * s)


def face_yaw(frm, to):
    """yaw (radians) pour qu'un personnage en `frm` regarde vers `to` (avant = -Y)."""
    d = V(to) - V(frm)
    return math.atan2(d.x, -d.y)


# ------------------------------------------------------------------ décors
STRAW = (205, 165, 85)


def vhouse(name, x, y, w, d, h, rh, wc, wins=(), face=-1, z=0.0, win_mats=None, dark=(), roof=STRAW):
    """Maison au toit de chaume. Fenêtres : glow partagé, ou matériau individuel (pour les éteindre)."""
    wm = B.mat(f"wall{wc}", B.WALLS[wc]); rm = B.mat(f"straw{roof}", roof, rough=1.0)
    trim = B.mat("trim", (120, 80, 50))
    B.box(name, (w, d, h), (x, y + d / 2, z + h / 2), wm, bev=0)
    B.prism(name + "_r", x - w / 2 - 0.5, x + w / 2 + 0.5, y - 0.5, y + d + 0.5, z + h, rh, rm)
    fy = y if face < 0 else y + d
    mats = []
    for k, (wx, wz) in enumerate(wins):
        if k in dark:
            gm = B.mat("windark", (30, 35, 55), 0.3)
        elif win_mats is not None:
            gm = B.mat(f"wg_{name}_{k}", (255, 200, 120), emit=(255, 180, 90), strength=4, sample=False)
            mats.append(gm)
        else:
            gm = B.mat("winglow", (255, 200, 120), emit=(255, 180, 90), strength=4, sample=False)
        B.box(f"{name}_w{k}", (0.8, 0.06, 0.95), (x + wx, fy + 0.02 * face, z + wz), gm, bev=0)
        B.box(f"{name}_wf{k}", (1.0, 0.08, 1.15), (x + wx, fy, z + wz), trim, bev=0)
        B.box(f"{name}_wc{k}", (0.08, 0.1, 0.95), (x + wx, fy + 0.04 * face, z + wz), trim, bev=0)
    if win_mats is not None:
        win_mats.extend(mats)
    return fy


def tree(name, x, y, h, mt, ml, z=0.0):
    B.box(name + "_t", (0.5, 0.5, h * 0.5), (x, y, z + h * 0.25), mt, bev=0)
    for k, (wd, hz) in enumerate([(2.8, 0.4), (2.1, 0.6), (1.3, 0.8)]):
        B.box(f"{name}_l{k}", (wd * h / 6, wd * h / 6, h * 0.22), (x, y, z + h * hz), ml, bev=0)


def windmill(x, y, t0, t1, z=0.0):
    wm = B.mat("wall3", B.WALLS[3])
    B.box("mill", (3.2, 3.2, 8), (x, y, z + 4), wm, bev=0)
    B.pyramid("mill_cap", (x, y, z + 9.2), 2.6, 2.4, B.mat(f"straw{STRAW}", STRAW, rough=1.0))
    B.box("mill_door", (1.0, 0.1, 1.8), (x, y - 1.62, z + 0.9), B.mat("trim", (120, 80, 50)), bev=0)
    hub = B.empty("mill_hub", (x, y - 1.8, z + 7))
    bm = B.mat("blade", (235, 225, 200))
    for k in range(4):
        arm = B.empty(f"mill_arm{k}", (x, y - 1.8, z + 7), hub)
        arm.rotation_euler = (0, math.radians(90 * k), 0)
        B.box(f"mill_blade{k}", (1.0, 0.1, 4.4), (x, y - 1.8, z + 7 + 2.5), bm, arm, bev=0)
        B.box(f"mill_spar{k}", (0.15, 0.12, 4.8), (x - 0.5, y - 1.82, z + 7 + 2.4), B.mat("trim", (120, 80, 50)), arm, bev=0)
    rot(hub, t0, (0, 0, 0)); rot(hub, t1, (0, 25 * (t1 - t0), 0))


def lantern(name, x, y, light=True, energy=80):
    B.box(name + "_post", (0.15, 0.15, 3.0), (x, y, 1.5), B.mat("iron", (40, 40, 50), 0.5), bev=0)
    B.box(name + "_lamp", (0.45, 0.45, 0.55), (x, y, 3.25), B.mat("lamp", (255, 210, 120), emit=(255, 190, 90), strength=18))
    if light:
        return B.point((x, y - 0.3, 3.1), energy, color=(1, 0.7, 0.35), size=0.3)


def clairmoulin(t0, t1, dusk=True, win_mats=None, lights=None, clue=False, seed=7):
    """Village de Clairmoulin : place pavée, maisons au toit de chaume, moulin, forêt tout autour."""
    random.seed(seed)
    ground = B.mat("vground", (95, 110, 80) if dusk else (50, 62, 70))
    B.box("vground", (260, 260, 0.2), (0, 0, -0.1), ground, bev=0)
    B.box("square", (34, 16, 0.06), (0, -2, 0.01), B.mat("stone", (120, 112, 105) if dusk else (95, 97, 110)), bev=0)
    for k in range(70):
        B.box(f"pave{k}", (random.uniform(0.6, 1.2), random.uniform(0.6, 1.2), 0.08),
              (random.uniform(-16, 16), random.uniform(-9, 5), 0.03), B.mat("stone2", (100, 95, 92)), bev=0)
    # rangée nord (façades vers -Y) et rangée sud (façades vers +Y)
    for k, x in enumerate((-21, -14, -7, 0, 7, 14, 21)):
        hh = 4.4 + (k % 3) * 0.9
        vhouse(f"hN{k}", x, 6, 6, 5, hh, 2.8, k % 5, [(-1.4, hh - 1.6), (1.4, hh - 1.6), (0, 1.5)], win_mats=win_mats)
    for k, x in enumerate((-21, -14, -7, 7, 14, 21)):
        hh = 4.2 + (k % 2) * 1.0
        vhouse(f"hS{k}", x, -16, 6, 5, hh, 2.8, (k + 2) % 5, [(-1.4, hh - 1.6), (1.4, hh - 1.6)], face=1, win_mats=win_mats)
    # maisons plus loin, en terrasses
    for row in range(3):
        yb = 18 + row * 10; zb = 1.0 + row * 1.6
        B.box(f"vterr{row}", (80, 10, zb * 2), (0, yb + 3, 0), ground, bev=0)
        for k in range(7):
            x = -30 + k * 10 + (row % 2) * 4 + random.uniform(-1, 1)
            if row == 1 and 8 < x < 16:
                continue
            hh = random.uniform(3.8, 5.2)
            vhouse(f"hT{row}_{k}", x, yb, 5.5, 5, hh, 2.6, (row + k) % 5, [(-1.3, hh - 1.6), (1.3, hh - 1.6)], z=zb,
                   win_mats=win_mats)
    windmill(12, 30, t0, t1, z=2.6)
    # puits de la place + lanternes
    for k, (x, y) in enumerate(((-10, -3.5), (0, -3.5), (10, -3.5), (-10, 3.5), (10, 3.5))):
        l = lantern(f"lan{k}", x, y, light=True, energy=70 if dusk else 90)
        if lights is not None:
            lights.append(l)
    # forêt tout autour
    mt = B.mat("trunk", (80, 55, 40)); ml = B.mat("leaf_d" if dusk else "leaf_n", (55, 95, 60) if dusk else (25, 55, 60))
    for k in range(150):
        a = random.uniform(0, 2 * math.pi); r = random.uniform(48, 85)
        x, y = r * math.cos(a), r * math.sin(a) + 10
        tree(f"vt{k}", x, y, random.uniform(6, 10), mt, ml)
    if clue:
        clue_house()


def clue_house():
    """Indice 1 : une fenêtre éteinte, sur son rebord un petit doudou chat blanc, tout seul."""
    x, y = -7, 6  # maison hN2 : fenêtre de gauche à l'étage
    hh = 4.4 + 2 * 0.9
    B.box("clue_dark", (0.82, 0.08, 0.97), (x - 1.4, y - 0.03, hh - 1.6), B.mat("windark", (30, 35, 55), 0.3), bev=0)
    B.box("clue_sill", (1.2, 0.5, 0.12), (x - 1.4, y - 0.25, hh - 2.15), B.mat("trim", (120, 80, 50)), bev=0)
    c = plush("cluecat", (x - 1.4, y - 0.3, hh - 2.09), "cat", s=0.38, states=["neutral"])
    return c


def jules_room(O, open_win=False, dusk=False, t0=0.0, t1=1.0, lamp=True, curtain_wind=False):
    """Chambre de Jules : fenêtre (vraie ouverture) dans le mur du fond (+Y), lit contre le mur, horloge."""
    O = V(O)
    wall = B.mat("jr_wall", (150, 175, 215) if not dusk else (205, 175, 150))
    trim = B.mat("trim", (120, 80, 50))
    B.box("jr_floor", (7, 6, 0.2), O + V((0, 0, -0.1)), B.mat("jr_floor", (165, 110, 70)), bev=0)
    B.box("jr_ceil", (7, 6, 0.2), O + V((0, 0, 4.1)), B.mat("ceil", (230, 210, 190)), bev=0)
    B.box("jr_left", (0.2, 6, 4), O + V((-3.5, 0, 2)), wall, bev=0)
    B.box("jr_right", (0.2, 6, 4), O + V((3.5, 0, 2)), wall, bev=0)
    B.box("jr_front", (7, 0.2, 4), O + V((0, -3.1, 2)), wall, bev=0)
    # mur du fond avec la fenêtre au-dessus du lit (x 0.8..2.4, z 1.8..3.2)
    B.box("jr_back_l", (4.3, 0.2, 4), O + V((-1.35, 3, 2)), wall, bev=0)
    B.box("jr_back_r", (1.1, 0.2, 4), O + V((2.95, 3, 2)), wall, bev=0)
    B.box("jr_back_b", (1.6, 0.2, 1.8), O + V((1.6, 3, 0.9)), wall, bev=0)
    B.box("jr_back_t", (1.6, 0.2, 0.8), O + V((1.6, 3, 3.6)), wall, bev=0)
    B.box("jr_sill", (1.9, 0.45, 0.1), O + V((1.6, 2.9, 1.77)), trim, bev=0)
    for k, (x, y) in enumerate(((1.05, 2.78), (1.2, 2.93), (1.45, 2.8), (1.62, 2.95), (1.9, 2.82), (2.05, 2.97))):
        B.box(f"paw{k}", (0.08, 0.08, 0.012), O + V((x, y, 1.826)), B.mat("dust", (70, 60, 55)), bev=0)  # indice 2
    for sx in (-1, 1):
        B.box(f"jr_wf{sx}", (0.14, 0.3, 1.5), O + V((1.6 + 0.86 * sx, 3, 2.5)), trim, bev=0)
    B.box("jr_wft", (1.86, 0.3, 0.14), O + V((1.6, 3, 3.27)), trim, bev=0)
    hinges = []
    for sx in (-1, 1):
        hx = 1.6 + 0.78 * sx
        hg = B.empty(f"casement{sx}", O + V((hx, 3.02, 2.5)))
        for nm, sz, x, z in (("vo", (0.07, 0.05, 1.36), hx, 2.5), ("vi", (0.07, 0.05, 1.36), 1.6 + 0.04 * sx, 2.5),
                             ("hm", (0.78, 0.05, 0.07), 1.6 + 0.4 * sx, 2.5), ("ht", (0.78, 0.05, 0.07), 1.6 + 0.4 * sx, 3.15),
                             ("hb", (0.78, 0.05, 0.07), 1.6 + 0.4 * sx, 1.86)):
            B.box(f"cas_{nm}{sx}", sz, O + V((x, 3.02, z)), trim, hg, bev=0)
        if open_win:
            hg.rotation_euler = (0, 0, math.radians(-80 * sx))
        hinges.append(hg)
    cm = B.mat("curtain", (120, 150, 210) if not dusk else (220, 150, 120))
    curts = []
    for sx in (-1, 1):
        cp = B.empty(f"curt{sx}", O + V((1.6 + 1.12 * sx, 2.78, 3.4)))
        B.box(f"curtain{sx}", (0.5, 0.12, 2.0), O + V((1.6 + 1.12 * sx, 2.78, 2.4)), cm, cp, bev=0.02)
        if curtain_wind:
            t = t0; k = 0
            while t < t1 + 0.3:
                rot(cp, t, (-14 - (8 if k % 2 else 0), 0, 6 * sx * (1 if k % 2 else -1)))
                t += 0.35; k += 1
        curts.append(cp)
    # lit
    bp = O + V((1.6, 1.4, 0))
    B.bed("jbed", bp, color=(90, 120, 200))
    B.box("quilt_pattern", (1.66, 1.2, 0.02), bp + V((0, -0.7, 0.84)), B.mat("quilt2", (240, 200, 90)), bev=0)
    # table de nuit + veilleuse
    B.box("nstand", (0.7, 0.6, 0.7), O + V((0.15, 2.5, 0.35)), trim)
    lampm = B.mat("nlamp", (255, 220, 150), emit=(255, 190, 110), strength=6, sample=False)
    B.box("nlamp", (0.3, 0.3, 0.34), O + V((0.15, 2.5, 0.88)), lampm)
    lamp_light = B.point(tuple(O + V((0.2, 2.1, 1.3))), 30 if lamp else 0, color=(1, 0.72, 0.45), size=0.3)
    # horloge murale au-dessus du lit
    clk = clock(O + V((-0.6, 2.88, 3.0)))
    # étagère + jouets, dessins au mur
    B.box("jr_shelf", (1.8, 0.35, 0.1), O + V((-2.5, 2.8, 3.2)), trim)
    cols = [(220, 80, 80), (80, 170, 90), (240, 200, 70), (90, 120, 220)]
    for k in range(4):
        B.box(f"jr_toy{k}", (0.3, 0.3, 0.3), O + V((-3.1 + 0.42 * k, 2.8, 3.42)), B.mat(f"bk{k}", cols[k]), bev=0.02)
    for k in range(5):
        B.box(f"block{k}", (0.32, 0.32, 0.32), O + V((-2.2 + (k % 3) * 0.4, -0.8 + (k // 3) * 0.5, 0.16 + 0.32 * (k == 4))),
              B.mat(f"bk{k % 4}", cols[k % 4]), bev=0.02, rot=(0, 0, 0.3 * k))
    B.plane("drawing1", (1.0, 0.75), O + V((-3.39, -0.3, 2.4)), B.img_mat("drawing1", B.TEX / "drawing1.png"), (math.pi / 2, 0, -math.pi / 2))
    B.plane("drawing2", (0.8, 0.6), O + V((-3.39, 1.2, 2.6)), B.img_mat("drawing2", B.TEX / "drawing2.png"), (math.pi / 2, 0, -math.pi / 2))
    B.box("jr_rug", (2.4, 1.6, 0.04), O + V((-0.9, -0.4, 0.02)), B.mat("rug2", (230, 200, 120)), bev=0)
    # dehors : ciel, lune visible par la fenêtre, arbres
    sky = B.sky(center=tuple(O), radius=70, stars=260, moon=False, dead_star=False,
                colors=((250, 160, 110), (180, 110, 150), (70, 60, 130)) if dusk else ((70, 60, 130), (40, 45, 110), (12, 18, 60)))
    moon = None
    if not dusk:
        bpy.ops.mesh.primitive_ico_sphere_add(radius=2.6, subdivisions=2, location=tuple(O + V((2.4, 45, 13))))
        moon = bpy.context.object; moon.name = "jr_moon"
        B.assign(moon, B.mat("moon", (255, 235, 170), emit=(255, 225, 150), strength=1.6, sample=False))
    mt = B.mat("trunk", (60, 45, 40)); ml = B.mat("leaf_n", (25, 55, 60)) if not dusk else B.mat("leaf_d", (55, 95, 60))
    random.seed(3)
    for k in range(16):
        tree(f"out_t{k}", O.x + random.uniform(-16, 12), O.y + random.uniform(12, 30), random.uniform(6, 10), mt, ml, z=-1)
    B.box("outside_ground", (80, 40, 0.2), O + V((0, 22, -1.0)), B.mat("vground_n", (40, 50, 60) if not dusk else (95, 110, 80)), bev=0)
    # éclairage : lune qui entre par la fenêtre (froid) ou crépuscule (chaud)
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(-48), 0, math.radians(-8)))
    sun = bpy.context.object
    if dusk:
        sun.data.energy = 3.0; sun.data.color = (1.0, 0.62, 0.38)
    else:
        sun.data.energy = 2.2; sun.data.color = B.srgb(170, 190, 255)
    sun.data.angle = math.radians(4)
    w = bpy.data.worlds.new("w"); B.sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*B.srgb(*((200, 140, 120) if dusk else (90, 105, 180))), 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5 if dusk else 0.35
    fill = B.point(tuple(O + V((0, -2.2, 3.4))), 60 if dusk else 25, color=(1, 0.85, 0.7) if dusk else (0.7, 0.78, 1.0), size=1.0)
    return dict(clock=clk, lamp=lamp_light, lampm=lampm, sun=sun, hinges=hinges, curtains=curts, bed=bp, moon=moon, fill=fill)


def clock(P):
    P = V(P)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.5, depth=0.12, location=tuple(P), rotation=(math.pi / 2, 0, 0))
    b = bpy.context.object; b.name = "clock_body"; B.assign(b, B.mat("trim", (120, 80, 50)))
    B.plane("clock_face", (0.9, 0.9), P + V((0, -0.065, 0)), B.img_mat("clock_face", B.TEX / "clock_face.png"), (math.pi / 2, 0, 0))
    ink = B.mat("hand", (30, 25, 25), 0.4)
    hands = {}
    for nm, ln, wd in (("hour", 0.22, 0.05), ("min", 0.34, 0.035), ("sec", 0.36, 0.015)):
        pv = B.empty(f"clock_{nm}", P + V((0, -0.08 - (0.01 if nm == "sec" else 0.005 if nm == "min" else 0), 0)))
        m = B.mat("sechand", (210, 40, 40)) if nm == "sec" else ink
        B.box(f"clock_{nm}_hand", (wd, 0.01, ln), pv.location + V((0, 0, ln / 2 - 0.04)), m, pv, bev=0)
        hands[nm] = pv
    B.box("clock_pin", (0.06, 0.03, 0.06), P + V((0, -0.1, 0)), ink, bev=0)
    return hands


def well(O):
    O = V(O)
    st = B.mat("wellstone", (120, 125, 135)); moss = B.mat("moss", (60, 100, 70))
    for k in range(14):
        a = k * 2 * math.pi / 14
        B.box(f"wellst{k}", (0.62, 0.42, 1.0), O + V((1.25 * math.cos(a), 1.25 * math.sin(a), 0.5)), st if k % 3 else moss,
              rot=(0, 0, a + math.pi / 2), bev=0.03)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=1.05, depth=0.1, location=tuple(O + V((0, 0, 0.82))))
    wa = bpy.context.object; wa.name = "well_water"
    B.assign(wa, B.mat("wellglow", (120, 220, 255), emit=(110, 210, 255), strength=3.5, sample=False))
    wood = B.mat("trim", (120, 80, 50))
    for sx in (-1, 1):
        B.box(f"wellpost{sx}", (0.18, 0.18, 2.6), O + V((1.35 * sx, 0, 1.3)), wood)
    B.box("wellbeam", (2.9, 0.16, 0.16), O + V((0, 0, 2.5)), wood)
    B.prism("wellroof", -1.8, 1.8, -1.0, 1.0, 2.6, 0.9, B.mat("roofwood", (90, 60, 45)))
    B.box("wellrope", (0.03, 0.03, 1.0), O + V((0, 0, 2.0)), B.mat("rope", (190, 160, 110)), bev=0)
    B.box("wellbucket", (0.3, 0.3, 0.3), O + V((0, 0, 1.4)), wood)
    return B.point(tuple(O + V((0, 0, 1.6))), 380, color=(0.55, 0.85, 1.0), size=0.8)


def forest_night(world=0.3, sun=1.6):
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(-40), 0, math.radians(20)))
    s = bpy.context.object; s.data.energy = sun; s.data.color = B.srgb(160, 185, 255); s.data.angle = math.radians(5)
    w = bpy.data.worlds.new("w"); B.sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*B.srgb(70, 85, 160), 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = world
    return s


def forest(center=(0, 0, 0), r0=13.5, r1=60, n=170, seed=21, path=None):
    """Arbres en blocs autour d'une clairière ; `path` = couloir (x0, x1) laissé libre côté -Y."""
    C = V(center); random.seed(seed)
    mt = B.mat("trunk", (60, 45, 40)); ml = B.mat("leaf_n", (25, 55, 60)); ml2 = B.mat("leaf_n2", (30, 70, 70))
    B.box("fground", (240, 240, 0.2), C + V((0, 0, -0.1)), B.mat("fground", (40, 62, 58)), bev=0)
    for k in range(n):
        a = random.uniform(0, 2 * math.pi); r = random.uniform(r0, r1)
        x, y = C.x + r * math.cos(a), C.y + r * math.sin(a)
        if path and path[0] < x < path[1] and y < C.y - r0 + 2:
            continue
        tree(f"ft{k}", x, y, random.uniform(7, 12), mt, ml if k % 2 else ml2)
    sk = B.sky(center=tuple(C), radius=120, stars=380, moon=True, dead_star=False,
               colors=((60, 55, 120), (30, 40, 100), (10, 14, 50)))
    return sk


def bushes(y=-12.0, x0=-5, x1=5, seed=4, gap=None):
    random.seed(seed)
    bm = B.mat("bush", (35, 80, 60)); bm2 = B.mat("bush2", (45, 95, 70))
    x = x0
    k = 0
    while x < x1:
        if gap and gap[0] < x < gap[1]:
            x += 0.5; continue
        sz = random.uniform(1.0, 1.7)
        B.box(f"bush{k}", (sz, sz * 0.9, sz), (x, y + random.uniform(-0.3, 0.3), sz / 2 - 0.05), bm if k % 2 else bm2, bev=0.05,
              rot=(0, 0, random.uniform(0, 1)))
        B.box(f"bushT{k}", (sz * 0.7, sz * 0.7, sz * 0.6), (x + 0.2, y + random.uniform(-0.2, 0.2), sz + 0.1), bm2 if k % 2 else bm, bev=0.05,
              rot=(0, 0, random.uniform(0, 1)))
        x += sz * 0.85; k += 1


RING = [(5.5, 30), (7.0, 40), (8.6, 50)]
POMPON_RING = (0.0, -5.5)


def plush_ring(skip_front=False, talkers=(), seed=8, pompon=True):
    """Des centaines (≈120) de doudous en cercle autour du puits. Pompon au bord avant (-Y), face au puits."""
    random.seed(seed)
    out = {}
    for ri, (r, n) in enumerate(RING):
        for k in range(n):
            a = -math.pi / 2 + (k + 0.5 * (ri % 2)) * 2 * math.pi / n
            x, y = r * math.cos(a), r * math.sin(a)
            if ri == 0 and k == 0:
                continue  # place de Pompon
            if skip_front and y < -r * 0.85 and abs(x) < 2.2:
                continue
            kind = CROWD_KINDS[(k * 7 + ri * 3) % len(CROWD_KINDS)]
            nm = f"p{ri}_{k}"
            st = ["neutral", "talk"] if nm in talkers else ["neutral"]
            c = plush(nm, (x, y, 0), kind, s=random.uniform(0.55, 0.8), yaw=face_yaw((x, y), (0, 0)), crowd=True, states=st)
            out[nm] = c
    if pompon:
        x, y = POMPON_RING
        out["pompon"] = plush("pompon", (x, y, 0), "pompon", s=0.6, yaw=face_yaw((x, y), (0, 0)))
    return out


def notebook(P, rotx=-30, open_keys=None, scale=1.0):
    """Petit carnet en cuir (ouvert à plat) : page de gauche vierge, page de droite = prénoms."""
    P = V(P); s = scale
    base = B.empty("nb_base", P)
    leather = B.mat("leather", (95, 60, 40))
    B.box("nb_left", (0.75 * s, 1.0 * s, 0.06 * s), P + V((-0.38 * s, 0, 0)), leather, base, bev=0.005)
    B.plane("nb_pl", (0.68 * s, 0.92 * s), P + V((-0.38 * s, 0, 0.035 * s)), B.img_mat("carnet_blank", B.TEX / "carnet_blank.png"), (0, 0, 0), base)
    hinge = B.empty("nb_hinge", P, base)
    B.box("nb_right", (0.75 * s, 1.0 * s, 0.06 * s), P + V((0.38 * s, 0, 0)), leather, hinge, bev=0.005)
    B.plane("nb_pr", (0.68 * s, 0.92 * s), P + V((0.38 * s, 0, 0.035 * s)), B.img_mat("carnet_page", B.TEX / "carnet_page.png"), (0, 0, 0), hinge)
    B.box("nb_ribbon", (0.03 * s, 0.4 * s, 0.005), P + V((0.05 * s, -0.55 * s, 0.03 * s)), B.mat("ribbon", (180, 30, 40)), hinge, bev=0)
    base.rotation_euler = (math.radians(rotx), 0, 0)
    for t, ang in (open_keys or []):
        rot(hinge, t, (0, -ang, 0))
    return base, hinge
