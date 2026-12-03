"""Décor « cite » : deux tours face à face (bâtiment A à gauche, B à droite)
séparées par une rue, un city-stade au fond, une épicerie au pied du A, des
bancs et des arbres. Ambiance chaleureuse, quartier vivant.

Fenêtres « ouvertes » (on voit la personne derrière) :
  fenetre_samy  (A, 8e étage)   fenetre_lina (B, 9e étage)   fenetre_mamie (A, 1er)
Cartons tenus aux fenêtres :  "cite": {"carton_samy": "...", "carton_lina": "..."}
Cage d'escalier du B (lumières étage par étage) :
  "cite": {"escalier": {"monte": ["10%", "60%", 5], "descend": ["40%", "80%", 5]}}
Ancres : cite, rue, tour_a, tour_b, escalier_b, porte_b, devant_porte_b, epicerie,
devant_epicerie, city_stade, banc, carton_samy, carton_lina.
"""
import math
import random

from .. import props as P
from .. import scene as S
from . import World

FH = 2.6                  # hauteur d'un étage
NF = 11                   # étages (rez-de-chaussée compris)
AX, BX = -5.0, 5.0        # plans des façades sur rue (A regarde +X, B regarde -X)
Y0, Y1 = 3.0, 15.0        # étendue des tours le long de la rue
COLS = (4.5, 7.5, 10.5, 13.5)
NICHE = 1.5               # profondeur des fenêtres ouvertes


def _facade(name, xf, sens, col, holes, rng, lit_night):
    """Façade en cellules (une par étage × colonne). sens = +1 (regarde +X) ou -1.
    holes : {(etage, y): couleur_piece} → fenêtre ouverte sur une petite pièce."""
    xb = xf - sens * NICHE                      # mur du fond des niches
    # corps du bâtiment, en retrait
    S.box(f"{name}_corps", (6.0 - NICHE, Y1 - Y0, NF * FH), (xb - sens * (6.0 - NICHE) / 2, (Y0 + Y1) / 2, 0), col,
          origin="bottom", bevel=0.05)
    S.box(f"{name}_toit", (6.3, Y1 - Y0 + 0.3, 0.3), (xf - sens * 3.0, (Y0 + Y1) / 2, NF * FH), "#e9e4d8", origin="bottom", bevel=0.03)
    cw = 3.0
    for k in range(NF):
        z = k * FH
        for yc in COLS:
            room = holes.get((k, yc))
            if room is None:
                S.box(f"{name}_cell", (NICHE, cw, FH), (xf - sens * NICHE / 2, yc, z), col, origin="bottom", bevel=0.0)
                lit = lit_night and rng.random() < 0.38
                S.box(f"{name}_vit", (0.06, 1.1, 1.2), (xf + sens * 0.02, yc, z + 0.9),
                      mat=S.material("#ffd59e" if lit else "#33415c", 0.2, emit=2.2 if lit else 0.0), origin="bottom", bevel=0)
                S.box(f"{name}_cadre", (0.05, 1.24, 1.34), (xf + sens * 0.005, yc, z + 0.83), "#f8f4ec", origin="bottom", bevel=0.01)
            else:
                # fenêtre ouverte : cadre autour d'un trou 1,6 × 1,5 et une pièce derrière
                ow, z0, z1 = 1.6, z + 0.75, z + 2.25
                S.box(f"{name}_c_bas", (NICHE, cw, z0 - z), (xf - sens * NICHE / 2, yc, z), col, origin="bottom", bevel=0)
                S.box(f"{name}_c_haut", (NICHE, cw, z + FH - z1), (xf - sens * NICHE / 2, yc, z1), col, origin="bottom", bevel=0)
                for sy in (-1, 1):
                    S.box(f"{name}_c_cote", (NICHE, (cw - ow) / 2, z1 - z0),
                          (xf - sens * NICHE / 2, yc + sy * (ow + (cw - ow) / 2) / 2, z0), col, origin="bottom", bevel=0)
                S.box(f"{name}_piece_fond", (0.1, cw, FH), (xb, yc, z), room, origin="bottom", bevel=0)
                S.box(f"{name}_piece_sol", (NICHE, cw, 0.08), (xf - sens * NICHE / 2, yc, z), "#b08968", origin="bottom", bevel=0)
                S.box(f"{name}_lampe", (0.3, 0.3, 0.3), (xb + sens * 0.3, yc + 0.9, z + 2.0),
                      mat=S.material("#ffe1a8", 0.3, emit=4.0 if lit_night else 0.8), origin="bottom", bevel=0.03)
                if lit_night:   # lumière chaude dans la pièce : éclaire le visage à la fenêtre
                    import bpy
                    ld = bpy.data.lights.new(f"{name}_lum{k}", "POINT")
                    ld.energy, ld.color, ld.use_shadow = 120.0, (1.0, 0.82, 0.6), False
                    lo = bpy.data.objects.new(f"{name}_lum{k}", ld)
                    bpy.context.scene.collection.objects.link(lo)
                    lo.location = (xf + sens * 0.9, yc, z + 1.9)
                S.box(f"{name}_rebord", (0.25, ow + 0.2, 0.08), (xf + sens * 0.08, yc, z0 - 0.08), "#f8f4ec", origin="bottom", bevel=0.01)
                S.box(f"{name}_rideau", (0.05, 0.35, z1 - z0), (xf - sens * 0.15, yc - ow / 2 + 0.2, z0), "#e07a5f", origin="bottom", bevel=0.01)


