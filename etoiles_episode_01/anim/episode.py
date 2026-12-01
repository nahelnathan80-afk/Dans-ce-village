"""Épisode 1 « Dans mon village, chaque enfant a une étoile » — version animée style jeu en blocs.

  /home/user/bvenv/bin/python etoiles_episode_01/anim/episode.py --shots s01,s02 --out /home/user/frames_etoiles
  --preview : 1 image par plan, petite résolution (contrôle de cadrage)
"""
import argparse, math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "blocky"))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import lib as B  # noqa: E402
from lib import F, rot, loc, cam_key, Vector as V  # noqa: E402

END = 110.65
STARTS = [("s01", 0.0), ("s02", 1.6), ("s03", 4.8), ("s04", 8.3), ("s05", 10.5), ("s06", 11.9), ("s07", 14.5),
          ("s08", 17.4), ("s09", 19.6), ("s10", 21.9), ("s11", 23.6), ("s12", 25.7), ("s13", 27.8), ("s14", 30.6),
          ("s15", 33.7), ("s16", 36.0), ("s17", 39.5), ("s18", 40.35), ("s19", 43.1), ("s20", 44.9), ("s21", 46.0),
          ("s22", 49.0), ("s23", 53.1), ("s24", 54.7), ("s25", 56.3), ("s26", 58.9), ("s27", 60.7), ("s28", 63.3),
          ("s29", 64.4), ("s30", 66.1), ("s31", 69.7), ("s32", 74.6), ("s33", 77.3), ("s34", 80.1), ("s35", 82.3),
          ("s36", 84.5), ("s37", 86.1), ("s38", 89.8), ("s39", 93.6), ("s40", 96.3), ("s41", 98.0), ("s42", 100.8),
          ("s43", 104.6)]
RANGE = {s: (t, STARTS[i + 1][1] if i + 1 < len(STARTS) else END) for i, (s, t) in enumerate(STARTS)}
WIN_EYE = V((0, -2.9, 5.0))          # point de vue de la fenêtre de Lino
LINO_WIN = (0, -1.25, 1.6)          # Lino debout derrière sa fenêtre
T = B.TOWER
TOP = V((T.x, T.y, B.TOWER_H + 0.2))  # sol du balcon


def lino_kid(pos=LINO_WIN, name="lino"):
    return B.kid(name, pos)


def double_kid(pos=LINO_WIN):
    return B.kid("double", pos, face="double", scarf=(150, 150, 160))


def mother(pos, name="mother"):
    return B.adult(name, pos, face="mother", dress=(240, 232, 214), hair=(110, 70, 40), hair_style="bun")


def keeper(pos):
    return B.adult("keeper", pos, face="keeper", dress=(30, 40, 90), hair=(205, 205, 215), hair_style="none",
                   cape=True, braid=(210, 210, 220))


def village_night(**kw):
    B.village(**kw)
    s = B.sky()
    B.night_light()
    return s


def lean_window(c, t0, t_lean, look_up=True):
    for sx in (-1, 1):
        c.arms[sx].rotation_euler = (math.radians(70), 0, 0)
    rot(c.waist, t0, (0, 0, 0)); rot(c.waist, t_lean, (24, 0, 0))
    if look_up:
        rot(c.neck, t0, (0, 0, 0)); rot(c.neck, t_lean + 0.6, (-22, 0, 4))


# ------------------------------------------------------------------ plans
def s01(t0, t1):
    sk = village_night()
    h, hm, *_ = B.hero_star(sk["moon_pos"], WIN_EYE)
    c = B.camera("cam", 24)
    cam_key(c, t0, (6, 14, 16), (-6, -40, 10), 24)
    cam_key(c, t1, (5, 9, 14), (-6, -40, 11), 24)


def s02(t0, t1):
    sk = village_night()
    h, hm, right, up = B.hero_star(sk["moon_pos"], WIN_EYE)
    B.star_anim(h, hm, [(t0, 16, 1), (2.8, 16, 1), (3.0, 26, 1.3), (3.4, 16, 1)])
    c = B.camera("cam", 22)
    tgt = sk["moon_pos"] + right * 8 - up * 18
    cam_key(c, t0, (1, -8, 1.8), tgt - up * 12, 22)
    cam_key(c, t1, (1, -8, 1.8), tgt, 24)


def s03(t0, t1):
    sk = B.sky(); B.night_light()
    h, hm, right, up = B.hero_star(sk["moon_pos"], WIN_EYE)
    B.star_anim(h, hm, [(t0, 16, 1), (5.6, 16, 1), (5.72, 3, 0.5), (5.86, 16, 1), (6.5, 14, 1), (6.62, 2, 0.4),
                        (6.8, 12, 0.9), (7.0, 4, 0.6), (7.3, 0, 0.001), (t1 + 1, 0, 0.001)])
    c = B.camera("cam", 60)
    cam_key(c, t0, tuple(WIN_EYE), tuple(h.location), 60)
    cam_key(c, t1, tuple(WIN_EYE), tuple(h.location), 85)


def s04(t0, t1):
    sk = village_night()
    B.hero_star(sk["moon_pos"], WIN_EYE)
    c = B.camera("cam", 26)
    cam_key(c, t0, (14, 6, 9), (T.x, T.y, 14), 26)
    cam_key(c, t1, (11, -4, 11), (T.x, T.y, 16), 28)


def s05(t0, t1):
    # flash-back : une maman tient son bébé près de la fenêtre, une étoile s'allume dehors
    O = V((0, 0, 0))
    B.room("r5", O, w=6, d=6, h=4, wall=(230, 200, 160), window=(1.2, 2.4))
    B.night_light(world=0.6)
    B.point((0, -1, 3), 160)
    m = mother((-0.6, 0.6, 0), name="mom5")
    for sx in (-1, 1):
        m.arms[sx].rotation_euler = (math.radians(65), 0, math.radians(-15 * sx))
    bb = B.baby("baby", (-0.6, -0.25, 2.0))
    rot(m.neck, t0, (12, 0, 0)); m.face(t0, "smile")
    bb.face(t0, "neutral"); bb.face(t0 + 0.6, "blink"); bb.face(t0 + 0.75, "neutral")
    m.finalize_faces(t0, t1); bb.finalize_faces(t0, t1, blinks=False)
    c = B.camera("cam", 40)
    cam_key(c, t0, (1.3, -5.0, 2.6), (-0.5, 0.2, 2.4), 40)
    cam_key(c, t1, (1.0, -4.2, 2.6), (-0.5, 0.2, 2.4), 42)


