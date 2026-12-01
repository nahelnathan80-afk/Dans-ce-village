#!/usr/bin/env python3
"""Montage façon TikTok « jeu en blocs » à partir des images rendues par Blender.

- bandeau en haut (ex. « ÉTOILE : ALLUMÉE » puis « ÉTOILE : ÉTEINTE » en rouge)
- sous-titres 1 à 2 mots, blanc contour noir, mot prononcé doré
- flash blanc aux changements de plan, léger halo (bloom) sur les lumières
- voix seule (pas de musique), H.264 CRF 18 slow, 30 i/s, AAC 192 kbps

Usage : post.py config.json
config : frames_dir, words, voice, t0, t1, cuts (secondes, flash blanc), banner [[t, texte, style]], out, srt
          frame_pattern (défaut f{i+1:04d}.png ; « g » = g{t*30:05d}.png), rewind [t0, t1],
          name_fade {t0, t1, fade_from, fade_to, text, x, y, size, angle}, scope [[t0, t1]], end_text {t, text}
"""
import json, re, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = str(ROOT / "fonts" / "Montserrat_900Black.ttf")
W, H, FPS = 1080, 1920, 30
GOLD = (255, 196, 40)
SCOPE = REWIND = END = None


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


def banner(text, style, icon="star"):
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
    if icon == "moon":  # croissant de lune
        dr.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(255, 255, 255))
        dr.ellipse((cx - R + 16, cy - R - 6, cx + R + 16, cy + R - 6), fill=fill)
    else:
        dr.polygon(pts, fill=(255, 255, 255))
    dr.text((115, 10 + h // 2), text, font=f, fill=(255, 255, 255), anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    return im


def end_card(text):
    sys.path.insert(0, str(ROOT))
    from render_video import render_end_text
    return render_end_text(text)


def rewind_label():
    f = ImageFont.truetype(FONT, 54)
    im = Image.new("RGBA", (420, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(2):
        x0 = 14 + k * 34
        d.polygon([(x0 + 34, 18), (x0 + 34, 72), (x0, 45)], fill=(255, 255, 255))
    d.text((96, 45), "RETOUR", font=f, fill=(255, 255, 255), anchor="lm", stroke_width=4, stroke_fill=(0, 0, 0))
    return im


def vhs(fr, strength):
    """Petit effet de rembobinage : bandes décalées + lignes de bruit."""
    a = np.asarray(fr).copy()
    rng = np.random.default_rng(int(strength * 1000))
    for _ in range(int(6 * strength) + 2):
        y = rng.integers(0, H - 40); h = rng.integers(8, 40); dx = int(rng.integers(-40, 40) * strength)
        a[y:y + h] = np.roll(a[y:y + h], dx, axis=1)
    a = a.astype(np.int16)
    a[::4] = np.clip(a[::4] * 0.85, 0, 255)
    a[:, :, 0] = np.roll(a[:, :, 0], int(6 * strength), axis=1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def scope_mask():
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse((W / 2 - 470, H / 2 - 470 - 120, W / 2 + 470, H / 2 + 470 - 120), fill=255)
    return m.filter(ImageFilter.GaussianBlur(10))


def name_layer(cfg, t):
    """Prénom manuscrit qui s'efface lettre après lettre (de la fin vers le début)."""
    f = ImageFont.truetype(str(ROOT / "fonts" / "Caveat_700Bold.ttf"), cfg.get("size", 150))
    text = cfg["text"]
    n = len(text)
    a0, a1 = cfg["fade_from"], cfg["fade_to"]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = cfg["x"]
    for k, ch in enumerate(text):
        # dernière lettre d'abord
        kk = n - 1 - k
        s0 = a0 + (a1 - a0) * kk / n
        s1 = a0 + (a1 - a0) * (kk + 1) / n
        al = 1.0 if t < s0 else 0.0 if t > s1 else 1 - (t - s0) / (s1 - s0)
        w = d.textlength(ch, font=f)
        if al > 0:
            d.text((x, cfg["y"]), ch, font=f, fill=(70, 45, 35, int(255 * al)), anchor="ls")
        x += w
    if cfg.get("angle"):
        im = im.rotate(cfg["angle"], center=(cfg["x"], cfg["y"]), resample=Image.BICUBIC)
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
    banners = [(t - t0, banner(txt, st, cfg.get("banner_icon", "star"))) for t, txt, st in cfg.get("banner", [])]
    fd = Path(cfg["frames_dir"])
    global SCOPE, REWIND, END
    SCOPE = scope_mask()
    REWIND = rewind_label()
    END = (cfg["end_text"]["t"], end_card(cfg["end_text"]["text"])) if cfg.get("end_text") else None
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
        if cfg.get("frame_pattern") == "g":
            g = int(round(t0 * FPS)) + i
            p = fd / f"g{g:05d}.png"
            if not p.exists():
                cands = sorted(fd.glob("g*.png"))
                p = max([c for c in cands if int(c.stem[1:]) <= g] or cands[:1])
        else:
            p = fd / f"f{i + 1:04d}.png"
            if not p.exists():
                p = sorted(fd.glob("f*.png"))[-1]
        fr = bloom(Image.open(p).convert("RGB"))
        ta = t + t0  # temps absolu (voix)
        nf = cfg.get("name_fade")
        if nf and nf["t0"] <= ta < nf["t1"]:
            fr = fr.convert("RGBA"); fr.alpha_composite(name_layer(nf, ta)); fr = fr.convert("RGB")
        for a_, b_ in cfg.get("scope", []):
            if a_ <= ta < b_:
                blk = Image.new("RGB", (W, H), (0, 0, 0))
                fr = Image.composite(fr, blk, SCOPE)
        rw = cfg.get("rewind")
        if rw and rw[0] <= ta < rw[1]:
            fr = vhs(fr, max(0.2, 1 - (ta - rw[0]) / (rw[1] - rw[0])))
        # flash blanc autour des coupes
        for c in cuts:
            dt = t - c
            if -0.14 <= dt <= 0.2:
                a = 0.85 * (1 - (abs(dt) / (0.14 if dt < 0 else 0.2)))
                fr = Image.blend(fr, Image.new("RGB", (W, H), (255, 255, 255)), max(0, a))
        fr = fr.convert("RGBA")
        cur = [b for bt, b in banners if bt <= t]
        if rw and rw[0] <= ta < rw[1]:
            fr.alpha_composite(REWIND, (40, 330))
        if END and ta >= END[0]:
            al = min(1.0, (ta - END[0]) / 0.4)
            e = END[1] if al >= 1 else Image.fromarray((np.array(END[1]) * np.array([1, 1, 1, al])).astype(np.uint8))
            fr.alpha_composite(e, (0, 300))
            cur = []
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
