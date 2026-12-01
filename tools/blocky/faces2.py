#!/usr/bin/env python3
"""Visages peints pour tous les personnages (style jeu en blocs). Une PNG par (personnage, expression).

Usage : faces2.py out_dir
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

S = 512
DARK = (40, 25, 20)

CHARS = {
    "lino":   dict(skin=(236, 190, 150), iris=(120, 75, 40), brow=(70, 40, 20)),
    "double": dict(skin=(228, 186, 152), iris=(120, 140, 170), brow=(70, 40, 20), glint="star"),
    "mother": dict(skin=(240, 198, 162), iris=(70, 120, 80), brow=(90, 55, 30), lashes=True, lips=(200, 90, 100)),
    "keeper": dict(skin=(232, 196, 170), iris=(70, 90, 140), brow=(205, 205, 215), glasses=True, wrinkles=True),
    "friend": dict(skin=(190, 135, 95), iris=(60, 40, 25), brow=(40, 25, 15)),
    "girl":   dict(skin=(245, 205, 170), iris=(70, 110, 170), brow=(150, 90, 40), lashes=True),
    "baby":   dict(skin=(250, 210, 180), iris=(90, 120, 170), brow=(220, 180, 140), baby=True),
    "kid2":   dict(skin=(225, 175, 135), iris=(60, 110, 60), brow=(40, 30, 20)),
    "cat":    dict(skin=(30, 30, 36), iris=(250, 200, 40), brow=None, animal="cat"),
    "dog":    dict(skin=(214, 180, 130), iris=(70, 45, 25), brow=(160, 120, 80), animal="dog"),
}
STATES = ["neutral", "blink", "talk", "up", "up_blink", "up_talk", "worried", "worried_blink",
          "smile", "blank", "shock", "kiss", "growl", "sleep"]


def star(d, cx, cy, R, r, fill, n=4):
    pts = [(cx + (R if k % 2 == 0 else r) * math.cos(-math.pi / 2 + k * math.pi / n),
            cy + (R if k % 2 == 0 else r) * math.sin(-math.pi / 2 + k * math.pi / n)) for k in range(2 * n)]
    d.polygon(pts, fill=fill)


def face(c, state, out):
    im = Image.new("RGB", (S, S), c["skin"])
    d = ImageDraw.Draw(im)
    animal = c.get("animal")
    baby = c.get("baby")
    up = state.startswith("up")
    worried = state.startswith("worried") or state == "shock"
    blink = state.endswith("blink") or state == "sleep"
    blank = state == "blank"
    ex, ey = (150, 362), 238
    er = 74 if not baby else 60
    if animal == "cat":
        ex, ey, er = (160, 352), 230, 62
    py = -24 if up else 0
    outline = (240, 240, 240) if animal == "cat" else DARK
    for x in ex:
        if blink:
            d.arc((x - 52, ey - 30, x + 52, ey + 34), 20, 160, fill=outline, width=14)
            if c.get("lashes"):
                for k in (-1, 0, 1):
                    d.line((x + k * 30, ey + 28, x + k * 36, ey + 44), fill=DARK, width=7)
            continue
        r = er + (10 if state == "shock" else 6 if worried else 0)
        white = c["iris"] if animal == "cat" else (250, 250, 250)
        d.ellipse((x - r, ey - r, x + r, ey + r), fill=white, outline=outline, width=8)
        if animal == "cat":
            d.ellipse((x - 9, ey - 48, x + 9, ey + 48), fill=(10, 10, 10))
            d.ellipse((x - 24, ey - 34, x - 10, ey - 20), fill=(255, 255, 255))
            continue
        ir = 40 if not worried else 30
        if blank:
            ir = 30
        d.ellipse((x - ir, ey + py - ir, x + ir, ey + py + ir), fill=c["iris"])
        pr = 20 if not worried else 12
        if blank:
            pr = 9
        d.ellipse((x - pr, ey + py - pr, x + pr, ey + py + pr), fill=(15, 10, 10))
        if c.get("glint") == "star":
            star(d, x + 14, ey + py - 14, 22, 6, (255, 255, 235))
        elif not blank:
            d.ellipse((x - 26, ey + py - 30, x - 8, ey + py - 12), fill=(255, 255, 255))
        if c.get("lashes"):
            for k in (-1, 0, 1):
                a = math.radians(-90 + k * 35)
                x0, y0 = x + r * math.cos(a) * 0.9, ey + r * math.sin(a) * 0.9
                d.line((x0, y0, x0 + 22 * math.cos(a), y0 + 22 * math.sin(a)), fill=DARK, width=7)
    if c.get("glasses"):
        for x in ex:
            d.ellipse((x - 92, ey - 92, x + 92, ey + 92), outline=(205, 160, 50), width=12)
        d.line((ex[0] + 92, ey - 10, ex[1] - 92, ey - 10), fill=(205, 160, 50), width=10)
    # sourcils
    if c.get("brow"):
        for k, x in enumerate(ex):
            sgn = -1 if k == 0 else 1
            yb = ey - (112 if c.get("glasses") else 100)
            if worried:
                p = [(x - 55, yb - 5 - 22 * sgn), (x + 55, yb - 5 + 22 * sgn)]
            elif state == "growl":
                p = [(x - 55, yb + 20 * sgn), (x + 55, yb - 20 * sgn)]
            elif up:
                p = [(x - 55, yb - 18), (x + 55, yb - 18)]
            elif blank:
                p = [(x - 55, yb), (x + 55, yb)]
            else:
                p = [(x - 55, yb), (x + 55, yb - 4)]
            d.line(p, fill=c["brow"], width=20 if not baby else 10, joint="curve")
    if c.get("wrinkles"):
        for x in ex:
            for k in range(2):
                d.arc((x - 70, ey + 70 + k * 16, x + 70, ey + 120 + k * 16), 200, 340, fill=(190, 150, 130), width=5)
        d.arc((170, 60, 342, 120), 200, 340, fill=(190, 150, 130), width=6)
    # joues
    if not animal and not blank:
        for x in (92, 420):
            d.ellipse((x - 34, 338, x + 34, 372), fill=(235, 140, 140) if not baby else (245, 150, 150))
    # bouche / museau
    mx, my = 256, 405
    mc = c.get("lips", (110, 30, 35))
    if animal == "cat":
        d.polygon([(mx - 20, my - 40), (mx + 20, my - 40), (mx, my - 18)], fill=(240, 150, 170))
        d.arc((mx - 40, my - 30, mx, my + 6), 0, 180, fill=(240, 240, 240), width=6)
        d.arc((mx, my - 30, mx + 40, my + 6), 0, 180, fill=(240, 240, 240), width=6)
        for s in (-1, 1):
            for k in (-1, 0, 1):
                d.line((mx + s * 70, my - 20 + k * 14, mx + s * 170, my - 30 + k * 26), fill=(220, 220, 220), width=4)
        im.save(out); return
    if animal == "dog":
        d.ellipse((mx - 46, my - 70, mx + 46, my - 20), fill=(30, 20, 20))
        if state == "growl":
            d.rounded_rectangle((mx - 90, my, mx + 90, my + 50), 14, fill=(60, 20, 25))
            for k in range(7):
                x0 = mx - 84 + k * 24
                d.polygon([(x0, my + 2), (x0 + 20, my + 2), (x0 + 10, my + 24)], fill=(250, 250, 240))
        else:
            d.arc((mx - 50, my - 26, mx, my + 20), 0, 180, fill=DARK, width=8)
            d.arc((mx, my - 26, mx + 50, my + 20), 0, 180, fill=DARK, width=8)
        im.save(out); return
    if state.endswith("talk"):
        d.rounded_rectangle((mx - 42, my - 24, mx + 42, my + 34), 26, fill=(110, 30, 35))
        d.rounded_rectangle((mx - 26, my + 12, mx + 26, my + 30), 10, fill=(230, 110, 120))
    elif state == "shock":
        d.ellipse((mx - 34, my - 26, mx + 34, my + 40), fill=(110, 30, 35))
    elif worried or state == "kiss":
        d.ellipse((mx - 22, my - 16, mx + 22, my + 24), fill=mc if state == "kiss" else (110, 30, 35))
    elif blank:
        d.line((mx - 40, my, mx + 40, my), fill=mc, width=10)
    elif state == "smile":
        d.arc((mx - 60, my - 60, mx + 60, my + 34), 20, 160, fill=mc, width=14)
    elif state == "sleep":
        d.arc((mx - 30, my - 20, mx + 30, my + 14), 30, 150, fill=mc, width=8)
    else:
        d.arc((mx - 46, my - 40, mx + 46, my + 22), 25, 155, fill=mc, width=12)
    im.save(out)


def main():
    o = Path(sys.argv[1]); o.mkdir(parents=True, exist_ok=True)
    for name, c in CHARS.items():
        for st in STATES:
            face(c, st, o / f"{name}_{st}.png")
    print("ok", len(CHARS) * len(STATES))


if __name__ == "__main__":
    main()


def extra_textures(o):
    """Cape étoilée, pages du livre, parchemin."""
    import random
    random.seed(4)
    im = Image.new("RGB", (1024, 1024), (20, 28, 70)); d = ImageDraw.Draw(im)
    for _ in range(90):
        x, y = random.randint(0, 1023), random.randint(0, 1023)
        star(d, x, y, random.randint(10, 22), 5, (235, 190, 70), n=5)
    im.save(o / "cape.png")
    pg = Image.new("RGB", (1024, 1024), (238, 224, 190)); d = ImageDraw.Draw(pg)
    for k in range(18):  # lignes de « prénoms » illisibles (gribouillis)
        y = 80 + k * 50
        x = 90
        while x < 900:
            w = random.randint(40, 110)
            d.line((x, y, x + w, y + random.randint(-3, 3)), fill=(80, 60, 50), width=6)
            x += w + random.randint(20, 40)
    pg.save(o / "page_names.png")
    Image.new("RGB", (512, 512), (240, 228, 196)).save(o / "page_blank.png")


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "extra":
    extra_textures(Path(sys.argv[1]))