def tower_inside(O):
    """Intérieur de la tour : escalier droit en blocs le long du mur, fenêtre étroite."""
    st = B.mat("towerstone", (120, 125, 150))
    B.room("tw", O, w=7, d=12, h=15, wall=(110, 115, 140), floor=(90, 90, 105))
    for k in range(18):
        B.box(f"step{k}", (2.2, 0.55, 0.3 + 0.55 * k), O + V((1.8, -5.0 + 0.55 * k, (0.3 + 0.55 * k) / 2)), st, bev=0.02)
    B.box("tw_win", (0.6, 0.1, 1.6), O + V((-1.5, 5.9, 8)), B.mat("nightwin", (30, 40, 100), emit=(40, 50, 130), strength=1.5, sample=False), bev=0)
    B.box("landing", (4.0, 2.0, 0.3), O + V((1.2, 5.0, 9.9)), st)


def s06(t0, t1):
    O = V((0, 0, 0))
    tower_inside(O)
    B.night_light(world=0.8, sun_energy=0.8)
    B.point((-1.0, -2.0, 4.0), 120, color=(0.8, 0.8, 1.0))
    k = keeper((1.8, -2.6, 0.5))
    lamp = B.box("k_lamp", (0.35, 0.35, 0.45), (0, 0, 0), B.mat("lamp", (255, 210, 120), emit=(255, 190, 90), strength=18))
    lamp.location = k.arms[1].location + V((0, -0.3, -1.1)); B._parent(lamp, k.arms[1])
    l = B.point((0, 0, 0), 60); l.location = lamp.location; B._parent(l, lamp)
    k.arms[1].rotation_euler = (math.radians(40), 0, 0)
    k.walk(t0, t1, (1.8, -3.9, 1.4), (1.8, -0.6, 4.7), step=0.6, amp=22)
    k.face(t0, "neutral")
    ct = B.cat("cat", (1.8, -3.2, 0.3))
    ct.root.rotation_euler = (0, 0, 0)
    loc(ct.root, t0, (1.8, -4.9, 0.6)); loc(ct.root, t1, (1.8, -2.75, 2.5))
    rot(ct.neck, t0, (0, 0, 0)); rot(ct.neck, t1 - 0.6, (0, 0, 0)); rot(ct.neck, t1, (0, 0, 160))  # se retourne vers nous
    k.finalize_faces(t0, t1); ct.finalize_faces(t0, t1)
    c = B.camera("cam", 24)
    cam_key(c, t0, (-2.4, -5.5, 1.4), (1.8, -2.2, 3.4), 24)
    cam_key(c, t1, (-2.2, -4.6, 1.8), (1.8, -0.8, 5.0), 24)


def s07(t0, t1):
    sk = village_night(slope_houses=True)
    k = keeper(tuple(TOP + V((0, -2.2, 0))))
    k.root.rotation_euler = (0, 0, math.radians(180))  # face au ciel (vers +Y ? on regarde la lune)
    k.root.rotation_euler = (0, 0, 0)
    rot(k.arms[-1], t0, (0, 0, 0)); rot(k.arms[1], t0, (0, 0, 0))
    rot(k.arms[-1], t0 + 0.6, (170, 0, -15)); rot(k.arms[1], t0 + 0.6, (170, 0, 15))
    rot(k.neck, t0, (0, 0, 0)); rot(k.neck, t0 + 0.6, (-25, 0, 0))
    k.face(t0, "neutral"); k.face(t0 + 0.6, "up")
    # étincelle dorée qui monte et devient une étoile
    gm = B.mat("spark", (255, 210, 90), emit=(255, 200, 80), strength=25, sample=False)
    sp = B.box("spark", (0.35, 0.35, 0.35), tuple(TOP + V((0, -2.4, 4.0))), gm, bev=0)
    loc(sp, t0, sp.location.copy()); loc(sp, t0 + 0.7, sp.location.copy())
    target = TOP + V((0, -2.4, 4.0)) + B.MOON_DIR.normalized() * 40 + V((-14, 0, 6))
    loc(sp, t1 - 0.4, target)
    rot(sp, t0, (0, 0, 0)); rot(sp, t1, (360, 720, 0))
    sp.scale = (1, 1, 1); sp.keyframe_insert("scale", frame=F(t0 + 0.7))
    sp.scale = (6, 6, 6); sp.keyframe_insert("scale", frame=F(t1 - 0.4))
    k.finalize_faces(t0, t1)
    c = B.camera("cam", 24)
    eye0 = TOP + V((4.6, -7.5, 2.0))
    cam_key(c, t0, tuple(eye0), tuple(TOP + V((0, -2.4, 3.6))), 22)
    cam_key(c, t1, tuple(eye0 + V((0.3, 0.6, 0.4))), tuple(TOP + V((-1, -5, 6))), 22)


def window_kid(name, x, y, z, face="girl", sweater=(220, 100, 150), hair=(150, 90, 40), style="pigtails", scarf=None, yaw=180):
    k = B.kid(name, (x, y, z), face=face, sweater=sweater, hair=hair, hair_style=style, scarf=scarf, pendant=False)
    k.root.rotation_euler = (0, 0, math.radians(yaw))
    return k


def s08(t0, t1):
    sk = village_night()
    B.hero_star(sk["moon_pos"], WIN_EYE)
    kids = []
    # enfants aux fenêtres des maisons d'en face (façades vers +Y à y=-16)
    for k, (x, wx) in enumerate([(-13, -1.4), (-6.5, 1.4), (6.5, -1.4), (13, 1.4)]):
        hh = 4.5 + (k % 3) * 1.3
        z = hh - 1.6 - 2.1
        kk = window_kid(f"kid{k}", x + wx, -15.6, z, face=["girl", "kid2", "friend", "kid2"][k],
                        sweater=[(220, 100, 150), (90, 160, 90), (200, 120, 50), (120, 100, 200)][k],
                        hair=[(150, 90, 40), (40, 30, 20), (30, 20, 15), (90, 60, 30)][k],
                        style=["pigtails", "short", "short", "curly"][k])
        B.window_box(f"wb{k}", x + wx, -16.0, z + 0.65)
        kk.face(t0, "up")
        rot(kk.arms[1], t0, (0, 0, 0))
        for j in range(5):
            rot(kk.arms[1], t0 + 0.2 + j * 0.4 + 0.1 * k, (160, 0, 25 if j % 2 else -10))
        kk.finalize_faces(t0, t1)
    c = B.camera("cam", 24)
    cam_key(c, t0, (-1.0, -3.5, 2.2), (-0.5, -16.5, 4.4), 18)
    cam_key(c, t1, (0.6, -4.0, 2.2), (0.5, -16.5, 4.4), 18)


