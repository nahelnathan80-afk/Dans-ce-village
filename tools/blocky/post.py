#!/usr/bin/env python3
"""Montage façon TikTok « jeu en blocs » à partir des images rendues par Blender.

- bandeau en haut (ex. « ÉTOILE : ALLUMÉE » puis « ÉTOILE : ÉTEINTE » en rouge)
- sous-titres 1 à 2 mots, blanc contour noir, mot prononcé doré
- flash blanc aux changements de plan, léger halo (bloom) sur les lumières
- voix seule (pas de musique), H.264 CRF 18 slow, 30 i/s, AAC 192 kbps

Usage : post.py config.json
config : frames_dir, words, voice, t0, t1, cuts (secondes), banner [[t, texte, style]], out, srt
"""
import json, re, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = str(ROOT / "fonts" / "Montserrat_900Black.ttf")
W, H, FPS = 1080, 1920, 30
GOLD = (255, 196, 40)


def chunks_1_2(words):
    out, cur = [], []
    for i, w in enumerate(words):
        if cur:
            prev = words[cur[-1]]
            txt = " ".join(words[k]["word"] for k in cur) + " " + w["word"]
            if (len(cur) >= 2 or len(txt) > 15 or re.search(r"[.…?!»:,]$", prev["word"])
                    or w["start"] - prev["end"] > 0.3):
                out.append(cur); cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    res = []
    for n, c in enumerate(out):
        st = words[c[0]]["start"]; en = words[c[-1]]["end"] + 0.2
        if n + 1 < len(out):
            en = min(en, words[out[n + 1][0]]["start"])
        res.append({"idx": c, "start": st, "end": en})
    return res


def srt_time(t):
    ms = int(round(max(t, 0) * 1000))
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"


class Subs:
    def __init__(self, words, size=96):
        self.w = words; self.f = ImageFont.truetype(FONT, size); self.cache = {}; self.size = size

    def img(self, ci, ch, active):
        key = (ci, active)
        if key in self.cache:
            return self.cache[key]
        d = ImageDraw.Draw(Image.new("L", (1, 1)))
        sp = d.textlength(" ", font=self.f)
        ws = [(k, d.textlength(self.w[k]["word"], font=self.f)) for k in ch["idx"]]
        tw = sum(x for _, x in ws) + sp * (len(ws) - 1)
        scale = min(1.0, 960 / tw)
        f = self.f if scale >= 1 else ImageFont.truetype(FONT, int(self.size * scale))
        if scale < 1:
            ws = [(k, d.textlength(self.w[k]["word"], font=f)) for k in ch["idx"]]
            sp = d.textlength(" ", font=f); tw = sum(x for _, x in ws) + sp * (len(ws) - 1)
        im = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
        x = (W - tw) / 2
        for k, ww in ws:
            dr.text((x, 40), self.w[k]["word"], font=f, fill=GOLD if k == active else (255, 255, 255),
                    stroke_width=10, stroke_fill=(0, 0, 0))
            x += ww + sp
        sh = im.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.5))
        base = Image.new("RGBA", im.size, (0, 0, 0, 0)); base.putalpha(sh)
        out = Image.alpha_composite(base, im)
        self.cache[key] = out
        return out


def banner(text, style):
    f = ImageFont.truetype(FONT, 62)
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    tw = d.textlength(text, font=f)
    w, h = int(tw + 150), 104
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    fill = {"blue": (22, 38, 92), "red": (214, 34, 40), "gold": (200, 140, 20)}[style]
    dr.rounded_rectangle((10, 10, 10 + w, 10 + h), 52, fill=fill, outline=(255, 255, 255), width=6)
    # icône étoile
    cx, cy, R, r = 68, 10 + h // 2, 30, 13
    import math
    pts = [(cx + (R if k % 2 == 0 else r) * math.cos(-math.pi / 2 + k * math.pi / 5),
            cy + (R if k % 2 == 0 else r) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    dr.polygon(pts, fill=(255, 255, 255) if style != "red" else (255, 255, 255))
    dr.text((115, 10 + h // 2), text, font=f, fill=(255, 255, 255), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    return im


def bloom(img):
    a = np.asarray(img).astype(np.float32)
    lum = a.mean(axis=2, keepdims=True)
    mask = np.clip((lum - 170) / 85, 0, 1) * a
    small = Image.fromarray(mask.astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
    g1 = np.asarray(small.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)).astype(np.float32)
    g2 = np.asarray(small.filter(ImageFilter.GaussianBlur(18)).resize((W, H), Image.BILINEAR)).astype(np.float32)
    return Image.fromarray(np.clip(a + 0.55 * g1 + 0.45 * g2, 0, 255).astype(np.uint8))


def main():
    cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    t0, t1 = cfg["t0"], cfg["t1"]
    words = [w for w in json.loads(Path(cfg["words"]).read_text(encoding="utf-8"))
             if t0 - 0.05 <= w["start"] < t1]
    for w in words:
        w["start"] -= t0; w["end"] -= t0
    chunks = chunks_1_2(words)
    srt = []
    for n, c in enumerate(chunks, 1):
        srt += [str(n), f"{srt_time(c['start'])} --> {srt_time(c['end'])}",
                " ".join(words[k]["word"] for k in c["idx"]), ""]
    Path(cfg["srt"]).write_text("\n".join(srt), encoding="utf-8")
    subs = Subs(words)
    cuts = [c - t0 for c in cfg.get("cuts", [])]
    banners = [(t - t0, banner(txt, st)) for t, txt, st in cfg.get("banner", [])]
    fd = Path(cfg["frames_dir"])
    n = int(round((t1 - t0) * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-ss", str(t0), "-t", f"{t1 - t0:.3f}", "-i", cfg["voice"],
           "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", "-af", "apad", "-shortest",
           "-movflags", "+faststart", cfg["out"]]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    ci = 0
    for i in range(n):
        t = i / FPS
        p = fd / f"f{i + 1:04d}.png"
        if not p.exists():
            p = sorted(fd.glob("f*.png"))[-1]
        fr = bloom(Image.open(p).convert("RGB"))
        # flash blanc autour des coupes
        for c in cuts:
            dt = t - c
            if -0.14 <= dt <= 0.2:
                a = 0.85 * (1 - (abs(dt) / (0.14 if dt < 0 else 0.2)))
                fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 255, 255)), max(0, a))
        fr = fr.convert("RGBA")
        cur = [b for bt, b in banners if bt <= t]
        if cur:
            b = cur[-1]
            fr.alpha_composite(b, ((W - b.size[0]) // 2, 200))
        while ci + 1 < len(chunks) and chunks[ci + 1]["start"] <= t:
            ci += 1
        c = chunks[ci] if chunks else None
        if c and c["start"] <= t < c["end"]:
            act = max((k for k in c["idx"] if words[k]["start"] <= t), default=c["idx"][0])
            s = subs.img(ci, c, act)
            fr.alpha_composite(s, (0, 1120 - s.size[1] // 2))
        ff.stdin.write(fr.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    print("OK", cfg["out"])


if __name__ == "__main__":
    main()
