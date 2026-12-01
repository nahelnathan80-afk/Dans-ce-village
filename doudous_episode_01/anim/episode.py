"""Épisode 1 « Dans mon village, les doudous se réveillent à minuit » — version animée style jeu en blocs.

  /home/user/bvenv/bin/python doudous_episode_01/anim/episode.py --shots d01,d02 --out /home/user/frames_doudous
  --preview : 1 image par plan, petite résolution (contrôle de cadrage)
"""
import argparse, math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "blocky"))
import bpy  # noqa: E402
import lib as B  # noqa: E402
import plush as P  # noqa: E402
from lib import F, rot, loc, cam_key, Vector as V  # noqa: E402

END = 107.5
STARTS = [("d01", 0.0), ("d02", 1.8), ("d03", 5.0), ("d04", 8.95), ("d05", 11.45), ("d06", 12.7), ("d07", 15.25),
          ("d08", 17.05), ("d09", 20.95), ("d10", 23.35), ("d11", 26.2), ("d12", 29.7), ("d13", 32.35), ("d14", 36.85),
          ("d15", 39.2), ("d16", 41.85), ("d17", 45.3), ("d18", 47.75), ("d19", 50.05), ("d20", 52.6), ("d21", 53.9),
          ("d22", 55.65), ("d23", 57.65), ("d24", 59.4), ("d25", 60.7), ("d26", 62.2), ("d27", 65.7), ("d28", 68.15),
          ("d29", 72.05), ("d30", 73.4), ("d31", 75.0), ("d32", 77.75), ("d33", 79.75), ("d34", 80.9), ("d35", 83.1),
          ("d36", 84.9), ("d37", 88.5), ("d38", 89.85), ("d39", 92.55), ("d40", 93.85), ("d41", 96.3), ("d42", 101.3)]
RANGE = {s: (t, STARTS[i + 1][1] if i + 1 < len(STARTS) else END) for i, (s, t) in enumerate(STARTS)}

O = V((0, 0, 0))
BED = V((1.6, 1.4, 0))
JHEAD = V((1.6, 2.38, 1.0))         # tête de Jules couché
POM_BED = V((0.95, 2.25, 0.77))     # Pompon assis à côté de l'oreiller
WIN = V((1.6, 3.0, 2.5))            # centre de la fenêtre
PJ = (150, 185, 235)                # pyjama bleu clair
FWD = -1                            # signe d'une rotation de bras vers l'avant (vérifié en preview)
BUSH_Y = -12.0
JHIDE = V((0.7, -13.3, -0.75))      # Jules accroupi derrière les buissons
BEAR = V((0, 2.6, 0))
BEAR_S = 6.0


def jules(pos, name="jules"):
    k = B.kid(name, pos, face="jules", sweater=PJ, pants=PJ, scarf=None, hair=(110, 65, 35), hair_style="curly",
              pendant=False, shoes=(238, 196, 160))
    B.box(name + "_collar", (0.96, 0.56, 0.07), V(pos) + V((0, 0, 1.83)), B.mat("piping", (250, 250, 250)), k.waist, bev=0)
    return k


def lying_jules():
    j = jules(tuple(BED + V((0, -1.35, 1.0))))
    j.root.rotation_euler = (math.radians(-90), 0, 0)
    B.box("quilt_over", (1.74, 1.85, 0.6), BED + V((0, -0.42, 1.0)), B.mat("bl_jbed", (90, 120, 200)), bev=0.06)
    B.box("quilt_over_p", (1.76, 0.5, 0.02), BED + V((0, -0.2, 1.31)), B.mat("quilt2", (240, 200, 90)), bev=0)
    return j


def pompon(pos=POM_BED, yaw=0.0, states=None):
    return P.plush("pompon", tuple(pos), "pompon", s=0.6, yaw=yaw, states=states)


def arm(c, side, t, ang, side_ang=0.0):
    rot(c.arms[side], t, (FWD * ang, 0, side_ang))


def night_room(t0, t1, **kw):
    r = P.jules_room(O, t0=t0, t1=t1, **kw)
    return r


def great_bear(face_states=("neutral", "talk", "glint")):
    b = P.plush("bear", tuple(BEAR), "bear", s=BEAR_S, bear=True, states=list(face_states))
    return b


def clearing(t0, t1, talkers=(), skip_front=False, pompon_in=True, bear=True):
    sk = P.forest(path=(-3, 3))
    P.forest_night()
    wl = P.well((0, 0, 0))
    ring = P.plush_ring(skip_front=skip_front, talkers=talkers, pompon=pompon_in)
    P.bushes(BUSH_Y, -9, 9, gap=(0.0, 1.4))
    B.point(tuple(BEAR + V((0.5, -7, 7.5))), 900, color=(0.7, 0.8, 1.0), size=2.0)
    b = great_bear() if bear else None
    return sk, wl, ring, b


def finalize(*chars, t0, t1, blinks=False):
    for c in chars:
        if c is not None:
            c.finalize_faces(t0, t1, blinks=blinks)


# ------------------------------------------------------------------ plans
def d01(t0, t1):
    # gros plan sur Pompon dans le noir : seul le bouton accroche un reflet de lune
    r = night_room(t0, t1, lamp=False)
    r["fill"].data.energy = 4
    B.point(tuple(POM_BED + V((0.9, -0.6, 1.2))), 12, color=(0.6, 0.7, 1.0), size=0.2)
    p = pompon()
    hc = POM_BED + V((0, 0, 0.98 * 0.6))
    p.face(t0, "neutral"); p.face(t0 + 1.0, "glint")
    finalize(p, t0=t0, t1=t1)
    c = B.camera("cam", 60)
    cam_key(c, t0, tuple(hc + V((0.2, -1.3, 0.05))), tuple(hc + V((0.05, 0, 0))), 50)
    cam_key(c, t1, tuple(hc + V((0.18, -0.8, 0.03))), tuple(hc + V((0.1, 0, 0))), 60)


