"""Décor « bus » (intérieur) : allée centrale, rangées de sièges face à l'avant
(vers la caméra), fenêtres latérales derrière lesquelles le paysage défile.
"bus": {"carton": "texte"} : carton tenu au dernier rang (siège du fond).
Ancres : piece, allee, siege_lina, siege_fond, carton_fond, fenetre_gauche.
"""
import math

from .. import props as P
from .. import scene as S
from . import World

L = 10.0        # longueur intérieure (y de 0 à L)
WI = 2.4        # largeur intérieure


def build(ctx):
    w = World("bus")
    cfg = ctx.get("bus_int") or {}
    S.box("sol", (WI, L + 2, 0.1), (0, L / 2, -0.1), "#5c677d", origin="bottom", bevel=0)
    S.box("allee", (0.6, L, 0.012), (0, L / 2, 0), "#8d99ae", origin="bottom", bevel=0)
    S.box("plafond", (WI + 0.3, L + 2, 0.1), (0, L / 2, 2.35), "#e9ecef", origin="bottom", bevel=0)
    S.box("fond", (WI + 0.3, 0.1, 2.4), (0, L + 0.6, 0), "#06d6a0", origin="bottom", bevel=0)
    for sx in (-1, 1):
        x = sx * (WI / 2 + 0.05)
        S.box("bas_cote", (0.1, L + 2, 0.9), (x, L / 2, 0), "#06d6a0", origin="bottom", bevel=0)
        S.box("haut_cote", (0.1, L + 2, 0.35), (x, L / 2, 2.0), "#06d6a0", origin="bottom", bevel=0)
        for k in range(6):
            S.box("montant", (0.11, 0.12, 1.1), (x, 0.8 + k * 1.75, 0.9), "#05b78a", origin="bottom", bevel=0)
        S.box("barre", (0.04, L, 0.04), (sx * 0.45, L / 2, 2.0), "#adb5bd", origin="bottom", bevel=0)
    # néons
    for y in (2.0, 5.0, 8.0):
        S.box("neon", (0.3, 1.2, 0.05), (0, y, 2.3), mat=S.material("#fff8e1", 0.3, emit=4.0), origin="bottom", bevel=0)
    # sièges face à -Y (vers l'avant / la caméra)
    rows = [1.6 + k * 1.15 for k in range(7)]
    for ry in rows:
        for sx in (-0.75, 0.75):
            col = "#3a86ff" if (int(ry * 10) // 11) % 2 == 0 else "#4361ee"
            S.box("siege_assise", (0.6, 0.5, 0.1), (sx, ry, 0.42), col, origin="bottom", bevel=0.03)
            S.box("siege_dos", (0.6, 0.1, 0.65), (sx, ry + 0.25, 0.45), col, origin="bottom", bevel=0.03)
            S.box("siege_pied", (0.08, 0.08, 0.42), (sx, ry, 0), "#495057", origin="bottom", bevel=0)
            w.seats.append({"x": sx, "y": ry, "h": 0.5, "yaw": 0.0, "type": "siege"})
    # banquette du fond
    S.box("banquette", (WI - 0.1, 0.55, 0.12), (0, L + 0.2, 0.42), "#e63946", origin="bottom", bevel=0.03)
    S.box("banquette_dos", (WI - 0.1, 0.12, 0.8), (0, L + 0.5, 0.45), "#c1121f", origin="bottom", bevel=0.03)
    w.seats.append({"x": 0.0, "y": L + 0.2, "h": 0.52, "yaw": 0.0, "type": "banquette"})
    # paysage qui défile derrière les fenêtres (immeubles + arbres en boucle)
    D = float(ctx.get("duree", 5.0))
    objs = []
    cols = ["#e8a87c", "#9cc5d6", "#f6bd60", "#84a59d", "#f28482"]
    for sx in (-1, 1):
        for k in range(10):
            h = 3.0 + (k * 37 % 5)
            o = S.box("dehors", (1.0, 3.2, h), (sx * 6.5, k * 4.0, -1.0), cols[(k + (sx > 0)) % len(cols)], origin="bottom", bevel=0.05)
            objs.append(o)
            t = S.box("arbre_dehors", (1.2, 1.2, 1.6), (sx * 4.0, k * 4.0 + 2.0, 0.6), "#52b788", origin="bottom", bevel=0.1)
            objs.append(t)
    S.box("ciel_g", (0.1, 60, 14), (-12, 15, -2), mat=S.material("#a2d2ff", 0.4, emit=0.8), origin="bottom", bevel=0)
    S.box("ciel_d", (0.1, 60, 14), (12, 15, -2), mat=S.material("#a2d2ff", 0.4, emit=0.8), origin="bottom", bevel=0)
    base = [(o, o.location.y) for o in objs]
    speed = float(cfg.get("vitesse", 6.0))

    def _defile(t, base=base):
        for o, y0 in base:
            o.location.y = ((y0 + speed * t) % 40.0) - 10.0
    w.animations.append(_defile)
    if cfg.get("carton"):
        P.text_panel(ctx, "carton_fond", "carton", cfg["carton"], (0.0, L - 0.8, 0.98), 0.75, emit=0.4)
    w.add_anchor("piece", 0, 5.0, 1.2, 0.0, 6)
    w.add_anchor("allee", 0, 5.0, 1.2, 0.0, 4)
    w.add_anchor("siege_lina", 0.75, rows[1], 0.0, 0.0, 0.5)
    w.add_anchor("siege_voisin", -0.75, rows[1], 0.0, 0.0, 0.5)
    w.add_anchor("siege_fond", 0.0, L + 0.2, 0.0, 0.0, 0.5)
    w.add_anchor("carton_fond", 0.0, L - 0.8, 0.98, 0.0, 1.1)
    w.add_anchor("fenetre_gauche", -WI / 2, 4.0, 1.4, math.pi / 2, 2.0)
    w.bounds = (-1.1, 1.1, -3.0, L + 0.3, 0.6, 2.2)
    w.overview = ((0.0, -1.2, 1.75), (0.0, 7.5, 1.1), 24)
    return w
