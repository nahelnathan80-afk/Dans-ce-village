#!/usr/bin/env python3
"""Visages peints (style jeu en blocs) : une texture PNG par expression.

Usage : faces.py out_dir [--iris R,G,B] [--skin R,G,B] [--prefix lino]
Expressions : neutral, blink, talk, up, up_blink, up_talk, worried, worried_blink, grin
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

S = 512


def face(state, skin, iris, brow, out):
    im = Image.new("RGB", (S, S), skin)
    d = ImageDraw.Draw(im)
    up = state.startswith("up")
    worried = state.startswith("worried")
    blink = state.endswith("blink")
    ex, ey, er = (150, 362), 238, 74
    py = -24 if up else 0
    for x in ex:
        if blink:
            d.arc((x - 52, ey - 30, x + 52, ey + 34), 20, 160, fill=(40, 25, 20), width=14)
            continue
        r = er + (8 if worried else 0)
        d.ellipse((x - r, ey - r, x + r, ey + r), fill=(250, 250, 250), outline=(40, 25, 20), width=8)
        ir = 40 if not worried else 30
        d.ellipse((x - ir, ey + py - ir, x + ir, ey + py + ir), fill=iris)
        pr = 20 if not worried else 13
        d.ellipse((x - pr, ey + py - pr, x + pr, ey + py + pr), fill=(15, 10, 10))
        d.ellipse((x - 26, ey + py - 30, x - 8, ey + py - 12), fill=(255, 255, 255))
    # sourcils
    for k, x in enumerate(ex):
        sgn = -1 if k == 0 else 1
        if worried:
            p = [(x - 55, ey - 105 - 22 * sgn), (x + 55, ey - 105 + 22 * sgn)]
        elif up:
            p = [(x - 55, ey - 118), (x + 55, ey - 118)]
        else:
            p = [(x - 55, ey - 100), (x + 55, ey - 104)]
        d.line(p, fill=brow, width=20, joint="curve")
    # joues
    for x in (92, 420):
        d.ellipse((x - 34, 338, x + 34, 372), fill=tuple(int(c * 0.82 + 255 * 0.0) for c in (240, 150, 150)))
    # bouche
    mx, my = 256, 400
    if state.endswith("talk"):
        d.rounded_rectangle((mx - 42, my - 24, mx + 42, my + 34), 26, fill=(110, 30, 35))
        d.rounded_rectangle((mx - 26, my + 12, mx + 26, my + 30), 10, fill=(230, 110, 120))
    elif worried:
        d.ellipse((mx - 22, my - 16, mx + 22, my + 24), fill=(110, 30, 35))
    elif state == "grin":
        d.rounded_rectangle((mx - 110, my - 30, mx + 110, my + 36), 18, fill=(30, 15, 15))
        for k in range(9):
            x0 = mx - 104 + k * 23
            d.rectangle((x0, my - 26, x0 + 19, my + 2), fill=(245, 245, 235))
            d.rectangle((x0, my + 6, x0 + 19, my + 32), fill=(245, 245, 235))
    else:
        d.arc((mx - 46, my - 40, mx + 46, my + 22), 25, 155, fill=(110, 30, 35), width=12)
    im.save(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--prefix", default="lino")
    ap.add_argument("--skin", default="236,190,150")
    ap.add_argument("--iris", default="120,75,40")
    ap.add_argument("--brow", default="70,40,20")
    a = ap.parse_args()
    o = Path(a.out); o.mkdir(parents=True, exist_ok=True)
    t = lambda s: tuple(int(x) for x in s.split(","))
    for st in ["neutral", "blink", "talk", "up", "up_blink", "up_talk", "worried", "worried_blink", "grin"]:
        face(st, t(a.skin), t(a.iris), t(a.brow), o / f"{a.prefix}_{st}.png")
    print("ok")


if __name__ == "__main__":
    main()