def d02(t0, t1):
    r = night_room(t0, t1, lamp=False)
    j = lying_jules(); j.face(t0, "sleep")
    p = pompon()
    # à « minuit » : la tête de Pompon pivote vers nous, reflet sur le bouton
    rot(p.neck, t0, (0, 0, 0)); rot(p.neck, 3.15, (0, 0, 0)); rot(p.neck, 3.5, (0, 0, -22))
    p.face(t0, "neutral"); p.face(3.3, "glint")
    finalize(j, p, t0=t0, t1=t1)
    c = B.camera("cam", 32)
    cam_key(c, t0, (0.45, 0.6, 1.95), (1.05, 2.5, 1.45), 30)
    cam_key(c, t1, (0.55, 1.0, 1.85), (1.05, 2.5, 1.45), 32)


def d03(t0, t1):
    # de loin, entre les arbres : des silhouettes de doudous en cercle, une lueur
    clearing(t0, t1, bear=True, pompon_in=True)
    c = B.camera("cam", 40)
    cam_key(c, t0, (0.6, -30, 2.2), (0, 0, 2.2), 38)
    cam_key(c, t1, (0.5, -25, 2.3), (0, 0, 2.2), 40)


def dusk_world():
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(72), 0, math.radians(200)))
    s = bpy.context.object; s.data.energy = 3.2; s.data.color = (1.0, 0.62, 0.38); s.data.angle = math.radians(5)
    w = bpy.data.worlds.new("w"); B.sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*B.srgb(190, 130, 140), 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.7
    B.sky(radius=160, stars=60, moon=False, dead_star=False, colors=((250, 160, 100), (190, 110, 150), (70, 60, 140)))


def d04(t0, t1):
    P.clairmoulin(t0, t1, dusk=True)
    dusk_world()
    c = B.camera("cam", 26)
    cam_key(c, t0, (-12, -40, 20), (2, 10, 2), 26)
    cam_key(c, t1, (-9, -34, 17), (2, 10, 2), 27)


def d05(t0, t1):
    # Indice 1 : un petit chat blanc tout seul sur le rebord d'une fenêtre éteinte
    P.clairmoulin(t0, t1, dusk=True, clue=True)
    dusk_world()
    tgt = V((-8.0, 6, 3.6))
    c = B.camera("cam", 30)
    cam_key(c, t0, tuple(tgt + V((1.5, -9.0, -1.4))), tuple(tgt), 30)
    cam_key(c, t1, tuple(tgt + V((1.2, -7.8, -1.2))), tuple(tgt), 31)


def d06(t0, t1):
    # chaque enfant reçoit un doudou le jour de sa naissance
    B.room("cot", O, w=8, d=6, h=4.2, wall=(225, 190, 150), floor=(150, 100, 60))
    B.night_light(world=0.5, sun_energy=0.4, warm=True)
    B.point((0, -1.5, 3.4), 160)
    B.point((-2.5, 1.5, 2.5), 60)
    m = B.adult("mom", (-0.9, 0.7, 0), face="mother", dress=(230, 220, 200), hair=(110, 70, 40), hair_style="bun")
    for sx in (-1, 1):
        arm(m, sx, t0, 65, -15 * sx)
    bb = B.baby("baby", (-0.9, -0.15, 2.0))
    g = B.adult("gran", (1.3, 0.5, 0), face="keeper", dress=(120, 80, 120), hair=(210, 210, 215), hair_style="bun")
    g.root.rotation_euler = (0, 0, math.radians(-55))
    gift = P.plush("gift", (0.5, -0.4, 1.55), "bunny_white", s=0.34, yaw=math.radians(-90), states=["neutral"])
    loc(gift.root, t0, (0.55, -0.35, 1.6)); loc(gift.root, t0 + 1.4, (-0.45, -0.32, 1.85))
    arm(g, -1, t0, 40); arm(g, -1, t0 + 1.4, 60); arm(g, 1, t0, 30)
    m.face(t0, "smile"); g.face(t0, "smile"); bb.face(t0, "neutral"); bb.face(t0 + 1.6, "smile")
    finalize(m, g, bb, t0=t0, t1=t1, blinks=True)
    c = B.camera("cam", 34)
    cam_key(c, t0, (0.3, -5.2, 2.8), (-0.2, 0.2, 2.3), 34)
    cam_key(c, t1, (0.2, -4.4, 2.7), (-0.3, 0.2, 2.2), 36)


def d07(t0, t1):
    # « Le mien, c'est Pompon. » : Jules assis sur son lit, au crépuscule, lève Pompon devant lui
    r = night_room(t0, t1, dusk=True)
    j = jules(tuple(BED + V((0, -0.3, 0.3))))
    for sx in (-1, 1):
        rot(j.legs[sx], t0, (FWD * 90, 0, 0))
    j.root.location = BED + V((0, -0.3, 0.12))
    p = pompon(BED + V((0, -1.05, 1.5)))
    for sx in (-1, 1):
        arm(j, sx, t0, 55, -12 * sx); arm(j, sx, t0 + 0.9, 80, -12 * sx)
    loc(p.root, t0, BED + V((0, -0.95, 1.35))); loc(p.root, t0 + 0.9, BED + V((0, -1.15, 1.75)))
    j.face(t0, "smile")
    finalize(j, t0=t0, t1=t1, blinks=True); finalize(p, t0=t0, t1=t1)
    c = B.camera("cam", 32)
    cam_key(c, t0, (0.4, -3.2, 2.5), (1.5, 1.0, 2.0), 30)
    cam_key(c, t1, (0.6, -2.6, 2.4), (1.5, 1.0, 2.1), 32)