HEART = [".XX...XX.",
         "XXXX.XXXX",
         "XXXXXXXXX",
         "XXXXXXXXX",
         ".XXXXXXX.",
         "..XXXXX..",
         "...XXX...",
         "....X...."]


def _motif_b(ctx, w, motif, nuit):
    """[ep10] Grille de fenêtres sur la façade du B : allumées au hasard, puis toutes
    éteintes à « eteint », puis le cœur s'allume fenêtre par fenêtre entre « allume »."""
    from ..scenario import parse_time
    D = float(ctx.get("duree", 5.0))
    t_off = parse_time(motif.get("eteint", "0%"), D, 0.0) if motif.get("eteint") is not None else None
    a0, a1 = motif.get("allume", ["100%", "100%"])
    t0, t1 = parse_time(a0, D, D), parse_time(a1, D, D)
    rng = random.Random(21)
    cells = []
    rows, cols = 10, 9
    for r in range(rows):            # r = 0 en bas
        for c in range(cols):
            y = 4.7 + c * 1.1
            z = 14.5 + r * 1.3
            m = S.material("#26324d", 0.3, emit=0.0, unique=True)
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.8, 0.45, 1.0)
            S.box("motif_vitre", (0.05, 0.8, 0.95), (BX - 0.05, y, z), mat=m, origin="bottom", bevel=0.01)
            hr = rows - 1 - r - 1        # le cœur occupe les rangées du haut
            in_heart = 0 <= hr < len(HEART) and HEART[hr][c] == "X"
            if in_heart:     # le cœur s'allume en rose
                m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.3, 0.5, 1.0)
            cells.append((m, in_heart, rng.random() < 0.4))
    heart = [i for i, cl in enumerate(cells) if cl[1]]
    rng.shuffle(heart)
    order = {i: t0 + (t1 - t0) * k / max(1, len(heart) - 1) for k, i in enumerate(heart)}
    forced = motif.get("etat")         # "coeur" : cœur déjà complet

    def _anim(t, cells=cells, order=order):
        for i, (m, in_h, rnd) in enumerate(cells):
            if forced == "coeur":
                on = in_h
            elif t_off is not None and t >= t_off:
                on = in_h and t >= order.get(i, 1e9)
            else:
                on = rnd and nuit
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = (2.4 if in_h else 1.8) if on else 0.0
    w.animations.append(_anim)
    w.add_anchor("coeur_b", BX, 9.1, 21.5, -math.pi / 2, 8.5)
    w.vues["coeur_b"] = ((-4.3, 9.1, 21.0), (BX, 9.1, 21.6), 17)


