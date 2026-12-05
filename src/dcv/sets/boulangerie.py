"""Décor « boulangerie » (fournil, la nuit) : four en briques qui rougeoie, étagères
de pains, plan de travail fariné au centre, sacs de farine, comptoir, horloge.
Ancres : piece, four, plan_travail, devant_plan, etageres, horloge.
"""
import math
import random

from .. import props as P
from .. import scene as S
from . import World, text_for


def build(ctx):
    rng = random.Random(4)
    w = World("boulangerie")
    P.room("bl", 7.0, 5.0, 3.0, "#f3e9dc", "#9c6644", side_wall="#eadbc8")
    # four
    S.box("four", (2.4, 1.2, 2.4), (-1.8, 4.4, 0), "#a4161a", origin="bottom", bevel=0.05)
    for k in range(10):
        S.box("brique", (0.5, 0.02, 0.18), (-2.7 + (k % 4) * 0.6, 3.79, 0.2 + (k // 4) * 0.7), "#7f0b10", origin="bottom", bevel=0)
    feu = S.material("#ff8800", 0.3, emit=6.0, unique=True)
    S.box("four_bouche", (1.2, 0.05, 0.6), (-1.8, 3.78, 0.9), mat=feu, origin="bottom", bevel=0.05)
    import bpy
    ld = bpy.data.lights.new("four_lum", "POINT")
    ld.energy, ld.color, ld.use_shadow = 160.0, (1.0, 0.55, 0.2), False
    lo = bpy.data.objects.new("four_lum", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = (-1.8, 3.2, 1.2)

    def _feu(t, feu=feu, ld=ld):
        v = 5.0 + 1.5 * math.sin(t * 7.0) + 0.8 * math.sin(t * 13.0)
        feu.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
        ld.energy = 120 + 40 * math.sin(t * 7.0)
    w.animations.append(_feu)
    # étagères à pains (mur droit)
    for k, z in enumerate((0.6, 1.2, 1.8)):
        S.box("etagere", (0.5, 3.0, 0.05), (3.2, 3.0, z), "#7f5539", origin="bottom", bevel=0)
        for j in range(7):
            S.box("baguette", (0.12, 0.12, 0.6), (3.15, 1.7 + j * 0.4, z + 0.05), "#e9a23b", origin="bottom", bevel=0.05,
                  rot=(0.35, 0, 0))
    # plan de travail fariné
    S.box("plan", (1.8, 0.9, 0.85), (0.6, 2.6, 0), "#c9a77c", origin="bottom", bevel=0.02)
    S.box("farine", (1.4, 0.7, 0.012), (0.6, 2.6, 0.85), "#fffdf7", origin="bottom", bevel=0)
    S.box("pate", (0.5, 0.35, 0.12), (0.5, 2.6, 0.86), "#f5deb3", origin="bottom", bevel=0.06)
    for k in range(3):
        S.box("sac_farine", (0.55, 0.4, 0.8), (-3.0 + k * 0.6, 1.6, 0), "#f8f4e3", origin="bottom", bevel=0.08)
    t = text_for(ctx, "horloge", "4:00")
    P.text_panel(ctx, "horloge", "horloge", t["texte"], (1.6, 4.48, 2.3), 0.7, emit=2.0)
    w.add_anchor("piece", 0, 2.6, 1.0, 0.0, 5)
    w.add_anchor("four", -1.8, 3.8, 1.1, 0.0, 1.6)
    w.add_anchor("plan_travail", 0.6, 2.6, 0.9, "haut", 1.2)
    w.add_anchor("devant_plan", 0.6, 3.25, 0.0, 0.0, 0.5)
    w.add_anchor("etageres", 3.2, 3.0, 1.2, -math.pi / 2, 1.8)
    w.add_anchor("horloge", 1.6, 4.45, 2.3, 0.0, 0.7)
    w.bounds = (-3.3, 3.0, -6.0, 4.3, 0.3, 2.85)
    w.overview = ((0.0, -2.8, 1.8), (0.0, 3.4, 1.1), 24)
    return w