def s09(t0, t1):
    sk = village_night()
    kk = window_kid("girl", -6.5 + 1.4, -15.6, 5.8 - 1.6 - 2.1, face="girl")
    B.window_box("wbg", -6.5 + 1.4, -16.0, 5.8 - 1.6 - 2.1 + 0.65)
    kk.face(t0, "up"); kk.face(t0 + 0.5, "kiss"); kk.face(t0 + 1.3, "smile")
    rot(kk.arms[1], t0, (0, 0, 0)); rot(kk.arms[1], t0 + 0.45, (150, 0, 0)); rot(kk.arms[1], t0 + 1.1, (170, 0, 30))
    rot(kk.neck, t0, (0, 0, 0)); rot(kk.neck, t0 + 0.4, (-15, 0, 0))
    kk.finalize_faces(t0, t1)
    hc = V((-5.1, -15.6, 5.8 - 1.6 - 2.1 + 2.33))
    c = B.camera("cam", 50)
    cam_key(c, t0, tuple(hc + V((0.8, 5.0, -0.2))), tuple(hc + V((0, 0, -0.3))), 50)
    cam_key(c, t1, tuple(hc + V((0.6, 4.4, -0.2))), tuple(hc + V((0, 0, -0.3))), 52)


def s10(t0, t1):
    sk = village_night()
    l = lino_kid()
    lean_window(l, t0, t0 + 0.4)
    rot(l.arms[1], t0, (70, 0, 0)); rot(l.arms[1], t0 + 0.5, (165, 0, 10))
    l.face(t0, "up"); l.face(t0 + 0.2, "smile")
    l.talk(t0 + 0.2, t0 + 0.9, base="up")
    l.finalize_faces(t0, t1)
    c = B.camera("cam", 42)
    cam_key(c, t0, (0.9, -6.6, 4.5), (0, -2.4, 4.35), 42)
    cam_key(c, t1, (0.7, -6.0, 4.5), (0, -2.4, 4.4), 44)


def s11(t0, t1):
    sk = village_night()
    h, hm, right, up = B.hero_star(sk["moon_pos"], WIN_EYE)
    B.star_anim(h, hm, [(t0, 16, 1), (24.4, 16, 1), (24.6, 24, 1.25), (25.0, 16, 1)])
    c = B.camera("cam", 30)
    tgt = sk["moon_pos"] + right * 8.5 - up * 7
    cam_key(c, t0, tuple(WIN_EYE), tuple(tgt), 30)
    cam_key(c, t1, tuple(WIN_EYE), tuple(tgt), 34)


def lino_room(O):
    """Chambre de Lino (intérieur) : lit, étagère, fenêtre de nuit, tapis."""
    B.room("lr", O, w=7, d=6, h=4, wall=(120, 150, 205), floor=(170, 110, 70), window=(-1.8, 2.3))
    B.bed("lbed", O + V((1.6, 1.4, 0)), color=(220, 90, 80))
    B.box("rug", (2.4, 1.6, 0.04), O + V((-0.8, -0.6, 0.02)), B.mat("rug", (240, 170, 170)), bev=0)
    B.box("lr_shelf", (1.6, 0.35, 0.1), O + V((-2.0, 2.8, 2.6)), B.mat("trim", (120, 80, 50)))
    cols = [(220, 80, 80), (80, 170, 90), (240, 200, 70), (90, 120, 220), (200, 120, 200)]
    for k in range(5):
        B.box(f"lr_bk{k}", (0.18, 0.28, 0.42), O + V((-2.6 + 0.25 * k, 2.8, 2.86)), B.mat(f"bk{k}", cols[k]), bev=0.005)
    B.box("lamp_t", (0.5, 0.5, 0.7), O + V((-0.1, 2.5, 0.35)), B.mat("trim", (120, 80, 50)))
    B.box("lamp_b", (0.4, 0.4, 0.4), O + V((-0.1, 2.5, 0.95)), B.mat("lamp", (255, 210, 120), emit=(255, 190, 90), strength=10))
    B.point(tuple(O + V((-0.1, 2.0, 1.3))), 90)
    B.point(tuple(O + V((0.5, -1.5, 3.4))), 120, color=(1, 0.85, 0.7))


def lying_lino(O):
    l = B.kid("lino", tuple(O + V((1.6, 0.05, 1.0))))
    l.root.rotation_euler = (math.radians(-90), 0, 0)
    return l


def s12(t0, t1):
    O = V((0, 0, 0))
    lino_room(O); B.night_light(world=0.5, sun_energy=0.6)
    l = lying_lino(O)
    l.face(t0, "smile")
    m = mother(tuple(O + V((3.0, 1.4, 0))))
    m.root.rotation_euler = (0, 0, math.radians(95))
    rot(m.waist, t0, (18, 0, 0)); rot(m.waist, t1, (24, 0, 0))
    rot(m.arms[1], t0, (40, 0, 0)); rot(m.arms[1], t0 + 0.8, (75, 0, 0)); rot(m.arms[1], t0 + 1.6, (60, 0, 0))
    m.face(t0, "smile"); m.talk(t0 + 0.1, 27.4, base="smile")
    l.finalize_faces(t0, t1); m.finalize_faces(t0, t1)
    c = B.camera("cam", 30)
    cam_key(c, t0, tuple(O + V((-1.8, -2.6, 3.1))), tuple(O + V((1.9, 1.6, 1.5))), 24)
    cam_key(c, t1, tuple(O + V((-1.4, -2.2, 3.1))), tuple(O + V((1.9, 1.6, 1.5))), 24)


def s13(t0, t1):
    O = V((0, 0, 0))
    lino_room(O); B.night_light(world=0.5, sun_energy=0.6)
    l = lying_lino(O)
    # tient son pendentif au-dessus de lui
    rot(l.arms[-1], t0, (0, 0, 0)); rot(l.arms[-1], t0 + 0.5, (120, 0, 20))
    l.face(t0, "smile")
    head = O + V((1.6, 2.38, 1.0))
    c = B.camera("cam", 45)
    cam_key(c, t0, tuple(head + V((0.2, -1.6, 2.2))), tuple(head + V((0, -0.3, 0))), 30)
    cam_key(c, t1, tuple(head + V((0.15, -1.3, 2.0))), tuple(head + V((0, -0.3, 0))), 32)
    l.finalize_faces(t0, t1)


