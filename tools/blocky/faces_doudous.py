#!/usr/bin/env python3
"""Textures de l'épisode doudous (style jeu en blocs) : visages de Jules, du papa, des doudous
(Pompon, le Grand Ours, canard, éléphant, nounours, chat blanc, lapins…), page du carnet, cadran d'horloge.

Usage : faces_doudous.py [out_dir]   (défaut : tools/blocky/tex2)
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import faces2  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
S = 512
HUMAN_STATES = faces2.STATES + ["peek"]

HUMANS = {
    "jules": dict(skin=(238, 196, 160), iris=(140, 110, 50), brow=(110, 65, 35), freckles=True),
    "father": dict(skin=(226, 180, 140), iris=(70, 90, 120), brow=(70, 45, 30), moustache=(90, 60, 40)),
}


def human(name, c, st, out):
    base = "neutral" if st == "peek" else st
    faces2.face(c, base, out)
    im = Image.open(out); d = ImageDraw.Draw(im)
    ex, ey = (150, 362), 238
    if st == "peek":
        # yeux presque fermés : paupière couleur peau sur les 2/3 du haut, cils
        for x in ex:
            d.rectangle((x - 90, ey - 95, x + 90, ey + 14), fill=c["skin"])
            d.line((x - 70, ey + 14, x + 70, ey + 14), fill=faces2.DARK, width=12)
        for k, x in enumerate(ex):
            sgn = -1 if k == 0 else 1
            d.line([(x - 55, ey - 100), (x + 55, ey - 104)], fill=c["brow"], width=20)
    if c.get("freckles") and st != "blank":
        random.seed(2)
        for cx in (110, 402):
            for _ in range(6):
                x, y = cx + random.randint(-36, 36), 320 + random.randint(-14, 16)
                d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(196, 130, 90))
    if c.get("moustache"):
        mx, my = 256, 372
        d.rounded_rectangle((mx - 78, my - 16, mx + 78, my + 12), 12, fill=c["moustache"])
    im.save(out)


# ------------------------------------------------------------------ doudous
PLUSH = {
    "pompon": dict(fur=(150, 150, 158), nose=(235, 150, 170), button=True, pills=True),
    "bear": dict(fur=(200, 145, 75), muzzle=(236, 205, 160), nose=(70, 40, 25), amber=True, seams=True),
    "teddy": dict(fur=(160, 105, 60), muzzle=(225, 190, 150), nose=(50, 30, 20)),
    "duck": dict(fur=(250, 215, 70), beak=(245, 140, 40)),
    "elephant": dict(fur=(150, 165, 200), nose=None),
    "cat": dict(fur=(246, 246, 246), nose=(240, 150, 170), whiskers=True),
    "bunny_pink": dict(fur=(240, 180, 200), nose=(220, 100, 130)),
    "bunny_white": dict(fur=(235, 232, 225), nose=(230, 140, 160)),
    "dogplush": dict(fur=(220, 195, 150), muzzle=(245, 225, 195), nose=(50, 35, 30)),
    "frog": dict(fur=(110, 190, 100), nose=None),
    "monkey": dict(fur=(130, 90, 60), muzzle=(235, 200, 160), nose=(70, 40, 30)),
    "sheep": dict(fur=(245, 240, 230), muzzle=(80, 70, 70), nose=None),
}
PLUSH_STATES = ["neutral", "talk", "smile", "glint"]
THREAD = (40, 30, 30)


def stitch_line(d, pts, color=THREAD, w=7, dash=18, gap=10):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, int(L // (dash + gap)))
        for k in range(n):
            a = k * (dash + gap) / L; b = min(1, (k * (dash + gap) + dash) / L)
            d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill=color, width=w)


def arc_pts(cx, cy, rx, ry, a0, a1, n=16):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)]


def plush_face(name, c, st, out):
    im = Image.new("RGB", (S, S), c["fur"]); d = ImageDraw.Draw(im)
    random.seed(hash(name) % 1000)
    # grain de feutre
    for _ in range(900):
        x, y = random.randint(0, S - 1), random.randint(0, S - 1)
        v = random.randint(-14, 14)
        col = tuple(max(0, min(255, ch + v)) for ch in c["fur"])
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=col)
    if c.get("pills"):
        for _ in range(14):
            x, y = random.randint(30, S - 30), random.randint(30, S - 30)
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=tuple(min(255, ch + 30) for ch in c["fur"]))
    ex, ey = (150, 362), 222
    if c.get("muzzle"):
        d.ellipse((256 - 120, 270, 256 + 120, 470), fill=c["muzzle"])
    if c.get("seams"):  # coutures épaisses du Grand Ours + pièce écossaise sur la joue
        stitch_line(d, [(30, 120), (200, 60), (330, 90), (490, 40)], w=9)
        for k in range(9):
            x = 50 + k * 50
            d.line((x - 10, 108 - k * 6, x + 10, 128 - k * 6), fill=THREAD, width=6)
        px, py = 360, 330
        d.rectangle((px, py, px + 110, py + 100), fill=(190, 40, 45))
        for k in range(4):
            d.line((px + 14 + k * 26, py, px + 14 + k * 26, py + 100), fill=(30, 70, 40), width=8)
            d.line((px, py + 14 + k * 26, px + 110, py + 14 + k * 26), fill=(30, 70, 40), width=8)
        stitch_line(d, [(px - 6, py - 6), (px + 116, py - 6), (px + 116, py + 106), (px - 6, py + 106), (px - 6, py - 6)], w=6, dash=12, gap=8)
    glint = st == "glint"
    for k, x in enumerate(ex):
        if c.get("button") and k == 1:
            # bouton noir à 4 trous, cousu en croix blanche, À LA PLACE DE L'ŒIL GAUCHE (droite de l'image)
            r = 50
            d.ellipse((x - r, ey - r, x + r, ey + r), fill=(25, 25, 30), outline=(70, 70, 80), width=6)
            for hx, hy in ((-15, -15), (15, -15), (-15, 15), (15, 15)):
                d.ellipse((x + hx - 7, ey + hy - 7, x + hx + 7, ey + hy + 7), fill=(90, 90, 100))
            d.line((x - 15, ey - 15, x + 15, ey + 15), fill=(245, 245, 245), width=7)
            d.line((x + 15, ey - 15, x - 15, ey + 15), fill=(245, 245, 245), width=7)
            hl = (255, 255, 255) if glint else (170, 175, 200)
            d.ellipse((x - 40, ey - 42, x - 22, ey - 24), fill=hl)
            continue
        if c.get("amber"):
            r = 48
            d.ellipse((x - r, ey - r, x + r, ey + r), fill=(235, 150, 30), outline=(110, 60, 10), width=6)
            d.ellipse((x - 20, ey - 20, x + 20, ey + 20), fill=(30, 15, 5))
            hr = 18 if glint else 12
            d.ellipse((x - 30 - hr // 2, ey - 30 - hr // 2, x - 30 + hr, ey - 30 + hr), fill=(255, 250, 230))
            if glint:
                faces2.star(d, x + 20, ey - 22, 26, 6, (255, 250, 220))
            continue
        r = 34
        d.ellipse((x - r, ey - r, x + r, ey + r), fill=(15, 15, 20))
        d.ellipse((x - 20, ey - 22, x - 6, ey - 8), fill=(255, 255, 255) if glint else (200, 200, 215))
        if glint:
            faces2.star(d, x + 10, ey - 12, 18, 5, (255, 255, 240))
    mx, my = 256, 350
    if c.get("beak"):
        d.polygon([(mx - 90, my - 40), (mx + 90, my - 40), (mx + 60, my + 20), (mx - 60, my + 20)], fill=c["beak"])
        d.line((mx - 70, my - 10, mx + 70, my - 10), fill=(170, 80, 20), width=6)
        if st == "talk":
            d.polygon([(mx - 60, my + 20), (mx + 60, my + 20), (mx + 40, my + 70), (mx - 40, my + 70)], fill=c["beak"])
            d.rectangle((mx - 55, my + 18, mx + 55, my + 30), fill=(120, 40, 30))
        im.save(out); return
    if c.get("nose"):
        d.polygon([(mx - 30, my - 34), (mx + 30, my - 34), (mx, my - 6)], fill=c["nose"])
    if c.get("whiskers"):
        for s in (-1, 1):
            for k in (-1, 0, 1):
                d.line((mx + s * 70, my - 12 + k * 14, mx + s * 170, my - 22 + k * 26), fill=(150, 150, 150), width=4)
    if st == "smile":
        # sourire cousu, large et inquiétant
        pts = arc_pts(mx, my - 40, 150, 110, 20, 160)
        d.line(pts, fill=THREAD, width=12, joint="curve")
        for px, py in pts[2:-2:2]:
            d.line((px, py - 16, px, py + 16), fill=THREAD, width=6)
    elif st == "talk":
        d.line((mx, my - 6, mx, my + 16), fill=THREAD, width=7)
        d.ellipse((mx - 30, my + 10, mx + 30, my + 60), fill=(60, 20, 25))
    else:
        d.line((mx, my - 6, mx, my + 22), fill=THREAD, width=7)
        stitch_line(d, arc_pts(mx - 26, my + 14, 26, 18, 0, 180, 6), w=7, dash=10, gap=4)
        stitch_line(d, arc_pts(mx + 26, my + 14, 26, 18, 0, 180, 6), w=7, dash=10, gap=4)
    im.save(out)


def fur_texture(name, col, out, seams=False):
    im = Image.new("RGB", (512, 512), col); d = ImageDraw.Draw(im)
    random.seed(len(name))
    for _ in range(1500):
        x, y = random.randint(0, 511), random.randint(0, 511)
        v = random.randint(-16, 16)
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=tuple(max(0, min(255, ch + v)) for ch in col))
    if seams:
        stitch_line(d, [(0, 256), (512, 240)], w=9)
        stitch_line(d, [(250, 0), (262, 512)], w=9)
    im.save(out)


def patch_textures(o):
    # écossais rouge, velours vert, coton fleuri, velours côtelé bleu
    im = Image.new("RGB", (256, 256), (190, 40, 45)); d = ImageDraw.Draw(im)
    for k in range(8):
        d.line((k * 34, 0, k * 34, 256), fill=(30, 70, 40), width=10)
        d.line((0, k * 34, 256, k * 34), fill=(30, 70, 40), width=10)
        d.line((k * 34 + 17, 0, k * 34 + 17, 256), fill=(240, 220, 120), width=3)
    im.save(o / "patch_tartan.png")
    im = Image.new("RGB", (256, 256), (40, 110, 60)); d = ImageDraw.Draw(im)
    for _ in range(300):
        x, y = random.randint(0, 255), random.randint(0, 255)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(55, 130, 75))
    im.save(o / "patch_velvet.png")
    im = Image.new("RGB", (256, 256), (240, 225, 200)); d = ImageDraw.Draw(im)
    random.seed(9)
    for _ in range(26):
        x, y = random.randint(0, 255), random.randint(0, 255)
        for a in range(5):
            ang = a * 2 * math.pi / 5
            d.ellipse((x + 12 * math.cos(ang) - 8, y + 12 * math.sin(ang) - 8, x + 12 * math.cos(ang) + 8, y + 12 * math.sin(ang) + 8), fill=(220, 120, 150))
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(250, 210, 80))
    im.save(o / "patch_floral.png")
    im = Image.new("RGB", (256, 256), (60, 90, 170)); d = ImageDraw.Draw(im)
    for k in range(0, 256, 16):
        d.line((k, 0, k, 256), fill=(45, 70, 140), width=6)
    im.save(o / "patch_cord.png")


def notebook_page(o):
    """Page du carnet du Grand Ours : prénoms manuscrits, « Élise » barré en rouge juste au-dessus de « Jules »."""
    W, H = 1024, 1365
    im = Image.new("RGB", (W, H), (236, 222, 186)); d = ImageDraw.Draw(im)
    random.seed(11)
    for _ in range(2500):
        x, y = random.randint(0, W - 1), random.randint(0, H - 1)
        v = random.randint(-10, 6)
        d.point((x, y), fill=(236 + v, 222 + v, 186 + v))
    for k in range(13):
        y = 150 + k * 92
        d.line((70, y + 18, W - 70, y + 18), fill=(170, 185, 210), width=3)
    d.line((140, 60, 140, H - 40), fill=(210, 120, 120), width=3)
    f = ImageFont.truetype(str(ROOT / "fonts" / "Caveat_700Bold.ttf"), 96)
    ink = (30, 40, 90)
    names = ["Lucas", "Manon", "Hugo", "Chloé", "Inès", "Théo", "Camille", "Élise", "Jules", "Rose", "Paul"]
    for k, n in enumerate(names):
        y = 150 + k * 92
        d.text((180, y), n, font=f, fill=ink, anchor="ls")
        if n == "Élise":
            w = d.textlength(n, font=f)
            d.line((170, y - 30, 190 + w, y - 22), fill=(200, 20, 30), width=12)
        elif n not in ("Jules", "Rose", "Paul"):
            w = d.textlength(n, font=f)
            cx = 240 + w
            d.line((cx, y - 28, cx + 18, y - 8), fill=ink, width=8)
            d.line((cx + 18, y - 8, cx + 52, y - 58), fill=ink, width=8)
    im.save(o / "carnet_page.png")
    im2 = Image.new("RGB", (W, H), (236, 222, 186)); d2 = ImageDraw.Draw(im2)
    for k in range(13):
        y = 150 + k * 92
        d2.line((70, y + 18, W - 70, y + 18), fill=(170, 185, 210), width=3)
    im2.save(o / "carnet_blank.png")


def clock_face(o):
    im = Image.new("RGB", (512, 512), (40, 30, 25)); d = ImageDraw.Draw(im)
    d.ellipse((16, 16, 496, 496), fill=(246, 242, 230), outline=(120, 80, 50), width=18)
    f = ImageFont.truetype(str(ROOT / "fonts" / "Montserrat_900Black.ttf"), 64)
    for k in range(12):
        a = math.radians(-90 + k * 30)
        x, y = 256 + 196 * math.cos(a), 256 + 196 * math.sin(a)
        if k % 3 == 0:
            d.text((256 + 178 * math.cos(a), 256 + 178 * math.sin(a)), str(12 if k == 0 else k), font=f,
                   fill=(40, 30, 30), anchor="mm")
        else:
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=(40, 30, 30))
    im.save(o / "clock_face.png")


def drawing(o):
    """Dessins d'enfant au mur de la chambre de Jules (Pompon et une maison)."""
    im = Image.new("RGB", (400, 300), (250, 248, 240)); d = ImageDraw.Draw(im)
    d.rectangle((40, 150, 180, 260), outline=(200, 60, 60), width=8)
    d.polygon([(30, 150), (110, 80), (190, 150)], outline=(200, 60, 60), width=8)
    d.ellipse((240, 150, 340, 260), outline=(110, 110, 120), width=8)
    d.ellipse((255, 60, 285, 160), outline=(110, 110, 120), width=8)
    d.ellipse((295, 60, 325, 160), outline=(110, 110, 120), width=8)
    d.ellipse((322, 6, 382, 66), fill=(250, 210, 60))
    im.save(o / "drawing1.png")
    im = Image.new("RGB", (400, 300), (240, 246, 252)); d = ImageDraw.Draw(im)
    for k in range(6):
        d.line((20 + k * 60, 280, 50 + k * 60, 200 - (k % 2) * 40), fill=(60, 150, 70), width=10)
    d.ellipse((260, 30, 360, 130), fill=(250, 200, 60))
    im.save(o / "drawing2.png")


def main():
    o = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "tex2"
    o.mkdir(parents=True, exist_ok=True)
    for name, c in HUMANS.items():
        for st in HUMAN_STATES:
            human(name, c, st, o / f"{name}_{st}.png")
    for name, c in PLUSH.items():
        for st in PLUSH_STATES:
            plush_face(name, c, st, o / f"plush_{name}_{st}.png")
        fur_texture(name, c["fur"], o / f"fur_{name}.png", seams=name == "bear")
    patch_textures(o)
    notebook_page(o)
    clock_face(o)
    drawing(o)
    print("ok")


if __name__ == "__main__":
    main()