def _arret_bus(ctx, w, bus):
    """[ep11] Abribus devant le B + bus (optionnel) qui arrive puis repart.
    "cite": {"bus": {"arrive": ["0%", "30%"], "part": ["75%", "100%"]}} ou {"etat": "arret"}."""
    S.box("abri_toit", (1.0, 2.4, 0.08), (3.75, 4.6, 2.3), "#2b2d42", origin="bottom", bevel=0.01)
    S.box("abri_fond", (0.06, 2.4, 2.3), (4.25, 4.6, 0), mat=S.material("#bde0fe", 0.1, emit=0.2), origin="bottom", bevel=0)
    S.box("abri_banc", (0.4, 1.6, 0.06), (4.0, 4.6, 0.45), "#adb5bd", origin="bottom", bevel=0.01)
    S.box("abri_poteau", (0.08, 0.08, 2.6), (3.3, 3.2, 0), "#2b2d42", origin="bottom", bevel=0)
    P.text_panel(ctx, "abri_panneau", "panneau", "BUS 9", (3.3, 3.16, 2.25), 0.5)
    w.add_anchor("arret_bus", 3.6, 4.4, 0.0, -math.pi / 2, 0.5)
    w.add_anchor("abribus", 3.8, 4.6, 1.3, -math.pi / 2, 2.6)
    w.vues["abribus"] = ((-2.2, -4.5, 2.0), (1.6, 7.0, 1.6), 24)
    if not bus:
        return
    import bpy
    from ..scenario import parse_time
    D = float(ctx.get("duree", 5.0))
    e = S.empty("bus_piv", (1.4, 30.0, 0.0))
    S.box("bus_caisse", (2.4, 9.0, 2.6), (0, 0, 0.35), "#06d6a0", parent=e, origin="bottom", bevel=0.12)
    S.box("bus_bande", (2.42, 9.02, 0.3), (0, 0, 1.0), "#ffffff", parent=e, origin="bottom", bevel=0.02)
    for sx in (-1, 1):
        S.box("bus_vitres", (0.05, 7.6, 0.9), (sx * 1.21, 0.4, 1.5), mat=S.material("#cde7ff", 0.1, emit=0.6), parent=e, origin="bottom", bevel=0)
    S.box("bus_pare_brise", (2.1, 0.05, 1.2), (0, -4.51, 1.4), mat=S.material("#cde7ff", 0.1, emit=0.6), parent=e, origin="bottom", bevel=0)
    S.box("bus_girouette", (1.6, 0.06, 0.3), (0, -4.52, 2.62), mat=S.material("#ffbe0b", 0.3, emit=2.0), parent=e, origin="bottom", bevel=0)
    for (sx, sy) in ((-1.15, -3.0), (1.15, -3.0), (-1.15, 3.0), (1.15, 3.0)):
        S.box("bus_roue", (0.3, 0.8, 0.8), (sx, sy, 0.0), "#222222", parent=e, origin="bottom", bevel=0.1)
    st = bus.get("etat")
    a0, a1 = [parse_time(v, D, 0.0) for v in bus.get("arrive", ["0%", "0%"])]
    p0, p1 = [parse_time(v, D, D * 2) for v in bus.get("part", ["300%", "300%"])]
    Y_STOP, Y_FAR = 7.0, 40.0

    def _bus(t, e=e):
        if st == "arret":
            y = Y_STOP
        elif t < a0:
            y = Y_FAR
        elif t < a1:
            u = (t - a0) / max(0.1, a1 - a0)
            y = Y_FAR + (Y_STOP - Y_FAR) * (1 - (1 - u) ** 2)
        elif t < p0:
            y = Y_STOP
        else:
            u = min(1.0, (t - p0) / max(0.1, p1 - p0))
            y = Y_STOP - 30.0 * u * u
        e.location.y = y
    w.animations.append(_bus)
    w.add_anchor("bus", 1.4, Y_STOP, 1.6, -math.pi / 2, 4.5)
    w.vues["bus"] = ((-2.2, -4.5, 2.0), (1.6, 7.0, 1.6), 24)