# --- 30.6 → 43.1 : passage du test (fenêtre, l'étoile clignote et s'éteint)
def lino_window_scene(t0, t1):
    sk = village_night()
    h, hm, right, up = B.hero_star(sk["moon_pos"], WIN_EYE)
    B.star_anim(h, hm, [(t0 - 1, 16, 1), (36.40, 16, 1), (36.52, 2, 0.5), (36.66, 16, 1), (36.80, 4, 0.6), (36.95, 16, 1),
                        (37.95, 16, 1), (38.10, 0.4, 0.25), (38.45, 15, 1), (39.05, 15, 1), (39.22, 0.3, 0.2),
                        (39.60, 12, 0.9), (40.70, 11, 0.9), (40.95, 3, 0.5), (41.08, 7, 0.7), (41.40, 0, 0.001), (44, 0, 0.001)])
    l = lino_kid()
    for sx in (-1, 1):
        l.arms[sx].rotation_euler = (math.radians(70), 0, 0)
    rot(l.waist, 30.6, (0, 0, 0)); rot(l.waist, 31.4, (0, 0, 0)); rot(l.waist, 32.8, (24, 0, 0)); rot(l.waist, 43.1, (24, 0, -3))
    rot(l.neck, 30.6, (0, 0, 0)); rot(l.neck, 32.4, (0, 0, 0)); rot(l.neck, 33.4, (-22, 0, 4))
    rot(l.neck, 39.4, (-20, 0, 2)); rot(l.neck, 39.7, (-8, 0, -4)); rot(l.neck, 43.1, (-8, 0, -6))
    l.face(30.6, "neutral"); l.face(32.6, "up")
    l.talk(33.83, 35.05, base="up")
    l.face(39.45, "worried")
    l.finalize_faces(t0, t1)
    return sk, h, right, up


def s14(t0, t1):
    lino_window_scene(t0, t1)
    c = B.camera("cam", 28)
    cam_key(c, t0, (2.4, -13.0, 2.2), (0, -2, 4.6), 28)
    cam_key(c, t1, (1.6, -10.2, 2.9), (0, -2, 4.7), 28)


def s15(t0, t1):
    lino_window_scene(t0, t1)
    c = B.camera("cam", 42)
    cam_key(c, t0, (0.7, -6.4, 4.5), (0, -2.4, 4.35), 42)
    cam_key(c, t1, (0.6, -5.8, 4.5), (0, -2.4, 4.35), 45)


def s16(t0, t1):
    sk, h, right, up = lino_window_scene(t0, t1)
    c = B.camera("cam", 30)
    tgt = sk["moon_pos"] + right * 8.5 - up * 7
    cam_key(c, t0, tuple(WIN_EYE), tuple(tgt), 30)
    cam_key(c, t1, tuple(WIN_EYE), tuple(tgt), 33)


def s17(t0, t1):
    lino_window_scene(t0, t1)
    c = B.camera("cam", 55)
    cam_key(c, t0, (-0.6, -6.2, 4.45), (0, -2.4, 4.25), 55)
    cam_key(c, t1, (-0.5, -5.6, 4.45), (0, -2.4, 4.25), 62)


def s18(t0, t1):
    sk, h, right, up = lino_window_scene(t0, t1)
    c = B.camera("cam", 34)
    tgt = sk["moon_pos"] + right * 8.5 - up * 7
    cam_key(c, t0, tuple(WIN_EYE), tuple(tgt), 34)
    cam_key(c, t1, tuple(WIN_EYE), tuple(sk["moon_pos"] + right * 11 - up * 5), 42)


def hallway(O):
    B.room("hw", O, w=4, d=16, h=4, wall=(200, 170, 140), floor=(140, 90, 55))
    B.box("runner", (1.4, 14, 0.03), O + V((0, 0, 0.02)), B.mat("runner", (170, 60, 60)), bev=0)
    for k, y in enumerate((-4, 0.5, 5)):
        B.box(f"hw_door{k}", (0.1, 1.3, 2.4), O + V((1.95, y, 1.2)), B.mat("trim", (120, 80, 50)))
        B.box(f"hw_frame{k}", (0.6, 0.06, 0.4), O + V((-1.95, y, 2.4)), B.mat(f"frame{k}", [(90, 120, 200), (200, 160, 60), (90, 160, 100)][k]))
    B.box("hw_endglow", (1.4, 0.1, 2.4), O + V((0, 7.9, 1.2)), B.mat("winglow", (255, 200, 120), emit=(255, 180, 90), strength=4, sample=False), bev=0)
    for y in (-5, 0, 5):
        B.point(tuple(O + V((0, y, 3.4))), 70, color=(1, 0.8, 0.6))


def s19(t0, t1):
    O = V((0, 0, 0))
    hallway(O); B.night_light(world=0.4, sun_energy=0.4)
    l = B.kid("lino", (0, 6.5, 0))
    l.walk(t0, t1, (0, 6.5, 0), (0, -2.0, 0), step=0.32, amp=40, run=True)
    l.face(t0, "worried")
    l.finalize_faces(t0, t1)
    c = B.camera("cam", 30)
    cam_key(c, t0, (0.5, -5.5, 2.0), (0, 4, 1.8), 30)
    cam_key(c, t1, (0.5, -6.5, 2.0), (0, 2, 1.8), 30)


def mother_room(O):
    B.room("mr", O, w=8, d=7, h=4.2, wall=(190, 170, 210), floor=(150, 100, 60), window=(2.2, 2.4))
    B.bed("mbed", O + V((-0.8, 1.6, 0)), color=(110, 140, 200), length=3.4, width=2.6)
    B.box("nightstand", (0.8, 0.7, 0.8), O + V((1.2, 2.6, 0.4)), B.mat("trim", (120, 80, 50)))
    B.box("ns_lamp", (0.35, 0.35, 0.4), O + V((1.2, 2.6, 1.0)), B.mat("lamp", (255, 210, 120), emit=(255, 190, 90), strength=8))
    B.point(tuple(O + V((1.0, 2.0, 1.5))), 70)
    B.point(tuple(O + V((0, -2.5, 3.6))), 90, color=(0.75, 0.8, 1.0))


def mother_in_bed(O, sitting=False):
    m = mother(tuple(O + V((-0.8, 2.6, 0.25))))
    if sitting:
        m.root.location = O + V((-0.8, 2.1, -0.55))
    else:
        m.root.rotation_euler = (math.radians(-85), 0, 0)
        m.root.location = O + V((-0.8, 0.1, 1.05))
    return m


