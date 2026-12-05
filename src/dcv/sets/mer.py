"""Décor « mer » : port au lever du soleil. Quai en pierre, jetée qui avance dans
la mer (vers +Y), rochers, petits bateaux qui tanguent, phare au bout, soleil bas
sur l'horizon et vagues animées. Ancres : mer, port, jetee, bout_jetee,
bout_jetee_g, bout_jetee_d, soleil, bateaux, phare, quai.
"""
import math
import random

from .. import props as P
from .. import scene as S
from . import World


def build(ctx):
    rng = random.Random(12)
    w = World("mer")
    # mer : grand plan d'eau + bandes de vagues animées
    S.box("mer", (220, 220, 0.1), (0, 112, -0.45), mat=S.material("#2a6f97", 0.15, emit=0.15), origin="bottom", bevel=0)
    vagues = []
    for k in range(26):
        y = 5.0 + k * 3.2 + rng.random()
        L = rng.choice((6, 9, 12))
        for j in range(5):
            x = -40 + j * 20 + rng.random() * 8
            o = S.box("vague", (L, 0.25, 0.06), (x, y, -0.36), mat=S.material("#8ecae6", 0.2, emit=0.4), origin="bottom", bevel=0.02)
            vagues.append((o, x, rng.random() * 6.28))
    # reflet du soleil sur l'eau
    for k in range(14):
        S.box("reflet", (1.2 + k * 0.5, 0.6, 0.05), (0, 20 + k * 6.5, -0.35), mat=S.material("#ffd6a5", 0.2, emit=2.5),
              origin="bottom", bevel=0)
    S.box("soleil", (9.0, 0.5, 9.0), (0, 170, 2.0), mat=S.material("#ffb703", 0.2, emit=6.0), origin="bottom", bevel=2.0)
    # quai et jetée
    S.box("quai", (60, 12, 0.6), (0, -2.0, -0.6), "#d8c3a5", origin="bottom", bevel=0.02)
    S.box("jetee", (2.6, 16, 0.6), (0, 11.0, -0.6), "#c9b28e", origin="bottom", bevel=0.02)
    for y in range(4, 19, 2):
        for sx in (-1, 1):
            S.box("bitte", (0.25, 0.25, 0.4), (sx * 1.15, y, 0), "#6c757d", origin="bottom", bevel=0.05)
    for k in range(16):
        S.box("rocher", (rng.uniform(0.8, 1.8), rng.uniform(0.8, 1.6), rng.uniform(0.5, 1.2)),
              (rng.choice((-1, 1)) * rng.uniform(1.6, 3.0), rng.uniform(4, 18), -0.5), "#7f7f7f", origin="bottom", bevel=0.15)
    # phare au bout de la jetée (à gauche)
    S.box("phare", (1.2, 1.2, 6.0), (-6.0, 22.0, -0.4), "#ffffff", origin="bottom", bevel=0.1)
    for z in (1.0, 3.0):
        S.box("phare_bande", (1.22, 1.22, 0.8), (-6.0, 22.0, z), "#d62828", origin="bottom", bevel=0.1)
    S.box("phare_lampe", (0.9, 0.9, 0.7), (-6.0, 22.0, 5.6), mat=S.material("#fff3b0", 0.2, emit=5.0), origin="bottom", bevel=0.1)
    S.box("phare_ilot", (4, 4, 0.6), (-6.0, 22.0, -0.6), "#7f7f7f", origin="bottom", bevel=0.2)
    # bateaux amarrés (tanguent)
    bateaux = []
    cols = ["#e63946", "#ffffff", "#457b9d", "#f4a261"]
    for k, (bx, by) in enumerate(((-4.5, 6.0), (4.2, 7.5), (-4.0, 11.0), (4.6, 13.0))):
        e = S.empty(f"bateau{k}", (bx, by, -0.35))
        S.box(f"coque{k}", (1.4, 3.2, 0.6), (0, 0, 0), cols[k], parent=e, origin="bottom", bevel=0.15)
        S.box(f"cabine{k}", (0.9, 1.0, 0.6), (0, -0.3, 0.6), "#f8f9fa", parent=e, origin="bottom", bevel=0.05)
        S.box(f"mat{k}", (0.08, 0.08, 2.2), (0, 0.6, 0.6), "#495057", parent=e, origin="bottom", bevel=0)
        bateaux.append((e, k * 1.7))
    # lampadaires du quai, bancs
    for lx in (-8, 8):
        P.street_lamp(f"lampq{lx}", lx, 2.6, lit=ctx.get("lampes", 0.0))
    S.box("banc_assise", (1.6, 0.5, 0.08), (-3.5, 1.5, 0.38), "#8d5b3a", origin="bottom", bevel=0.015)
    S.box("banc_dossier", (1.6, 0.08, 0.45), (-3.5, 1.25, 0.5), "#8d5b3a", origin="bottom", bevel=0.015)
    w.seats += [{"x": -3.9, "y": 1.5, "h": 0.46, "yaw": math.pi, "type": "banc"},
                {"x": -3.1, "y": 1.5, "h": 0.46, "yaw": math.pi, "type": "banc"}]

    def _anim(t, vagues=vagues, bateaux=bateaux):
        for o, x0, ph in vagues:
            o.location.x = x0 + 1.2 * math.sin(t * 0.6 + ph)
            o.location.z = -0.36 + 0.05 * math.sin(t * 1.7 + ph)
        for e, ph in bateaux:
            e.rotation_euler = (0.04 * math.sin(t * 1.3 + ph), 0.06 * math.sin(t * 1.1 + ph), 0)
            e.location.z = -0.35 + 0.06 * math.sin(t * 1.5 + ph)
    w.animations.append(_anim)
    w.add_anchor("mer", 0, 40.0, 2.0, 0.0, 20)
    w.add_anchor("port", 0, 8.0, 1.2, 0.0, 10)
    w.add_anchor("jetee", 0, 10.0, 0.5, 0.0, 6)
    w.add_anchor("bout_jetee", 0, 17.5, 0.0, math.pi, 0.6)
    w.add_anchor("bout_jetee_g", -0.5, 17.5, 0.0, math.pi, 0.5)
    w.add_anchor("bout_jetee_d", 0.5, 17.5, 0.0, math.pi, 0.5)
    w.add_anchor("debut_jetee", 0, 3.5, 0.0, math.pi, 0.5)
    w.add_anchor("phare", -6.0, 22.0, 3.0, 0.0, 6)
    w.add_anchor("bateaux", 4.4, 10.0, 0.5, -math.pi / 2, 3)
    w.add_anchor("quai", 0, 1.0, 1.0, 0.0, 6)
    # vues fixes : de dos face au soleil, et lever de soleil
    w.vues["soleil"] = ((0.0, 9.0, 1.9), (0.0, 120.0, 4.0), 30)
    w.vues["de_dos"] = ((0.4, 13.2, 1.75), (0.0, 40.0, 1.6), 26)
    w.zones = {"quai": (-10, 10, -2, 3)}
    w.overview = ((2.5, -3.5, 3.2), (0.0, 18.0, 1.0), 26)
    return w
