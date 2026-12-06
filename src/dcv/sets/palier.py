"""Décor « palier » : palier d'immeuble au 5e étage. Escalier qui monte à
gauche, escalier qui descend à droite, porte d'appartement « 51 », grand
numéro d'étage peint au mur, plafonnier. Ancres : piece, palier, palier_gauche,
palier_droite, escalier_haut, escalier_bas, numero.
"""
import math

from .. import props as P
from .. import scene as S
from . import World


def build(ctx):
    w = World("palier")
    P.room("pal", 7.0, 4.6, 3.0, "#e9e4d8", "#8d99ae", side_wall="#dcd3c4")
    S.box("plinthe", (7.0, 0.05, 0.15), (0, 4.55, 0), "#6c757d", origin="bottom", bevel=0)
    S.box("bande", (7.0, 0.04, 0.5), (0, 4.56, 1.0), "#4ea8de", origin="bottom", bevel=0)
    P.text_panel(ctx, "numero", "panneau", "5", (0.0, 4.52, 1.9), 0.9)
    # porte d'appartement
    S.box("porte", (1.0, 0.1, 2.1), (1.2, 4.55, 0), "#7f5539", origin="bottom", bevel=0.02)
    P.text_panel(ctx, "porte_num", "panneau", "51", (1.2, 4.48, 1.75), 0.3)
    # escalier qui monte (gauche) : marches vers le fond
    for k in range(9):
        S.box("marche_h", (1.3, 0.32, 0.18 * (k + 1)), (-2.7, 1.4 + k * 0.32, 0), "#adb5bd", origin="bottom", bevel=0.01)
    S.box("rampe_h", (0.06, 3.0, 0.06), (-2.0, 2.7, 1.0 + 0.9), "#495057", origin="bottom", bevel=0, rot=(0.5, 0, 0))
    # escalier qui descend (droite) : ouverture + rampe
    S.box("tremie", (1.3, 2.4, 0.02), (2.7, 2.6, 0.0), "#343a40", origin="bottom", bevel=0)
    for k in range(4):
        S.box("marche_b", (1.3, 0.32, 0.04), (2.7, 1.6 + k * 0.32, -0.18 * (k + 1)), "#adb5bd", origin="bottom", bevel=0.01)
    S.box("rambarde", (0.06, 2.4, 0.9), (2.0, 2.6, 0), "#495057", origin="bottom", bevel=0)
    # plafonnier
    S.box("ampoule", (0.3, 0.3, 0.2), (0, 2.6, 2.75), mat=S.material("#fff1c1", 0.3, emit=6.0), origin="bottom", bevel=0.05)
    if (ctx.get("palier") or {}).get("cartons"):     # [ep13] pile de cartons pliés
        for k in range(6):
            S.box("carton_pile", (0.6, 0.45, 0.06), (-1.3 + (k % 2) * 0.03, 3.6, k * 0.07), "#d4a373", origin="bottom", bevel=0.01)
        S.box("carton_feutre", (0.18, 0.03, 0.03), (-1.2, 3.55, 0.45), "#1d3557", origin="bottom", bevel=0.01)
        w.add_anchor("pile_cartons", -1.3, 3.6, 0.3, "haut", 0.8)
    w.add_anchor("devant_porte", 1.2, 3.8, 0.0, math.pi, 0.5)
    w.add_anchor("piece", 0, 2.6, 1.0, 0.0, 5)
    w.add_anchor("palier", 0, 2.6, 1.0, 0.0, 3.0)
    w.add_anchor("palier_gauche", -0.75, 2.5, 0.0, math.pi / 2, 0.5)
    w.add_anchor("palier_droite", 0.75, 2.5, 0.0, -math.pi / 2, 0.5)
    w.add_anchor("escalier_haut", -2.7, 2.6, 1.2, 0.0, 2.0)
    w.add_anchor("escalier_bas", 2.7, 2.6, 0.2, 0.0, 2.0)
    w.add_anchor("numero", 0.0, 4.5, 1.9, 0.0, 1.2)
    w.bounds = (-3.3, 3.3, -6.0, 4.3, 0.3, 2.85)
    w.overview = ((0.0, -3.4, 1.7), (0.0, 3.0, 1.2), 22)
    return w