def s20(t0, t1):
    O = V((0, 0, 0))
    mother_room(O); B.night_light(world=0.4, sun_energy=0.5)
    m = mother_in_bed(O)
    m.face(t0, "sleep"); m.face(t0 + 0.7, "blink"); m.face(t0 + 0.85, "neutral")
    l = B.kid("lino", tuple(O + V((1.0, 0.8, 0))))
    l.root.rotation_euler = (0, 0, math.radians(-110))
    for k in range(6):
        rot(l.arms[-1], t0 + k * 0.15, (75 + (12 if k % 2 else -12), 0, 0))
        rot(l.arms[1], t0 + k * 0.15, (75 + (-12 if k % 2 else 12), 0, 0))
    l.face(t0, "worried")
    m.finalize_faces(t0, t1, blinks=False); l.finalize_faces(t0, t1)
    c = B.camera("cam", 30)
    cam_key(c, t0, tuple(O + V((-3.6, -2.6, 3.0))), tuple(O + V((0.0, 1.6, 1.3))), 24)
    cam_key(c, t1, tuple(O + V((-3.3, -2.2, 3.0))), tuple(O + V((0.0, 1.6, 1.3))), 24)


def s21(t0, t1):
    O = V((0, 0, 0))
    mother_room(O); B.night_light(world=0.4, sun_energy=0.5)
    l = B.kid("lino", tuple(O + V((0.9, 0.3, 0))))
    l.root.rotation_euler = (0, 0, math.radians(-150))
    rot(l.arms[1], t0, (0, 0, 0)); rot(l.arms[1], 47.3, (0, 0, 0)); rot(l.arms[1], 47.6, (100, 0, -40))
    l.face(t0, "worried")
    l.talk(46.9, 48.3, base="worried")
    l.face(48.3, "shock")
    l.finalize_faces(t0, t1)
    hc = O + V((0.9, 0.3, 2.33))
    c = B.camera("cam", 45)
    cam_key(c, t0, tuple(hc + V((-2.6, 2.2, 0.0))), tuple(hc), 45)
    cam_key(c, t1, tuple(hc + V((-2.2, 1.8, 0.0))), tuple(hc), 48)


def s22(t0, t1):
    O = V((0, 0, 0))
    mother_room(O); B.night_light(world=0.4, sun_energy=0.5)
    m = mother_in_bed(O, sitting=True)
    m.face(t0, "neutral"); m.face(t0 + 0.4, "blank")
    rot(m.neck, t0, (0, 0, 0)); rot(m.neck, t1, (0, 0, -6))
    m.finalize_faces(t0, t1, blinks=False)
    hc = m.root.location + V((0, 0, 2.88))
    c = B.camera("cam", 50)
    cam_key(c, t0, tuple(hc + V((0.3, -4.0, 0.0))), tuple(hc), 50)
    cam_key(c, t1, tuple(hc + V((0.2, -2.9, 0.0))), tuple(hc), 52)


def s23(t0, t1):
    O = V((0, 0, 0))
    mother_room(O); B.night_light(world=0.4, sun_energy=0.5)
    m = mother_in_bed(O, sitting=True)
    m.root.rotation_euler = (0, 0, math.radians(25))
    m.face(t0, "blank"); m.talk(53.2, 53.9, base="blank")
    rot(m.waist, t0, (0, 0, 0)); rot(m.waist, t1, (-10, 0, 0))
    l = B.kid("lino", tuple(O + V((2.6, 0.2, 0))))
    l.root.rotation_euler = (0, 0, math.radians(115))
    l.face(t0, "shock")
    m.finalize_faces(t0, t1, blinks=False); l.finalize_faces(t0, t1)
    c = B.camera("cam", 26)
    cam_key(c, t0, tuple(O + V((-2.0, -3.4, 2.6))), tuple(O + V((0.9, 1.2, 1.7))), 22)
    cam_key(c, t1, tuple(O + V((-1.8, -3.1, 2.6))), tuple(O + V((0.9, 1.2, 1.7))), 22)


def s24(t0, t1):
    village_night()
    l = B.kid("lino", (-1.6, -3.0, 0))
    l.walk(t0, t1, (-2.2, -2.6, 0), (-1.0, -7.5, 0), step=0.45, amp=25)
    l.face(t0, "worried")
    # indice : le double (écharpe grise) tourne au coin, au fond de la rue
    d = double_kid((14, -9, 0))
    d.walk(t0, t1, (14, -9, 0), (20, -9, 0), step=0.45, amp=25)
    l.finalize_faces(t0, t1); d.finalize_faces(t0, t1)
    c = B.camera("cam", 26)
    cam_key(c, t0, (-4.5, -15.5, 2.4), (0.5, -4.5, 2.2), 22)
    cam_key(c, t1, (-4.2, -15.0, 2.4), (1.5, -6.0, 2.2), 22)


def s25(t0, t1):
    village_night()
    l = B.kid("lino", (0, -8, 0))
    l.root.rotation_euler = (0, 0, math.radians(-90))
    l.face(t0, "worried"); l.face(57.0, "talk"); l.face(57.2, "worried")
    rot(l.neck, t0, (0, 0, 0)); rot(l.neck, 57.0, (0, 0, 30)); rot(l.neck, t1, (0, 0, 70))
    rot(l.arms[-1], 56.9, (0, 0, 0)); rot(l.arms[-1], 57.2, (60, 0, -20))
    f = B.kid("friend", (-4, -9.0, 0), face="friend", sweater=(70, 150, 80), hair=(30, 20, 15), hair_style="short",
              cap=(210, 50, 50), scarf=None, pendant=False)
    f.walk(t0, t1, (-5, -9.4, 0), (6, -9.4, 0), step=0.45, amp=25)
    f.face(t0, "smile")
    l.finalize_faces(t0, t1); f.finalize_faces(t0, t1)
    c = B.camera("cam", 32)
    cam_key(c, t0, (1.5, -15, 2.4), (0, -8.4, 2.0), 32)
    cam_key(c, t1, (2.0, -14.4, 2.4), (0.5, -8.4, 2.0), 32)


