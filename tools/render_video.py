#!/usr/bin/env python3
"""Montage final : images + Ken Burns + fondus + sous-titres karaoké + texte de fin.

Entrées (dans le dossier de l'épisode) :
  shots.json, images/<id>.png|jpg, voix_work/words.json, voix_work/voix.wav
Sorties : <episode>/<nom>.mp4 et <episode>/sous_titres.srt

Le Ken Burns est calculé par transformation affine sous-pixel (pas d'arrondi
à l'entier comme le zoompan de ffmpeg) sur une image préréduite à 1,1x la
sortie : aucun tremblement, aucun agrandissement au-delà de 1:1.
Usage : render_video.py doudous_episode_01 --out video.mp4 [--placeholders] [--only 0:20]
"""
import argparse, json, math, re, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
PRE = 1.10            # marge de l'image préréduite par rapport à la sortie
XFADE = 0.30          # durée des fondus (s)
SUB_Y = 1130          # centre vertical des sous-titres (zone sûre TikTok)
SUB_SIZE = 84
SUB_MAXW = 930
HL = (255, 222, 60)   # mot prononcé : jaune
ROOT = Path(__file__).resolve().parent
FONT = str(ROOT / "fonts" / "Montserrat_900Black.ttf")
FONT_END = str(ROOT / "fonts" / "Montserrat_800ExtraBold.ttf")
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


# ---------------------------------------------------------------- sous-titres
LIGHT = {"se", "à", "de", "la", "le", "les", "un", "une", "des", "du", "mon", "ma", "sa",
         "je", "il", "ne", "que", "et", "au", "en", "vers", "par", "si", "nous", "ou", "est-ce"}


def build_chunks(words):
    chunks, cur = [], []
    for i, w in enumerate(words):
        if cur:
            prev = words[cur[-1]]
            txt = " ".join(words[k]["word"] for k in cur)
            brk = (len(cur) >= 4
                   or (len(cur) >= 2 and len(txt) + 1 + len(w["word"]) > 20)
                   or re.search(r"[.…?!»:,]$", prev["word"]) is not None
                   or w["start"] - prev["end"] > 0.35)
            if brk:
                carry = []
                punct = re.search(r"[.…?!»:,]$", prev["word"]) is not None
                if not punct and len(cur) >= 2 and words[cur[-1]]["word"].lower() in LIGHT:
                    carry = [cur.pop()]
                chunks.append(cur); cur = carry
        cur.append(i)
    if cur:
        chunks.append(cur)
    out = []
    for n, c in enumerate(chunks):
        st = words[c[0]]["start"]
        en = words[c[-1]]["end"] + 0.25
        if n + 1 < len(chunks):
            en = min(en, words[chunks[n + 1][0]]["start"])
        out.append({"idx": c, "start": st, "end": max(en, st + 0.2)})
    return out


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"


def write_srt(chunks, words, path):
    lines = []
    for n, c in enumerate(chunks, 1):
        txt = " ".join(words[k]["word"] for k in c["idx"])
        lines += [str(n), f"{srt_time(c['start'])} --> {srt_time(c['end'])}", txt, ""]
    path.write_text("\n".join(lines), encoding="utf-8")


class SubRenderer:
    def __init__(self, words):
        self.words = words
        self.font = ImageFont.truetype(FONT, SUB_SIZE)
        self.cache = {}

    def layout(self, idx):
        d = ImageDraw.Draw(Image.new("L", (1, 1)))
        space = d.textlength(" ", font=self.font)
        lines, cur, curw = [], [], 0
        for k in idx:
            ww = d.textlength(self.words[k]["word"], font=self.font)
            if cur and curw + space + ww > SUB_MAXW:
                lines.append((cur, curw)); cur, curw = [], 0
            curw = curw + (space if cur else 0) + ww
            cur.append((k, ww))
        lines.append((cur, curw))
        return lines, space

    def render(self, chunk_no, chunk, active):
        key = (chunk_no, active)
        if key in self.cache:
            return self.cache[key]
        lines, space = self.layout(chunk["idx"])
        lh = int(SUB_SIZE * 1.18)
        img = Image.new("RGBA", (W, lh * len(lines) + 60), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        y = 30
        for line, lw in lines:
            x = (W - lw) / 2
            for k, ww in line:
                col = HL if k == active else (255, 255, 255)
                d.text((x, y), self.words[k]["word"], font=self.font, fill=col,
                       stroke_width=9, stroke_fill=(0, 0, 0))
                x += ww + space
            y += lh
        # ombre douce pour la lisibilité sur fond clair
        sh = img.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.55))
        out = Image.new("RGBA", img.size, (0, 0, 0, 0))
        out.putalpha(sh)
        out = Image.alpha_composite(out, img)
        self.cache[key] = out
        return out