def d08(t0, t1):
    # gros plan sur le visage de Pompon, on pousse vers le bouton (œil gauche)
    r = night_room(t0, t1, dusk=True)
    pos = V((-0.6, 0.0, 0.0))
    B.box("table", (1.4, 1.2, 0.9), pos + V((0, 0, 0.45)), B.mat("trim", (120, 80, 50)))
    p = pompon(pos + V((0, 0, 0.9)))
    hc = pos + V((0, 0, 0.9 + 0.98 * 0.6))
    rot(p.neck, t0, (0, 0, 0)); rot(p.neck, t1, (0, 0, 6))
    finalize(p, t0=t0, t1=t1)
    btn = hc + V((0.08, -0.17, 0.05))
    c = B.camera("cam", 45)
    cam_key(c, t0, tuple(hc + V((0.05, -1.6, 0.15))), tuple(hc + V((0, 0, 0.12))), 45)
    cam_key(c, 18.6, tuple(hc + V((0.05, -1.25, 0.12))), tuple(hc + V((0.02, 0, 0.1))), 45)
    cam_key(c, t1, tuple(btn + V((0.02, -0.55, 0.02))), tuple(btn), 55)


def d09(t0, t1):
    # la nuit, les fenêtres éclairées par les veilleuses
    P.clairmoulin(t0, t1, dusk=False)
    B.night_light(world=0.6, sun_energy=1.2)
    B.sky(radius=160, stars=500, moon=True, dead_star=False)
    c = B.camera("cam", 30)
    cam_key(c, t0, (0, -27, 12), (0, 8, 3), 30)
    cam_key(c, t1, (0, -23, 11), (0, 8, 3), 31)


def d10(t0, t1):
    # une fille dort avec son nounours… qui garde les yeux ouverts vers la fenêtre
    r = night_room(t0, t1, lamp=True)
    g = B.kid("girl", tuple(BED + V((0, -1.35, 1.0))), face="girl", sweater=(240, 170, 190), pants=(240, 170, 190),
              scarf=None, hair=(150, 90, 40), hair_style="pigtails", pendant=False)
    g.root.rotation_euler = (math.radians(-90), 0, 0)
    B.box("quilt_over", (1.74, 1.85, 0.6), BED + V((0, -0.42, 1.0)), B.mat("bl_g", (200, 110, 150)), bev=0.06)
    t = P.plush("teddy", tuple(BED + V((-0.62, 0.75, 1.3))), "teddy", s=0.55, states=["neutral", "glint"])
    t.root.rotation_euler = (math.radians(-60), 0, math.radians(15))
    rot(t.neck, t0, (0, 0, 0)); rot(t.neck, t0 + 1.0, (0, 0, 0)); rot(t.neck, t0 + 1.8, (25, 0, -20))
    t.face(t0, "neutral"); t.face(t0 + 1.8, "glint")
    g.face(t0, "sleep")
    finalize(g, t, t0=t0, t1=t1)
    c = B.camera("cam", 32)
    cam_key(c, t0, (0.9, 0.3, 3.5), (1.3, 2.1, 1.0), 30)
    cam_key(c, t1, (1.0, 0.6, 3.4), (1.3, 2.1, 1.0), 32)


def parents(t0):
    hall = V((-4.6, -1.7, 0))
    B.box("hall_glow", (0.1, 2.2, 3.0), hall + V((-0.6, 0, 1.5)), B.mat("winglow", (255, 200, 120), emit=(255, 180, 90), strength=3, sample=False), bev=0)
    B.point(tuple(hall + V((0, 0, 2.4))), 260, color=(1, 0.72, 0.45), size=0.6)
    m = B.adult("mom", (-2.7, -2.25, 0), face="mother", dress=(230, 220, 200), hair=(110, 70, 40), hair_style="bun")
    f = B.adult("dad", (-2.7, -1.15, 0), face="father", dress=(90, 110, 150), hair=(80, 55, 35), hair_style="none")
    for c_ in (m, f):
        c_.root.rotation_euler = (0, 0, P.face_yaw(c_.root.location, JHEAD))
    return m, f


def d11(t0, t1):
    r = night_room(t0, t1, lamp=True)
    j = lying_jules(); j.face(t0, "neutral")
    m, f = parents(t0)
    arm(f, -1, t0, 0); arm(f, -1, t0 + 0.8, 150, 10)
    f.face(t0, "neutral"); f.talk(t0 + 0.2, t1 - 0.2)
    m.face(t0, "smile")
    finalize(j, m, f, t0=t0, t1=t1, blinks=True)
    c = B.camera("cam", 28)
    cam_key(c, t0, (2.3, 1.5, 2.4), (-2.7, -1.7, 2.4), 28)
    cam_key(c, t1, (1.8, 1.1, 2.4), (-2.7, -1.7, 2.5), 30)


def d12(t0, t1):
    r = night_room(t0, t1, lamp=True)
    m, f = parents(t0)
    arm(f, -1, t0, 150, 10)
    f.face(t0, "worried"); f.talk(t0 + 0.1, 31.7, base="worried")
    finalize(m, f, t0=t0, t1=t1, blinks=True)
    hc = f.root.location + V((0, 0, 2.95))
    d = (JHEAD - f.root.location); d.z = 0; d.normalize()
    side = V((-d.y, d.x, 0))
    c = B.camera("cam", 28)
    cam_key(c, t0, tuple(hc + d * 3.4 + side * 0.6 + V((0, 0, -0.2))), tuple(hc + V((0, 0, 0.3))), 28)
    cam_key(c, t1, tuple(hc + d * 2.9 + side * 0.5 + V((0, 0, -0.2))), tuple(hc + V((0, 0, 0.3))), 30)