def s26(t0, t1):
    village_night()
    dg = B.dog("dog", (0, -8, 0))
    dg.root.rotation_euler = (0, 0, math.radians(180))
    dg.face(t0, "neutral"); dg.face(59.6, "growl")
    rot(dg.neck, t0, (0, 0, 0)); rot(dg.neck, 59.6, (8, 0, 0)); rot(dg.neck, 59.75, (12, 0, 0)); rot(dg.neck, 59.9, (8, 0, 0))
    l = B.kid("lino", (0, -4.5, 0))
    l.face(t0, "worried"); l.face(59.7, "shock")
    l.root.rotation_euler = (0, 0, math.radians(180))
    dg.finalize_faces(t0, t1, blinks=False); l.finalize_faces(t0, t1)
    c = B.camera("cam", 32)
    cam_key(c, t0, (1.6, -4.2, 1.5), (0, -8.4, 1.0), 30)
    cam_key(c, t1, (1.4, -4.8, 1.4), (0, -8.4, 1.0), 32)


def s27(t0, t1):
    village_night()
    l = B.kid("lino", (T.x + 3, T.y + 15, 11.6))
    p0 = V((T.x + 3.2, T.y + 16, 11.65))
    p1 = V((T.x + 3.0, T.y + 6.5, 11.65))
    l.walk(t0, t1, p0, p1, step=0.32, amp=40, run=True)
    l.face(t0, "worried")
    l.finalize_faces(t0, t1)
    c = B.camera("cam", 24)
    cam_key(c, t0, tuple(p0 + V((2.0, 7.0, 6.0))), tuple(V((T.x + 2, T.y + 6, 15))), 22)
    cam_key(c, t1, tuple(p0 + V((1.8, 4.5, 6.0))), tuple(V((T.x + 2, T.y + 5, 16))), 22)


def s28(t0, t1):
    O = V((0, 0, 0))
    tower_inside(O); B.night_light(world=0.8, sun_energy=0.8)
    land = O + V((1.2, 5.0, 10.05))
    B.point(tuple(land + V((-1.5, -3, 2.5))), 160, color=(0.85, 0.85, 1.0))
    k = keeper(tuple(land))
    k.root.rotation_euler = (0, 0, 0)
    lamp = B.box("k_lamp", (0.35, 0.35, 0.45), tuple(land + V((0.72, -0.4, 1.0))), B.mat("lamp", (255, 210, 120), emit=(255, 190, 90), strength=18))
    B._parent(lamp, k.arms[1]); k.arms[1].rotation_euler = (math.radians(35), 0, 0)
    B.point(tuple(land + V((0.7, -1.2, 1.5))), 120)
    ct = B.cat("cat", tuple(land + V((-1.2, -0.6, 0))))
    k.face(t0, "neutral"); rot(k.neck, t0, (10, 0, 0))
    k.finalize_faces(t0, t1); ct.finalize_faces(t0, t1)
    c = B.camera("cam", 28)
    cam_key(c, t0, tuple(O + V((1.0, -1.0, 7.4))), tuple(land + V((0, 0, 2.2))), 26)
    cam_key(c, t1, tuple(O + V((1.0, -0.4, 7.8))), tuple(land + V((0, 0, 2.2))), 26)


def observatory(O):
    """Salle de l'observatoire : télescope en laiton, pupitre et grand livre, fenêtre sur le ciel."""
    B.room("ob", O, w=9, d=8, h=6, wall=(70, 75, 120), floor=(110, 80, 60), window=(2.5, 3.6))
    brass = B.mat("brass", (210, 160, 60), 0.35)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.38, depth=4.6, location=tuple(O + V((2.2, 2.2, 3.0))), rotation=(math.radians(-55), 0, 0), vertices=12)
    B.assign(bpy.context.object, brass)
    B.box("tele_leg", (0.3, 0.3, 2.2), O + V((2.2, 1.6, 1.1)), B.mat("iron", (40, 40, 50), 0.5))
    B.box("tele_eye", (0.22, 0.6, 0.22), O + V((2.2, 0.45, 1.75)), brass)
    B.box("lectern", (1.2, 0.9, 1.6), O + V((-1.8, 1.0, 0.8)), B.mat("trim", (120, 80, 50)))
    B.box("lectern_top", (1.8, 1.3, 0.12), O + V((-1.8, 1.0, 1.66)), B.mat("trim", (120, 80, 50)), rot=(math.radians(-15), 0, 0))
    for k in range(4):
        B.box(f"ob_candle{k}", (0.15, 0.15, 0.4), O + V((-3.8 + 0.4 * k, 3.6, 2.2)), B.mat("lamp", (255, 210, 120), emit=(255, 190, 90), strength=10))
    B.point(tuple(O + V((-1.8, -0.5, 3.0))), 110)
    B.point(tuple(O + V((2.0, -1.0, 4.0))), 80, color=(0.7, 0.75, 1.0))


def book(O, open_t0=None, open_t1=None, page="page_names.png"):
    top = O + V((-1.8, 1.0, 1.78))
    cover = B.mat("cover", (120, 40, 40))
    base = B.empty("book_base", top)
    base.rotation_euler = (math.radians(-15), 0, 0)
    B.box("book_left", (1.0, 1.3, 0.12), top + V((-0.5, 0, 0)), cover, base)
    pm = B.img_mat("page", B.TEX / page)
    B.plane("page_left", (0.9, 1.2), top + V((-0.5, 0, 0.07)), pm, (0, 0, 0), base)
    hinge = B.empty("book_hinge", top, base)
    B.box("book_right", (1.0, 1.3, 0.12), top + V((0.5, 0, 0)), cover, hinge)
    B.plane("page_right", (0.9, 1.2), top + V((0.5, 0, 0.07)), pm, (0, 0, 0), hinge)
    if open_t0 is not None:
        rot(hinge, open_t0, (0, -178, 0)); rot(hinge, open_t1, (0, 0, 0))
    return top


def s29(t0, t1):
    O = V((0, 0, 0))
    tower_inside(O); B.night_light(world=0.8, sun_energy=0.8)
    land = O + V((1.2, 5.0, 10.05))
    B.point(tuple(land + V((-1.5, -3, 2.5))), 160, color=(0.85, 0.85, 1.0))
    k = keeper(tuple(land))
    ct = B.cat("cat", tuple(land + V((-1.2, -0.6, 0))))
    k.face(t0, "neutral"); k.face(t0 + 0.6, "smile")
    k.finalize_faces(t0, t1); ct.finalize_faces(t0, t1)
    hc = land + V((0, 0, 2.88))
    c = B.camera("cam", 50)
    cam_key(c, t0, tuple(hc + V((0.4, -4.0, -0.6))), tuple(hc), 50)
    cam_key(c, t1, tuple(hc + V((0.3, -3.4, -0.5))), tuple(hc), 52)