# ---------------------------------------------------------------- texte de fin
def render_end_text(text):
    title, rest = text.split("\n", 1)
    f1 = ImageFont.truetype(FONT, 118)
    f2 = ImageFont.truetype(FONT_END, 70)
    img = Image.new("RGBA", (W, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    emoji = None
    if "👇" in rest:
        rest = rest.replace("👇", "").rstrip()
        ef = ImageFont.truetype(EMOJI, 109)
        em = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
        ImageDraw.Draw(em).text((0, 0), "👇", font=ef, embedded_color=True)
        em = em.crop(em.getbbox()).resize((96, 96), Image.LANCZOS)
        emoji = em
    # retour à la ligne
    rest = re.sub(r" ([?!:;»])", "\u00a0\\1", rest)
    words, lines, cur = rest.split(" "), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f2) > 900 and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur)
    y = 40
    tw = d.textlength(title, font=f1)
    d.text(((W - tw) / 2, y), title, font=f1, fill=HL, stroke_width=11, stroke_fill=(0, 0, 0))
    y += 160
    for line in lines:
        lw = d.textlength(line, font=f2)
        d.text(((W - lw) / 2, y), line, font=f2, fill=(255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0))
        y += 92
    if emoji is not None:
        img.alpha_composite(emoji, ((W - 96) // 2, y + 10))
        y += 120
    img = img.crop((0, 0, W, y + 20))
    sh = img.split()[3].filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.6))
    base = Image.new("RGBA", img.size, (0, 0, 0, 0)); base.putalpha(sh)
    return Image.alpha_composite(base, img)


# ---------------------------------------------------------------- images
def load_image(ep, sid, placeholder):
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        p = ep / "images" / f"{sid}{ext}"
        if p.exists():
            im = Image.open(p).convert("RGB")
            break
    else:
        if not placeholder:
            sys.exit(f"image manquante : images/{sid}.*")
        im = Image.new("RGB", (2160, 3840))
        g = np.linspace(0, 1, 3840)[:, None, None]
        hue = (int(sid) * 37 % 255) / 255
        arr = (np.array([40 + 120 * hue, 60, 140 - 80 * hue]) * (0.4 + 0.6 * g)).astype(np.uint8)
        im = Image.fromarray(np.broadcast_to(arr, (3840, 2160, 3)).copy())
        d = ImageDraw.Draw(im)
        d.text((1080, 1300), sid, font=ImageFont.truetype(FONT, 600), fill=(255, 255, 255), anchor="mm")
        for k in range(0, 2160, 120):
            d.line([(k, 0), (k, 3840)], fill=(255, 255, 255), width=3)
    # recadrage 9:16 centré puis réduction Lanczos (jamais d'agrandissement)
    w, h = im.size
    if w / h > W / H:
        nw = int(h * W / H); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w * H / W); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    tw, th = int(round(W * PRE)), int(round(H * PRE))
    if im.size[0] < tw:
        print(f"ATTENTION : image {sid} trop petite ({im.size}), elle serait agrandie", file=sys.stderr)
    return im.resize((tw, th), Image.LANCZOS)