def d13(t0, t1):
    # personne ne sait pourquoi : les fenêtres s'éteignent une à une
    wm, lights = [], []
    P.clairmoulin(t0, t1, dusk=False, win_mats=wm, lights=lights)
    B.night_light(world=0.55, sun_energy=1.0)
    B.sky(radius=160, stars=500, moon=True, dead_star=False)
    import random
    random.seed(5)
    order = list(range(len(wm))); random.shuffle(order)
    for n, k in enumerate(order):
        s = wm[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        te = t0 + 0.5 + 3.6 * n / len(order)
        s.default_value = 4; s.keyframe_insert("default_value", frame=F(te))
        s.default_value = 0; s.keyframe_insert("default_value", frame=F(te + 0.12))
    for n, l in enumerate(lights):
        te = t0 + 2.5 + 0.35 * n
        l.data.energy = 70; l.data.keyframe_insert("energy", frame=F(te))
        l.data.energy = 0; l.data.keyframe_insert("energy", frame=F(te + 0.2))
    c = B.camera("cam", 28)
    cam_key(c, t0, (-3.5, -9, 3.2), (-3, 6, 4), 26)
    cam_key(c, t1, (-3.0, -7, 3.0), (-3, 6, 4), 27)


def d14(t0, t1):
    # « Moi, j'ai voulu savoir. » : Jules, yeux grands ouverts dans le noir
    r = night_room(t0, t1, lamp=True)
    j = lying_jules(); j.face(t0, "up")
    p = pompon()
    rot(j.neck, t0, (0, 0, 0)); rot(j.neck, t0 + 1.2, (0, 0, -10))
    finalize(j, t0=t0, t1=t1, blinks=True); finalize(p, t0=t0, t1=t1)
    c = B.camera("cam", 45)
    cam_key(c, t0, tuple(JHEAD + V((0.1, -1.5, 2.3))), tuple(JHEAD + V((0, 0, 0.3))), 40)
    cam_key(c, t1, tuple(JHEAD + V((0.08, -1.25, 2.0))), tuple(JHEAD + V((0, 0, 0.3))), 42)


def d15(t0, t1):
    r = night_room(t0, t1, lamp=True)
    j = lying_jules(); j.face(t0, "neutral"); j.face(t0 + 1.4, "sleep")
    p = pompon()
    finalize(j, p, t0=t0, t1=t1)
    c = B.camera("cam", 24)
    cam_key(c, t0, (-1.6, -1.6, 3.2), (1.3, 1.8, 1.2), 26)
    cam_key(c, t1, (-1.2, -1.1, 3.0), (1.3, 1.8, 1.2), 26)


def d16(t0, t1):
    # yeux presque fermés, Pompon contre lui
    r = night_room(t0, t1, lamp=True)
    j = lying_jules(); j.face(t0, "peek")
    p = pompon(JHEAD + V((-0.62, -0.1, -0.23)))
    p.root.rotation_euler = (0, 0, math.radians(-30))
    rot(j.neck, t0, (0, 0, 0)); rot(j.neck, t1, (0, 0, 0))
    finalize(j, p, t0=t0, t1=t1)
    c = B.camera("cam", 40)
    cam_key(c, t0, tuple(JHEAD + V((-0.3, -1.3, 2.3))), tuple(JHEAD + V((-0.3, 0, 0.3))), 34)
    cam_key(c, t1, tuple(JHEAD + V((-0.3, -1.1, 2.05))), tuple(JHEAD + V((-0.3, 0, 0.3))), 36)


CLOCK = V((-0.6, 2.88, 3.0))


def clock_shot(t0, t1, midnight):
    r = night_room(t0, t1, lamp=True)
    h = r["clock"]
    if not midnight:
        rot(h["hour"], t0, (0, -0.6, 0)); rot(h["min"], t0, (0, -6, 0))
        rot(h["hour"], t1, (0, -0.5, 0)); rot(h["min"], t1, (0, -6, 0))
        for k in range(11):
            tk = t0 + 0.05 + k * 0.235
            a = 300 + 6 * k
            rot(h["sec"], tk, (0, a, 0)); rot(h["sec"], tk + 0.2, (0, a, 0))
        c = B.camera("cam", 50)
        cam_key(c, t0, tuple(CLOCK + V((0.25, -2.6, -0.3))), tuple(CLOCK), 50)
        cam_key(c, t1, tuple(CLOCK + V((0.2, -2.0, -0.25))), tuple(CLOCK), 52)
    else:
        rot(h["hour"], t0, (0, -0.5, 0)); rot(h["min"], t0, (0, -6, 0)); rot(h["sec"], t0, (0, 360, 0))
        rot(h["hour"], t0 + 0.12, (0, 0, 0)); rot(h["min"], t0 + 0.08, (0, 2, 0)); rot(h["min"], t0 + 0.2, (0, 0, 0))
        rot(h["sec"], t0 + 0.6, (0, 360, 0)); rot(h["sec"], t0 + 0.62, (0, 366, 0))
        rot(h["sec"], t0 + 1.6, (0, 366, 0)); rot(h["sec"], t0 + 1.62, (0, 372, 0))
        # la veilleuse s'éteint : seule reste la lumière froide de la lune
        l = r["lamp"]; l.data.keyframe_insert("energy", frame=F(t0 + 0.1))
        l.data.energy = 0; l.data.keyframe_insert("energy", frame=F(t0 + 0.3))
        s = r["lampm"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        s.keyframe_insert("default_value", frame=F(t0 + 0.1))
        s.default_value = 0; s.keyframe_insert("default_value", frame=F(t0 + 0.3))
        c = B.camera("cam", 55)
        cam_key(c, t0, tuple(CLOCK + V((0.0, -1.8, -0.1))), tuple(CLOCK), 55)
        cam_key(c, t1, tuple(CLOCK + V((0.0, -1.45, -0.08))), tuple(CLOCK), 58)


def d17(t0, t1):
    clock_shot(t0, t1, False)


def d18(t0, t1):
    clock_shot(t0, t1, True)


def d19(t0, t1):
    # Pompon a bougé. Doucement.
    r = night_room(t0, t1, lamp=False)
    j = lying_jules(); j.face(t0, "peek")
    p = pompon()
    hc = POM_BED + V((0, 0, 0.6))
    arm(p, 1, t0, 0); arm(p, 1, t0 + 0.4, 0); arm(p, 1, t0 + 0.9, 70); arm(p, 1, t0 + 1.4, 40)
    rot(p.neck, t0, (0, 0, 0)); rot(p.neck, 51.4, (0, 0, 0)); rot(p.neck, 52.2, (0, 0, 35))
    finalize(j, p, t0=t0, t1=t1)
    c = B.camera("cam", 45)
    cam_key(c, t0, tuple(hc + V((-0.3, -1.6, 0.15))), tuple(hc), 45)
    cam_key(c, t1, tuple(hc + V((-0.25, -1.25, 0.12))), tuple(hc), 48)


def d20(t0, t1):
    # il s'est levé… silhouette devant la fenêtre
    r = night_room(t0, t1, lamp=False)
    j = lying_jules(); j.face(t0, "peek")
    p = pompon()
    top = V((1.3, 2.8, 1.42))  # debout sur la tête de lit, devant la fenêtre
    loc(p.root, t0, POM_BED); loc(p.root, t0 + 0.35, POM_BED + V((0.1, 0.2, 0.75))); loc(p.root, t0 + 0.6, top)
    rot(p.root, t0, (0, 0, 0)); rot(p.root, t1, (0, 0, 0))
    rot(p.neck, t0 + 0.7, (-0, 0, 0)); rot(p.neck, t1, (0, 0, -20))
    finalize(j, p, t0=t0, t1=t1)
    c = B.camera("cam", 30)
    cam_key(c, t0, (1.1, 0.7, 1.55), (1.3, 2.8, 2.2), 30)
    cam_key(c, t1, (1.15, 0.95, 1.5), (1.3, 2.8, 2.2), 30)


def d21(t0, t1):
    # il a regardé si je dormais : Pompon penché au-dessus du visage de Jules
    r = night_room(t0, t1, lamp=False)
    j = lying_jules(); j.face(t0, "peek")
    B.point(tuple(JHEAD + V((0.2, -0.9, 1.6))), 18, color=(0.6, 0.7, 1.0), size=0.3)
    pp = JHEAD + V((-0.6, 0.0, -0.23))
    p = pompon(pp, yaw=P.face_yaw(pp, JHEAD))
    rot(p.waist, t0, (0, 0, 0)); rot(p.waist, t0 + 0.5, (-0, 0, 0)); rot(p.waist, t0 + 1.0, (-38, 0, 0))
    rot(p.neck, t0 + 0.5, (-0, 0, 0)); rot(p.neck, t0 + 1.1, (-20, 0, 0))
    p.face(t0, "neutral"); p.face(t0 + 1.0, "glint")
    finalize(j, p, t0=t0, t1=t1)
    c = B.camera("cam", 34)
    cam_key(c, t0, tuple(JHEAD + V((0.35, -1.5, 1.3))), tuple(JHEAD + V((-0.35, 0, 0.45))), 34)
    cam_key(c, t1, tuple(JHEAD + V((0.3, -1.25, 1.15))), tuple(JHEAD + V((-0.35, 0, 0.45))), 36)


def d22(t0, t1):
    # … et il a sauté par la fenêtre (traces de pattes sur le rebord : indice 2)
    r = night_room(t0, t1, lamp=False, open_win=True, curtain_wind=True)
    j = lying_jules(); j.face(t0, "peek")
    p = pompon()
    sill = V((1.4, 2.88, 1.83))
    top = V((1.3, 2.8, 1.42))
    pts = [(t0, top), (t0 + 0.25, top + V((0.05, 0.05, 0.5))), (t0 + 0.5, sill),
           (t0 + 0.9, sill), (t0 + 1.15, sill + V((0.05, 0.6, 0.6))), (t0 + 1.6, sill + V((0.1, 1.6, -1.6)))]
    for t, pp in pts:
        loc(p.root, t, pp)
    rot(p.root, t0, (0, 0, 180)); rot(p.root, t1, (0, 0, 180))
    finalize(j, p, t0=t0, t1=t1)
    c = B.camera("cam", 28)
    cam_key(c, t0, (0.9, -0.2, 1.6), (1.5, 2.9, 1.9), 28)
    cam_key(c, t1, (1.05, 0.3, 1.6), (1.5, 2.9, 1.9), 30)


def d23(t0, t1):
    # pieds nus sur la mousse froide
    P.forest(center=(0, 30, 0), r0=2, r1=60, path=(-3, 3))
    P.forest_night()
    j = jules((0, -3, 0))
    j.walk(t0, t1, (0, -3, 0), (0, 0.8, 0), step=0.45, amp=26)
    j.root.rotation_euler = (0, 0, math.radians(180))
    j.root.keyframe_insert("rotation_euler", frame=F(t0)); j.root.keyframe_insert("rotation_euler", frame=F(t1))
    for k in range(10):
        B.box(f"root{k}", (0.25, 1.6, 0.18), (-1.2 + 0.3 * k, -1.2 + (k % 3) * 0.7, 0.05), B.mat("trunk", (60, 45, 40)), rot=(0, 0, 0.6 * k))
    j.face(t0, "worried")
    finalize(j, t0=t0, t1=t1, blinks=True)
    c = B.camera("cam", 28)
    cam_key(c, t0, (2.7, -1.6, 0.6), (0, -3.0, 0.35), 30)
    cam_key(c, t1, (2.7, 2.2, 0.6), (0, 0.8, 0.35), 30)


def d24(t0, t1):
    # dans la forêt : Jules minuscule entre les grands arbres, une petite forme grise loin devant
    P.forest(center=(0, 30, 0), r0=2.5, r1=70, n=240, path=(-2.5, 2.5))
    P.forest_night(world=0.35)
    j = jules((0, 10, 0))
    j.walk(t0, t1, (0, 10, 0), (0.3, 14.5, 0), step=0.5, amp=24)
    j.face(t0, "worried")
    p = pompon((0, 22, 0))
    loc(p.root, t0, (0.2, 22, 0)); loc(p.root, t1, (0.5, 26, 0))
    for k in range(int((t1 - t0) / 0.3)):
        loc(p.waist, t0 + k * 0.3, p.waist.location + V((0, 0, 0.25 if k % 2 else 0)))
    p.root.rotation_euler = (0, 0, math.radians(180))
    finalize(j, p, t0=t0, t1=t1)
    c = B.camera("cam", 28)
    cam_key(c, t0, (2.5, 2, 7), (0, 18, 1.5), 26)
    cam_key(c, t1, (2.5, 5, 6.5), (0, 20, 1.5), 26)


def d25(t0, t1):
    # Et là… : par-dessus l'épaule de Jules caché derrière les buissons, une lueur au loin
    clearing(t0, t1, bear=True)
    j = jules(tuple(JHIDE)); j.root.rotation_euler = (0, 0, math.radians(180))
    rot(j.neck, t0, (0, 0, 0)); rot(j.neck, t1, (-8, 0, 0))
    finalize(j, t0=t0, t1=t1, blinks=True)
    hc = JHIDE + V((0, 0, 2.33))
    c = B.camera("cam", 32)
    cam_key(c, t0, tuple(hc + V((-1.0, -2.0, 0.6))), (0.0, 0, 1.4), 30)
    cam_key(c, t1, tuple(hc + V((-0.8, -1.4, 0.5))), (0.0, 0, 1.4), 32)


def d26(t0, t1):
    # des centaines de doudous en cercle autour du vieux puits (vue haute)
    clearing(t0, t1)
    c = B.camera("cam", 24)
    cam_key(c, t0, (0, -16, 9), (0, 0, 0.5), 24)
    cam_key(c, t1, (3, -13, 15), (0, 0, 0.5), 22)


def d27(t0, t1):
    # en cercle, autour du vieux puits : caméra basse le long du cercle
    _, _, ring, b = clearing(t0, t1)
    c = B.camera("cam", 22)
    cam_key(c, t0, (4.3, -2.6, 0.55), (-2.0, 4.5, 0.9), 22)
    cam_key(c, t1, (4.6, -1.6, 0.55), (-2.8, 4.0, 0.9), 22)


def d28(t0, t1):
    # au milieu, un ours immense, tout recousu : on monte des petits doudous jusqu'à sa tête
    _, _, ring, b = clearing(t0, t1)
    b.face(t0, "neutral")
    finalize(b, t0=t0, t1=t1)
    hc = BEAR + V((0, 0, 0.98 * BEAR_S))
    c = B.camera("cam", 26)
    cam_key(c, t0, (1.5, -5.0, 1.0), tuple(BEAR + V((0, 0, 1.0))), 26)
    cam_key(c, 70.3, (1.5, -5.6, 1.4), tuple(BEAR + V((0, 0, 3.5))), 24)
    cam_key(c, t1, (1.2, -6.2, 1.6), tuple(hc + V((0, 0, -0.5))), 22)


def d29(t0, t1):
    _, _, ring, b = clearing(t0, t1)
    b.face(t0, "neutral"); b.face(t0 + 0.4, "glint")
    finalize(b, t0=t0, t1=t1)
    hc = BEAR + V((0, 0, 0.98 * BEAR_S))
    c = B.camera("cam", 40)
    cam_key(c, t0, tuple(hc + V((0.4, -6.0, -0.8))), tuple(hc + V((0, 0, -0.3))), 40)
    cam_key(c, t1, tuple(hc + V((0.3, -5.0, -0.6))), tuple(hc + V((0, 0, -0.2))), 42)


def d30(t0, t1):
    # le carnet : prénoms des enfants, « Élise » barré en rouge juste au-dessus de « Jules » (indice 3)
    P.forest_night(world=0.5, sun=2.0)
    B.sky(radius=60, stars=200, moon=False, dead_star=False, colors=((60, 55, 120), (30, 40, 100), (10, 14, 50)))
    base, hinge = P.notebook((0, 0, 1.0), rotx=40, open_keys=[(t0, 178), (t0 + 0.7, 0)], scale=1.0)
    fur = B.img_mat("fur_bear", B.TEX / "fur_bear.png")
    for sx in (-1, 1):
        B.box(f"paw{sx}", (0.55, 0.8, 0.5), (0.95 * sx, 0.05, 0.85), fur)
    B.point((0.3, -1.4, 2.2), 70, color=(0.75, 0.85, 1.0))
    B.point((0, 0.4, 0.2), 20, color=(0.55, 0.85, 1.0))
    c = B.camera("cam", 45)
    cam_key(c, t0, (0.5, -1.5, 2.3), (0.35, 0.05, 0.95), 45)
    cam_key(c, t1, (0.45, -1.25, 2.1), (0.38, 0.05, 0.95), 50)


def bear_reading(b, t0, t1, look_down=-12):
    base, hinge = P.notebook(BEAR + V((0, -0.42 * BEAR_S, 0.6 * BEAR_S)), rotx=55, scale=1.3)
    for sx in (-1, 1):
        arm(b, sx, t0, 60, -18 * sx)
    rot(b.neck, t0, (look_down, 0, 0))
    return base, hinge


def d31(t0, t1):
    # il appelait les prénoms, un par un
    _, _, ring, b = clearing(t0, t1)
    bear_reading(b, t0, t1)
    b.face(t0, "neutral")
    for k in range(3):
        b.talk(t0 + 0.2 + k * 0.9, t0 + 0.75 + k * 0.9)
    rot(b.neck, t0, (-12, 0, 0)); rot(b.neck, t1, (-12, 0, 14))
    finalize(b, t0=t0, t1=t1)
    c = B.camera("cam", 26)
    cam_key(c, t0, (-6.5, -7.5, 3.0), tuple(BEAR + V((0, 0, 4.2))), 26)
    cam_key(c, t1, (-5.0, -8.0, 3.2), tuple(BEAR + V((0, 0, 4.4))), 27)


def d32(t0, t1):
    # et chaque doudou répondait : un canard lève l'aile
    _, _, ring, b = clearing(t0, t1, talkers=("p0_3",))
    d = ring["p0_3"]
    arm(d, 1, t0, 0); arm(d, 1, t0 + 0.6, 0); arm(d, 1, t0 + 1.0, 160)
    d.face(t0, "neutral"); d.face(t0 + 1.0, "talk"); d.face(t0 + 1.3, "neutral")
    finalize(d, t0=t0, t1=t1)
    pos = d.root.location
    c = B.camera("cam", 34)
    cam_key(c, t0, tuple(pos + (V((0, 0, 0)) - pos).normalized() * 2.6 + V((0.5, 0, 0.6))), tuple(pos + V((0, 0, 0.55))), 34)
    cam_key(c, t1, tuple(pos + (V((0, 0, 0)) - pos).normalized() * 2.2 + V((0.45, 0, 0.55))), tuple(pos + V((0, 0, 0.55))), 36)


def d33(t0, t1):
    # « Il dort. » : un éléphant puis un nounours lèvent la patte
    tk = ("p0_5", "p0_6", "p0_7")
    _, _, ring, b = clearing(t0, t1, talkers=tk)
    for n, nm in enumerate(tk):
        d = ring[nm]; tt = t0 + 0.1 + n * 0.3
        arm(d, 1, t0, 0); arm(d, 1, tt, 0); arm(d, 1, tt + 0.25, 160)
        d.face(t0, "neutral"); d.face(tt + 0.2, "talk"); d.face(tt + 0.5, "neutral")
        finalize(d, t0=t0, t1=t1)
    mid = (ring["p0_5"].root.location + ring["p0_7"].root.location) / 2
    c = B.camera("cam", 30)
    cam_key(c, t0, tuple(mid * 0.45 + V((0, 0, 1.3))), tuple(mid + V((0, 0, 0.5))), 30)
    cam_key(c, t1, tuple(mid * 0.5 + V((0, 0, 1.25))), tuple(mid + V((0, 0, 0.5))), 30)


def d34(t0, t1):
    # quand il est arrivé à mon prénom : le Grand Ours lève les yeux du carnet vers un point du cercle
    _, _, ring, b = clearing(t0, t1)
    bear_reading(b, t0, t1)
    rot(b.neck, t0, (-12, 0, 0)); rot(b.neck, t0 + 1.2, (-22, 0, 0))
    b.face(t0, "neutral"); b.talk(t0 + 0.1, t0 + 0.9); b.face(t0 + 1.2, "glint")
    finalize(b, t0=t0, t1=t1)
    c = B.camera("cam", 24)
    cam_key(c, t0, (2.0, -4.2, 0.9), tuple(BEAR + V((0, 0, 5.2))), 22)
    cam_key(c, t1, (1.6, -4.6, 0.8), tuple(BEAR + V((0, 0, 5.4))), 22)


def d35(t0, t1):
    # Pompon n'a rien dit : immobile, les autres pattes levées autour
    tk = tuple(f"p0_{k}" for k in (1, 2, 28, 29)) + tuple(f"p1_{k}" for k in (0, 1, 39))
    _, _, ring, b = clearing(t0, t1, talkers=tk)
    for nm in tk:
        if nm in ring:
            arm(ring[nm], 1, t0, 160); arm(ring[nm], -1, t0, 150)
            finalize(ring[nm], t0=t0, t1=t1)
    p = ring["pompon"]
    finalize(p, t0=t0, t1=t1)
    pp = p.root.location
    hc = pp + V((0, 0, 0.6))
    c = B.camera("cam", 40)
    cam_key(c, t0, tuple(hc + V((0.6, 2.6, 0.5))), tuple(hc), 40)
    cam_key(c, t1, tuple(hc + V((0.45, 2.1, 0.4))), tuple(hc), 44)


def d36(t0, t1):
    # le Grand Ours a refermé le carnet
    _, _, ring, b = clearing(t0, t1)
    base, hinge = bear_reading(b, t0, t1)
    rot(hinge, t0, (0, 0, 0)); rot(hinge, t0 + 0.4, (0, 0, 0)); rot(hinge, t0 + 1.1, (0, -178, 0))
    b.face(t0, "neutral")
    finalize(b, t0=t0, t1=t1)
    bp = base.location
    c = B.camera("cam", 34)
    cam_key(c, t0, tuple(bp + V((1.8, -6.0, 1.0))), tuple(bp + V((0, 0, 0.3))), 34)
    cam_key(c, t1, tuple(bp + V((1.5, -5.2, 1.2))), tuple(bp + V((0, 0, 0.6))), 32)


def d37(t0, t1):
    # « Il en manque un. »
    _, _, ring, b = clearing(t0, t1)
    for sx in (-1, 1):
        arm(b, sx, t0, 10)
    rot(b.neck, t0, (-10, 0, 0)); rot(b.neck, t1, (-14, 0, 0))
    b.face(t0, "glint"); b.talk(88.6, 89.3, base="glint")
    finalize(b, t0=t0, t1=t1)
    hc = BEAR + V((0, 0, 0.98 * BEAR_S))
    c = B.camera("cam", 45)
    cam_key(c, t0, tuple(hc + V((0.3, -9.0, -1.8))), tuple(hc + V((0, 0, -0.4))), 40)
    cam_key(c, t1, tuple(hc + V((0.25, -7.8, -1.6))), tuple(hc + V((0, 0, -0.4))), 42)


def d38(t0, t1):
    # tous les doudous se tournent vers les buissons, d'un coup
    _, _, ring, b = clearing(t0, t1)
    tgt = V((0.7, BUSH_Y, 1.0))
    tt = t0 + 0.55
    for nm, c_ in ring.items():
        pos = c_.root.location
        body = c_.root.rotation_euler.z
        want = P.face_yaw(pos, tgt)
        dz = math.degrees((want - body + math.pi) % (2 * math.pi) - math.pi)
        if nm == "pompon":
            rot(c_.root, t0, (0, 0, math.degrees(body))); rot(c_.root, tt, (0, 0, math.degrees(body))); rot(c_.root, tt + 0.35, (0, 0, math.degrees(want)))
        else:
            rot(c_.neck, t0, (0, 0, 0)); rot(c_.neck, tt, (0, 0, 0)); rot(c_.neck, tt + 0.25, (0, 0, dz))
    rot(b.neck, t0, (-10, 0, 0)); rot(b.neck, tt + 0.2, (-18, 0, 0))
    b.face(t0, "glint")
    finalize(b, t0=t0, t1=t1)
    c = B.camera("cam", 24)
    cam_key(c, t0, (0.7, BUSH_Y - 1.0, 1.6), (0, 0, 1.4), 26)
    cam_key(c, t1, (0.7, BUSH_Y - 0.5, 1.55), (0, 0, 1.4), 28)


def d39(t0, t1):
    # Vers moi : Jules accroupi dans les buissons, les mains sur la bouche
    _, _, ring, b = clearing(t0, t1, bear=False)
    j = jules(tuple(JHIDE)); j.root.rotation_euler = (0, 0, math.radians(180))
    for sx in (-1, 1):
        arm(j, sx, t0, 125, -28 * sx)
    j.face(t0, "shock")
    finalize(j, t0=t0, t1=t1, blinks=False)
    hc = JHIDE + V((0, 0, 2.33))
    c = B.camera("cam", 45)
    cam_key(c, t0, tuple(hc + V((0.3, 3.0, 0.1))), tuple(hc + V((0, 0, -0.15))), 45)
    cam_key(c, t1, tuple(hc + V((0.25, 2.4, 0.08))), tuple(hc + V((0, 0, -0.15))), 48)


def d40(t0, t1):
    # Et Pompon… a souri.
    _, _, ring, b = clearing(t0, t1)
    p = ring["pompon"]
    x, y = P.POMPON_RING
    p.root.rotation_euler = (0, 0, P.face_yaw((x, y), (0.7, BUSH_Y)))
    p.face(t0, "neutral"); p.face(94.95, "smile"); p.face(95.6, "glint"); p.face(95.75, "smile")
    finalize(p, t0=t0, t1=t1)
    hc = V((x, y, 0.6))
    d = (V((0.7, BUSH_Y, 0.6)) - hc).normalized()
    c = B.camera("cam", 50)
    cam_key(c, t0, tuple(hc + d * 2.0 + V((0, 0, 0.1))), tuple(hc + V((0, 0, 0.05))), 50)
    cam_key(c, t1, tuple(hc + d * 1.4 + V((0, 0, 0.08))), tuple(hc + V((0, 0, 0.05))), 55)


def d41(t0, t1):
    # le lendemain soir : Jules assis contre la tête de lit, Pompon l'air de rien sur l'oreiller à côté
    r = night_room(t0, t1, dusk=True)
    j = jules(tuple(BED + V((0.3, 0.75, 0.3))))
    for sx in (-1, 1):
        rot(j.legs[sx], t0, (FWD * 90, 0, 0))
    j.root.location = BED + V((0.3, 0.75, 0.12))
    p = pompon(BED + V((-0.45, 0.95, 0.97)))
    rot(j.neck, t0, (0, 0, 0)); rot(j.neck, t0 + 1.0, (0, 0, -38)); rot(j.neck, 99.0, (0, 0, -38)); rot(j.neck, 99.8, (0, 0, 0))
    j.face(t0, "worried")
    finalize(j, t0=t0, t1=t1, blinks=True); finalize(p, t0=t0, t1=t1)
    c = B.camera("cam", 30)
    cam_key(c, t0, (1.0, -1.8, 2.7), (1.4, 1.8, 1.8), 30)
    cam_key(c, t1, (1.1, -1.2, 2.6), (1.4, 1.8, 1.8), 32)


def d42(t0, t1):
    # Pompon sur l'oreiller, dans le noir, petit sourire, bouton qui brille (texte final par-dessus)
    r = night_room(t0, t1, lamp=False)
    p = pompon(BED + V((-0.2, 0.9, 0.97)))
    p.face(t0, "smile"); p.face(t0 + 1.5, "glint"); p.face(t0 + 1.65, "smile")
    finalize(p, t0=t0, t1=t1)
    hc = BED + V((-0.2, 0.9, 0.97 + 0.6))
    c = B.camera("cam", 40)
    cam_key(c, t0, tuple(hc + V((0.1, -2.4, 0.3))), tuple(hc + V((0, 0, 0.45))), 40)
    cam_key(c, t1, tuple(hc + V((0.08, -2.0, 0.25))), tuple(hc + V((0, 0, 0.45))), 42)


SHOTS = {s: globals()[s] for s, _ in STARTS}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", default="all")
    ap.add_argument("--out", default="/home/user/frames_doudous")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--at", type=float, default=None, help="preview : instant relatif (0..1) dans le plan")
    ap.add_argument("--samples", type=int, default=4)
    a = ap.parse_args(sys.argv[1:])
    ids = [s for s, _ in STARTS] if a.shots == "all" else a.shots.split(",")
    for s in ids:
        t0, t1 = RANGE[s]
        B.reset()
        SHOTS[s](t0, t1)
        if a.preview:
            mid = t0 + (t1 - t0) * (a.at if a.at is not None else 0.5)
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