def s30(t0, t1):
    O = V((0, 0, 0))
    observatory(O); B.sky(center=tuple(O), radius=60, moon=False, dead_star=False); B.night_light(world=0.4, sun_energy=0.5)
    book(O, t0 + 0.2, t0 + 1.2)
    k = keeper(tuple(O + V((-3.2, 1.2, 0))))
    k.root.rotation_euler = (0, 0, math.radians(-60))
    rot(k.arms[-1], t0, (40, 0, 0)); rot(k.arms[-1], t0 + 0.5, (70, 0, 0)); rot(k.arms[-1], t0 + 1.2, (40, 0, 0))
    k.face(t0, "neutral")
    k.finalize_faces(t0, t1)
    c = B.camera("cam", 30)
    cam_key(c, t0, tuple(O + V((0.8, -3.6, 3.2))), tuple(O + V((-1.8, 1.0, 1.7))), 30)
    cam_key(c, t1, tuple(O + V((0.4, -2.6, 3.0))), tuple(O + V((-1.8, 1.0, 1.7))), 32)


def s31(t0, t1):
    O = V((0, 0, 0))
    observatory(O); B.night_light(world=0.4, sun_energy=0.5)
    top = book(O, page="page_names_gap.png")
    c = B.camera("cam", 40)
    # caméra fixe au-dessus de la page gauche (le prénom est incrusté au montage)
    pc = top + V((-0.5, 0, 0.1))
    cam_key(c, t0, tuple(pc + V((0, -0.55, 2.0))), tuple(pc), 40)
    cam_key(c, t1, tuple(pc + V((0, -0.55, 2.0))), tuple(pc), 40)


def s32(t0, t1):
    O = V((0, 0, 0))
    observatory(O); B.night_light(world=0.4, sun_energy=0.5)
    book(O)
    k = keeper(tuple(O + V((-1.0, -0.4, 0))))
    k.root.rotation_euler = (0, 0, math.radians(20))
    k.face(t0, "neutral"); k.talk(74.7, 76.25, base="neutral"); k.face(76.3, "smile")
    ct = B.cat("cat", tuple(O + V((-2.6, 1.4, 1.75))))  # assis sur le pupitre, nous fixe
    ct.root.rotation_euler = (0, 0, math.radians(15))
    k.finalize_faces(t0, t1); ct.finalize_faces(t0, t1)
    hc = O + V((-1.0, -0.4, 2.88))
    c = B.camera("cam", 42)
    cam_key(c, t0, tuple(hc + V((1.2, -4.0, -0.3))), tuple(hc + V((-0.4, 0, -0.2))), 42)
    cam_key(c, t1, tuple(hc + V((1.0, -3.4, -0.3))), tuple(hc + V((-0.4, 0, -0.2))), 44)


def s33(t0, t1):
    O = V((0, 0, 0))
    observatory(O); B.sky(center=tuple(O), radius=60, moon=False, dead_star=False); B.night_light(world=0.4, sun_energy=0.5)
    l = B.kid("lino", tuple(O + V((2.2, -0.9, 0))))
    l.root.rotation_euler = (0, 0, math.radians(180))
    rot(l.waist, t0, (0, 0, 0)); rot(l.waist, 79.0, (0, 0, 0)); rot(l.waist, 79.6, (25, 0, 0))
    l.face(t0, "worried")
    k = keeper(tuple(O + V((-0.4, 0.6, 0))))
    k.root.rotation_euler = (0, 0, math.radians(-120))
    rot(k.arms[1], t0, (0, 0, 0)); rot(k.arms[1], 78.0, (85, 0, 0))
    k.face(t0, "neutral")
    l.finalize_faces(t0, t1); k.finalize_faces(t0, t1)
    c = B.camera("cam", 26)
    cam_key(c, t0, tuple(O + V((4.0, -3.4, 2.8))), tuple(O + V((1.4, 0.6, 2.2))), 24)
    cam_key(c, t1, tuple(O + V((3.6, -3.0, 2.8))), tuple(O + V((1.4, 0.6, 2.2))), 26)


def telescope_sky(t0, t1, new_star=False):
    sk = B.sky(); B.night_light()
    eye = TOP + V((0, 0, 3))
    h, hm, right, up = B.hero_star(sk["moon_pos"], WIN_EYE, color=(225, 235, 255), name="newstar")
    if new_star:
        B.star_anim(h, hm, [(t0 - 1, 0, 0.001), (82.4, 0, 0.001), (82.7, 35, 1.6), (83.2, 18, 1.1), (t1 + 1, 18, 1.1)])
    else:
        B.star_anim(h, hm, [(t0 - 1, 0, 0.001), (t1 + 1, 0, 0.001)])
    c = B.camera("cam", 70)
    tgt = sk["moon_pos"] + right * 8.5
    cam_key(c, t0, tuple(WIN_EYE), tuple(tgt), 70)
    cam_key(c, t1, tuple(WIN_EYE), tuple(tgt), 76)


def s34(t0, t1):
    telescope_sky(t0, t1, new_star=False)


def s35(t0, t1):
    telescope_sky(t0, t1, new_star=True)


def s36(t0, t1):
    O = V((0, 0, 0))
    observatory(O); B.night_light(world=0.4, sun_energy=0.5)
    l = B.kid("lino", tuple(O + V((2.2, -0.9, 0))))
    l.root.rotation_euler = (0, 0, math.radians(15))
    rot(l.waist, t0, (10, 0, 0)); rot(l.waist, t0 + 0.4, (0, 0, 0))
    l.face(t0, "shock")
    l.finalize_faces(t0, t1, blinks=False)
    hc = O + V((2.2, -0.9, 2.33))
    c = B.camera("cam", 55)
    cam_key(c, t0, tuple(hc + V((1.0, -3.4, 0.1))), tuple(hc), 55)
    cam_key(c, t1, tuple(hc + V((0.8, -2.6, 0.1))), tuple(hc), 58)


def home_window_scene(t0, t1, hug=False):
    sk = village_night(tower=True)
    d = double_kid()
    for sx in (-1, 1):
        d.arms[sx].rotation_euler = (math.radians(70), 0, 0)
    d.face(t0, "neutral")
    m = None
    if hug:
        d.root.location = (-0.4, -1.25, 1.6)
        m = mother((0.5, -0.8, 3.35 - 1.65), name="mother")
        m.root.rotation_euler = (0, 0, math.radians(-40))
        rot(m.arms[-1], t0, (40, 0, 0)); rot(m.arms[-1], t0 + 0.5, (80, 0, 50))
        rot(m.arms[1], t0, (40, 0, 0)); rot(m.arms[1], t0 + 0.5, (75, 0, 20))
        m.face(t0, "smile")
        rot(d.neck, t0, (0, 0, 0)); rot(d.neck, 94.6, (0, 0, 0)); rot(d.neck, 95.3, (-25, 0, 10))
        d.face(94.8, "smile")
    return sk, d, m