TOIT = NF * FH + 0.3


def _toit(ctx, w):
    """[ep10] Toit-terrasse du A : muret, guirlandes, nappe, fraises, édicule d'escalier."""
    import bpy
    x0, x1 = AX - 6.0, AX
    for (sx, sy, lx, ly) in ((x0, Y0, 0.15, Y1 - Y0), (x1 - 0.15, Y0, 0.15, Y1 - Y0)):
        S.box("muret", (lx, ly, 0.9), (sx + lx / 2, sy + ly / 2, TOIT), "#e9e4d8", origin="bottom", bevel=0.02)
    for sy in (Y0, Y1 - 0.15):
        S.box("muret", (6.0, 0.15, 0.9), ((x0 + x1) / 2, sy + 0.075, TOIT), "#e9e4d8", origin="bottom", bevel=0.02)
    S.box("edicule", (1.6, 1.6, 2.3), (x0 + 1.2, 12.6, TOIT), "#d8cbb3", origin="bottom", bevel=0.03)
    S.box("edicule_porte", (0.06, 0.9, 1.9), (x0 + 2.03, 12.6, TOIT), "#5c3d2e", origin="bottom", bevel=0.02)
    # pique-nique
    S.box("nappe_sol", (1.6, 1.6, 0.02), (AX - 2.4, 8.0, TOIT), "#ff8fab", origin="bottom", bevel=0)
    for k in range(4):
        S.box("nappe_carreau", (0.4, 0.4, 0.021), (AX - 2.8 + (k % 2) * 0.8, 7.6 + (k // 2) * 0.8, TOIT), "#ffffff", origin="bottom", bevel=0)
    S.box("cagette_toit", (0.42, 0.3, 0.16), (AX - 2.4, 8.0, TOIT + 0.02), "#c68b59", origin="bottom", bevel=0.02)
    for k in range(6):
        S.box("fraise_toit", (0.1, 0.1, 0.08), (AX - 2.54 + (k % 3) * 0.14, 7.94 + (k // 3) * 0.12, TOIT + 0.16),
              "#e63946", origin="bottom", bevel=0.03)
    for sy in (7.2, 8.8):
        S.box("coussin", (0.5, 0.5, 0.18), (AX - 2.4, sy, TOIT), "#ffd166", origin="bottom", bevel=0.05)
    w.seats += [{"x": AX - 2.4, "y": 7.2, "h": 0.2, "yaw": math.pi, "type": "coussin"},
                {"x": AX - 2.4, "y": 8.8, "h": 0.2, "yaw": 0.0, "type": "coussin"}]
    # guirlandes sur poteaux
    for (py0, py1) in ((5.5, 10.5),):
        for py in (py0, py1):
            S.box("poteau", (0.08, 0.08, 2.4), (AX - 1.0, py, TOIT), "#495057", origin="bottom", bevel=0)
            S.box("poteau", (0.08, 0.08, 2.4), (AX - 4.0, py, TOIT), "#495057", origin="bottom", bevel=0)
        P.garland("guirl_t1", (AX - 1.0, py0, TOIT + 2.4), (AX - 1.0, py1, TOIT + 2.4), n=18, sag=0.35)
        P.garland("guirl_t2", (AX - 4.0, py0, TOIT + 2.4), (AX - 4.0, py1, TOIT + 2.4), n=18, sag=0.35)
        P.garland("guirl_t3", (AX - 4.0, py0, TOIT + 2.4), (AX - 1.0, py1, TOIT + 2.4), n=18, sag=0.5)
    ld = bpy.data.lights.new("toit_lum", "POINT")
    ld.energy, ld.color, ld.use_shadow = 260.0, (1.0, 0.8, 0.6), False
    lo = bpy.data.objects.new("toit_lum", ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = (AX - 2.0, 8.0, TOIT + 2.2)
    w.add_anchor("toit", AX - 2.4, 8.0, TOIT + 0.8, 0.0, 4.0)
    w.vues["toit"] = ((-0.8, 3.6, TOIT + 3.2), (AX - 2.6, 8.2, TOIT + 0.6), 26)
    w.add_anchor("toit_samy", AX - 2.4, 7.2, 0.0, math.pi / 2, 0.5)
    w.add_anchor("toit_lina", AX - 2.4, 8.8, 0.0, math.pi / 2, 0.5)
    w.add_anchor("porte_toit", AX - 4.6, 12.0, 0.0, math.pi / 2, 0.5)
    w.add_anchor("pique_nique", AX - 2.4, 8.0, TOIT + 0.2, "haut", 1.6)
    w.altitudes.update({"toit_samy": TOIT, "toit_lina": TOIT, "porte_toit": TOIT})


def build(ctx):
    rng = random.Random(9)
    w = World("cite")
    nuit = ctx.get("lampes", 0.0) > 2
    cfg = ctx.get("cite") or {}
    # sol : rue, trottoirs, place
    S.box("sol", (80, 80, 0.1), (0, 10, -0.1), "#d9cdb8", origin="bottom", bevel=0)
    S.box("rue_asphalte", (6.0, 14.5, 0.012), (0, 10.25, 0), "#5c5f66", origin="bottom", bevel=0)
    for x in (-2.95, 2.95):
        S.box("bordure", (0.18, 14.5, 0.08), (x, 10.25, 0), "#e9e4d8", origin="bottom", bevel=0.01)
    S.box("place", (10, 6, 0.01), (0, 0.0, 0), "#e6dcc6", origin="bottom", bevel=0)
    holes_a = {(8, 7.5): "#ffe8c2", (1, 10.5): "#d8f3dc"}
    holes_b = {(9, 7.5): "#ffd6e0"}
    _facade("A", AX, +1, "#e8a87c", holes_a, rng, nuit)
    motif = cfg.get("fenetres_b")
    _facade("B", BX, -1, "#9cc5d6", holes_b, rng, nuit and not motif)
    if motif:
        _motif_b(ctx, w, motif, nuit)
    if cfg.get("toit"):
        _toit(ctx, w)
    if cfg.get("volet_samy"):           # [ep11] fenêtre de Samy fermée (volet baissé)
        S.box("volet_samy", (0.08, 1.75, 1.6), (AX + 0.05, 7.5, 8 * FH + 0.7), "#6c757d", origin="bottom", bevel=0.01)
        for k in range(8):
            S.box("volet_lame", (0.09, 1.76, 0.03), (AX + 0.06, 7.5, 8 * FH + 0.8 + k * 0.19), "#495057", origin="bottom", bevel=0)
    _arret_bus(ctx, w, cfg.get("bus"))
    # pignons côté caméra (y = Y0) : grand numéro + cage d'escalier du B
    P.text_panel(ctx, "lettre_A", "panneau", "A", (-8.0, Y0 - 0.02, 5.5), 1.6)
    P.text_panel(ctx, "lettre_B", "panneau", "B", (9.6, Y0 - 0.02, 5.5), 1.6)
    stairs = []
    for k in range(NF - 1):
        m = S.material("#2b3550", 0.3, emit=0.0, unique=True)
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.78, 0.35, 1.0)
        S.box("escalier_vitre", (0.9, 0.06, 1.0), (6.6, Y0 - 0.03, k * FH + 1.1), mat=m, origin="bottom", bevel=0.01)
        S.box("escalier_cadre", (1.04, 0.05, 1.14), (6.6, Y0 - 0.01, k * FH + 1.03), "#f8f4ec", origin="bottom", bevel=0.01)
        stairs.append(m)
    esc = cfg.get("escalier")
    if esc:
        from ..scenario import parse_time
        D = float(ctx.get("duree", 5.0))

        def _sched(spec, sens):
            if not spec:
                return None
            t0, t1, stop = parse_time(spec[0], D, 0.0), parse_time(spec[1], D, D), int(spec[2])
            floors = list(range(0, stop + 1)) if sens > 0 else list(range(NF - 2, stop - 1, -1))
            n = max(1, len(floors) - 1)
            return [(f, t0 + (t1 - t0) * i / n) for i, f in enumerate(floors)]
        on = (_sched(esc.get("monte"), +1) or []) + (_sched(esc.get("descend"), -1) or [])
        allumes = set(esc.get("deja", []))

        def _escalier(t, on=on, allumes=allumes):
            lit = set(allumes) | {f for f, tf in on if t >= tf}
            for k, m in enumerate(stairs):
                m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.2 if k in lit else 0.0
        w.animations.append(_escalier)
    # entrée du B (porte sur rue) + panneau ascenseur
    S.box("porte_b", (0.12, 1.4, 2.2), (BX - 0.05, 10.5, 0), "#3d5a80", origin="bottom", bevel=0.02)
    P.text_panel(ctx, "panne", "pancarte", "ASCENSEUR\nEN PANNE", (BX - 0.13, 9.4, 1.35), 0.8, rot=(math.pi / 2, 0, -math.pi / 2))
    # épicerie au pied du A
    S.box("epicerie_vitrine", (0.1, 2.6, 1.8), (AX + 0.06, 4.6, 0.2), mat=S.material("#ffe8a3", 0.2, emit=1.2), origin="bottom", bevel=0.01)
    for k in range(6):
        S.box("auvent", (0.9, 2.8 / 6, 0.12), (AX + 0.45, 3.3 + (k + 0.5) * 2.8 / 6, 2.3), "#2a9d8f" if k % 2 == 0 else "#ffffff",
              origin="bottom", bevel=0.01, rot=(0, 0.25, 0))
    P.text_panel(ctx, "enseigne", "panneau", "ÉPICERIE", (AX + 0.08, 4.6, 2.75), 1.6, rot=(math.pi / 2, 0, math.pi / 2))
    for k in range(3):
        S.box("cagette", (0.5, 0.4, 0.3), (AX + 0.4, 3.9 + k * 0.6, 0), "#c68b59", origin="bottom", bevel=0.02)
        S.box("fruits", (0.42, 0.32, 0.12), (AX + 0.4, 3.9 + k * 0.6, 0.3), ["#e63946", "#f4a261", "#8ac926"][k], origin="bottom", bevel=0.03)
    # city-stade au fond
    S.box("stade_sol", (9.0, 7.0, 0.04), (0, 21.0, 0), "#3a7d44", origin="bottom", bevel=0)
    for x in (-4.5, 4.5):
        S.box("stade_bord", (0.1, 7.0, 1.0), (x, 21.0, 0), "#2b2d42", origin="bottom", bevel=0)
    S.box("stade_fond", (9.0, 0.1, 1.0), (0, 24.5, 0), "#2b2d42", origin="bottom", bevel=0)
    for y in (18.0, 24.0):
        S.box("but", (1.6, 0.1, 1.0), (0, y, 0), "#ffffff", origin="bottom", bevel=0.01)
    # arbres, lampadaires, bancs
    for (tx, ty) in ((-3.6, 16.5), (3.6, 16.5), (-3.6, 1.0), (3.6, 13.0)):
        P.tree(f"arbre{tx}{ty}", tx, ty, 0.9)
    for ly in (5.0, 11.0, 17.0):
        for lx in (-3.4, 3.4):
            P.street_lamp(f"lamp{lx}{ly}", lx, ly, lit=ctx.get("lampes", 0.0))
    S.box("banc_assise", (1.6, 0.5, 0.08), (0.0, 1.2, 0.38), "#a0522d", origin="bottom", bevel=0.015)
    S.box("banc_dossier", (1.6, 0.08, 0.45), (0.0, 1.45, 0.5), "#a0522d", origin="bottom", bevel=0.015)
    for sx in (-0.7, 0.7):
        S.box("banc_pied", (0.08, 0.5, 0.38), (sx, 1.2, 0), "#3d3d3d", origin="bottom", bevel=0)
    w.seats += [{"x": -0.4, "y": 1.2, "h": 0.46, "yaw": 0.0, "type": "banc"},
                {"x": 0.4, "y": 1.2, "h": 0.46, "yaw": 0.0, "type": "banc"}]
    # cartons tenus aux fenêtres
    for qui, (x, z, rz) in {"samy": (AX + 0.12, 8 * FH, math.pi / 2), "lina": (BX - 0.12, 9 * FH, -math.pi / 2)}.items():
        txt = cfg.get(f"carton_{qui}")
        if txt:
            P.text_panel(ctx, f"carton_{qui}", "carton", txt, (x, 7.5, z + 1.1), 0.72, rot=(math.pi / 2, 0, rz), emit=0.6)
    # ancres
    w.add_anchor("fenetre_samy", AX - 0.75, 7.5, 0.0, math.pi / 2, 1.0)
    w.add_anchor("fenetre_lina", BX + 0.75, 7.5, 0.0, -math.pi / 2, 1.0)
    w.add_anchor("fenetre_mamie", AX - 0.75, 10.5, 0.0, math.pi / 2, 1.0)
    w.altitudes.update({"fenetre_samy": 8 * FH + 0.08, "fenetre_lina": 9 * FH + 0.08, "fenetre_mamie": 1 * FH + 0.08})
    w.add_anchor("carton_samy", AX + 0.12, 7.5, 8 * FH + 1.3, math.pi / 2, 1.3)
    w.add_anchor("carton_lina", BX - 0.12, 7.5, 9 * FH + 1.3, -math.pi / 2, 1.3)
    w.add_anchor("tour_a", -8.0, Y0, 13.0, 0.0, 17)
    w.add_anchor("tour_b", 8.0, Y0, 13.0, 0.0, 17)
    w.add_anchor("escalier_b", 6.6, Y0, 12.0, 0.0, 13)
    w.add_anchor("porte_b", BX - 0.1, 9.8, 1.3, -math.pi / 2, 2.6)
    w.add_anchor("devant_porte_b", BX - 0.8, 10.2, 0.0, math.pi / 2, 0.5)
    w.add_anchor("epicerie", AX, 4.6, 1.5, math.pi / 2, 2.6)
    w.add_anchor("devant_epicerie", AX + 0.9, 5.4, 0.0, math.pi / 2, 0.5)
    w.add_anchor("city_stade", 0, 21.0, 0.8, 0.0, 8)
    w.add_anchor("banc", 0.0, 1.2, 0.7, 0.0, 1.6)
    w.add_anchor("rue", 0, 8.0, 6.0, 0.0, 14)
    w.add_anchor("cite", 0, 9.0, 12.0, 0.0, 16)
    w.zones = {"stade": (-3.5, 3.5, 18.5, 23.5), "trottoirs": (-2.6, 2.6, 2.0, 15.0), "rue": (-2.6, 2.6, 2.0, 15.0)}
    w.obstacles.append((-1.0, 1.0, 0.8, 1.6))
    w.overview = ((0.0, -7.5, 2.6), (0.0, 9.0, 13.0), 26)
    return w