def kb_frame(src, motion, p):
    """p dans [0,1]. Fenêtre de recadrage (en pixels de src, flottants)."""
    sw, sh = src.size
    zmax = PRE  # fenêtre min = taille sortie (pas d'agrandissement)
    if motion == "in":
        z = 1.0 + (zmax - 1.0) * p; cx, cy = sw / 2, sh / 2
    elif motion == "out":
        z = zmax - (zmax - 1.0) * p; cx, cy = sw / 2, sh / 2
    else:
        z = 1.0 + (zmax - 1.0) * 0.75
        ww, wh = sw / z, sh / z
        mx, my = (sw - ww) / 2, (sh - wh) / 2
        cx, cy = sw / 2, sh / 2
        s = (p - 0.5) * 2  # -1 → 1
        if motion == "left":  cx += mx * s * 0.9
        if motion == "right": cx -= mx * s * 0.9
        if motion == "down":  cy += my * s * 0.9
        if motion == "up":    cy -= my * s * 0.9
    ww, wh = sw / z, sh / z
    x0, y0 = cx - ww / 2, cy - wh / 2
    a, e = ww / W, wh / H
    return src.transform((W, H), Image.AFFINE, (a, 0, x0, 0, e, y0), resample=Image.BICUBIC)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--out", default="video.mp4")
    ap.add_argument("--placeholders", action="store_true")
    ap.add_argument("--only", default=None, help="début:fin en secondes (aperçu)")
    a = ap.parse_args()
    ep = Path(a.episode)
    cfg = json.loads((ep / "shots.json").read_text(encoding="utf-8"))
    words = json.loads((ep / "voix_work" / "words.json").read_text(encoding="utf-8"))
    wav = ep / "voix_work" / "voix.wav"
    vdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(wav)]).decode())
    total = vdur + cfg.get("hold_end", 2.5)

    shots = cfg["shots"]
    starts = [0.0] + [max(0.0, words[s["word"]]["start"] - 0.12) for s in shots[1:]]
    ends = starts[1:] + [total]
    for s, st, en in zip(shots, starts, ends):
        s["start"], s["end"] = st, en

    chunks = build_chunks(words)
    write_srt(chunks, words, ep / "sous_titres.srt")
    subs = SubRenderer(words)
    end_from = words[cfg["end_text_from_word"]]["start"] - 0.1
    end_img = render_end_text(cfg["end_text"])
    end_y = 330

    t0, t1 = (0.0, total)
    if a.only:
        t0, t1 = map(float, a.only.split(":"))
    nframes = int(round((t1 - t0) * FPS))

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-ss", f"{t0}", "-i", str(wav), "-af", "apad", "-t", f"{t1 - t0:.3f}",
           "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
           "-profile:v", "high", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", "-movflags", "+faststart", str(ep / a.out)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    cache = {}

    def src(i):
        if i not in cache:
            for k in list(cache):
                if k < i - 1:
                    del cache[k]
            cache[i] = load_image(ep, shots[i]["id"], a.placeholders)
        return cache[i]

    def shot_frame(i, t):
        s = shots[i]
        st = s["start"] - (XFADE / 2 if i > 0 else 0)
        en = s["end"] + (XFADE / 2 if i + 1 < len(shots) else 0)
        p = min(1.0, max(0.0, (t - st) / (en - st)))
        return kb_frame(src(i), s["motion"], p)

    ci = 0
    for n in range(nframes):
        t = t0 + n / FPS
        i = max(k for k, s in enumerate(shots) if s["start"] <= t or k == 0)
        frame = shot_frame(i, t)
        # fondu centré sur la coupe
        if i + 1 < len(shots) and t > shots[i]["end"] - XFADE / 2:
            al = (t - (shots[i]["end"] - XFADE / 2)) / XFADE
            frame = Image.blend(frame, shot_frame(i + 1, t), min(1, al))
        elif i > 0 and t < shots[i]["start"] + XFADE / 2:
            al = (t - (shots[i]["start"] - XFADE / 2)) / XFADE
            frame = Image.blend(shot_frame(i - 1, t), frame, min(1, al))
        frame = frame.convert("RGBA")
        # texte de fin
        if t >= end_from:
            al = min(1.0, (t - end_from) / 0.4)
            e = end_img if al >= 1 else Image.fromarray(
                (np.array(end_img) * np.array([1, 1, 1, al])).astype(np.uint8))
            frame.alpha_composite(e, (0, end_y))
        # sous-titres
        while ci + 1 < len(chunks) and chunks[ci + 1]["start"] <= t:
            ci += 1
        c = chunks[ci]
        if c["start"] <= t < c["end"]:
            active = c["idx"][0]
            for k in c["idx"]:
                if words[k]["start"] <= t:
                    active = k
            sub = subs.render(ci, c, active)
            frame.alpha_composite(sub, (0, SUB_Y - sub.size[1] // 2))
        ff.stdin.write(frame.convert("RGB").tobytes())
        if n % 300 == 0:
            print(f"  {t:6.1f}/{t1:.1f} s", flush=True)
    ff.stdin.close()
    ff.wait()
    print(f"OK {ep / a.out}  durée {total:.2f} s, {len(shots)} plans, {len(chunks)} sous-titres")


if __name__ == "__main__":
    main()