def s37(t0, t1):
    sk, d, m = home_window_scene(t0, t1)
    d.finalize_faces(t0, t1)
    c = B.camera("cam", 30)
    eye = TOP + V((0, 3.4, 2.0))
    cam_key(c, t0, tuple(eye), (0, -2, 3), 30)
    cam_key(c, t1, tuple(eye), (0, -2, 4.6), 120)


def s38(t0, t1):
    sk, d, m = home_window_scene(t0, t1)
    rot(d.neck, t0, (0, 0, 25)); rot(d.neck, 91.0, (0, 0, 0)); rot(d.neck, 92.5, (0, 0, -8))
    d.face(91.0, "smile")
    d.finalize_faces(t0, t1)
    c = B.camera("cam", 45)
    cam_key(c, t0, (0.6, -7.2, 4.5), (0, -2.4, 4.35), 45)
    cam_key(c, t1, (0.4, -6.2, 4.5), (0, -2.4, 4.35), 50)


def s39(t0, t1):
    sk, d, m = home_window_scene(t0, t1, hug=True)
    d.finalize_faces(t0, t1); m.finalize_faces(t0, t1)
    c = B.camera("cam", 40)
    cam_key(c, t0, (-0.6, -8.0, 4.2), (0.1, -2.4, 4.8), 38)
    cam_key(c, t1, (-0.5, -7.0, 4.3), (0.1, -2.4, 4.8), 40)


def balcony_lino(t0, t1, keeper_behind=False):
    sk = village_night()
    h, hm, right, up = B.hero_star(sk["moon_pos"], WIN_EYE)
    B.star_anim(h, hm, [(t0 - 1, 0, 0.001), (t1 + 1, 0, 0.001)])
    nh, nhm, *_ = B.hero_star(sk["moon_pos"], WIN_EYE, color=(225, 235, 255), name="newstar")
    l = B.kid("lino", tuple(TOP + V((0.3, 2.5, 0))))
    l.root.rotation_euler = (0, 0, math.radians(180))  # regarde vers le village (+Y)
    k = None
    if keeper_behind:
        k = keeper(tuple(TOP + V((-2.4, 1.8, 0))))
        k.root.rotation_euler = (0, 0, math.radians(200))
    return sk, l, k


def s40(t0, t1):
    sk, l, k = balcony_lino(t0, t1)
    l.face(t0, "worried")
    rot(l.neck, t0, (15, 0, 0)); rot(l.neck, t1, (20, 0, 5))
    l.finalize_faces(t0, t1)
    c = B.camera("cam", 26)
    cam_key(c, t0, tuple(TOP + V((0.3, 0.4, 6.6))), tuple(TOP + V((0.6, 9, -3))), 24)
    cam_key(c, t1, tuple(TOP + V((0.3, 0.8, 6.4))), tuple(TOP + V((0.6, 9, -3))), 24)


def s41(t0, t1):
    sk = village_night()
    # lueur de l'aube à l'horizon (côté nord-est), qui grandit doucement
    gm = B.mat("dawn", (255, 170, 120), emit=(255, 150, 110), strength=0.0, sample=False)
    dawn = B.box("dawn", (120, 2, 14), (40, 140, 6), gm, bev=0)
    s = gm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    s.default_value = 0.2; s.keyframe_insert("default_value", frame=F(t0))
    s.default_value = 1.4; s.keyframe_insert("default_value", frame=F(t1))
    c = B.camera("cam", 30)
    cam_key(c, t0, tuple(TOP + V((2.4, 2.6, 2.5))), (40, 140, 8), 30)
    cam_key(c, t1, tuple(TOP + V((2.4, 2.6, 2.5))), (40, 140, 8), 36)


def s42(t0, t1):
    sk, l, k = balcony_lino(t0, t1, keeper_behind=True)
    l.face(t0, "worried")
    rot(l.neck, t0, (18, 0, 0)); rot(l.neck, 102.4, (18, 0, 0)); rot(l.neck, 103.0, (0, 0, 150))
    k.face(t0, "neutral")
    l.finalize_faces(t0, t1); k.finalize_faces(t0, t1)
    c = B.camera("cam", 28)
    cam_key(c, t0, tuple(TOP + V((2.4, 7.5, 2.8))), tuple(TOP + V((-0.8, 2.0, 2.2))), 26)
    cam_key(c, t1, tuple(TOP + V((2.1, 6.8, 2.8))), tuple(TOP + V((-0.8, 2.0, 2.2))), 26)


def s43(t0, t1):
    sk, l, k = balcony_lino(t0, t1)
    l.root.rotation_euler = (0, 0, 0)  # face au ciel (vers -Y, côté lune)
    l.root.location = TOP + V((0, -3.0, 0))
    rot(l.neck, t0, (-15, 0, 0)); rot(l.neck, t1, (-18, 0, 0))
    l.finalize_faces(t0, t1)
    c = B.camera("cam", 24)
    cam_key(c, t0, tuple(TOP + V((0.05, -1.6, 4.1))), tuple(TOP + V((0, -14, 2.6))), 22)
    cam_key(c, t1, tuple(TOP + V((0.05, -1.65, 4.0))), tuple(TOP + V((0, -14, 2.9))), 24)


SHOTS = {s: globals()[s] for s, _ in STARTS}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", default="all")
    ap.add_argument("--out", default="/home/user/frames_etoiles")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--samples", type=int, default=4)
    a = ap.parse_args(sys.argv[1:])
    ids = [s for s, _ in STARTS] if a.shots == "all" else a.shots.split(",")
    for s in ids:
        t0, t1 = RANGE[s]
        B.reset()
        SHOTS[s](t0, t1)
        if a.preview:
            mid = (t0 + t1) / 2
            B.linear_all()
            sc = B.sc
            sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 2
            sc.cycles.use_denoising = False; sc.cycles.max_bounces = 1
            sc.render.resolution_x, sc.render.resolution_y = 270, 480
            try:
                sc.view_settings.view_transform = "Standard"
            except Exception:
                pass
            sc.frame_set(F(mid))
            sc.render.filepath = str(Path(a.out) / f"{s}.png")
            bpy.ops.render.render(write_still=True)
            print("preview", s, flush=True)
        else:
            B.render(a.out, t0, t1, samples=a.samples)
            print("done", s, flush=True)


if __name__ == "__main__":
    main()
