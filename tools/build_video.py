"""Montage final : images (Ken Burns sub-pixel, sans tremblement) + fondus + voix + sous-titres ASS + carte finale.

Usage : python build_video.py WORK_DIR IMAGES_DIR OUT.mp4
WORK_DIR contient timeline.json, voix_raw.wav, sous_titres.ass ; IMAGES_DIR contient 01.png … 42.png (1080x1920 ou plus grand).
"""
import sys, json, re, subprocess, unicodedata, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(__file__))
from shots import SHOTS

W, H, FPS = 1080, 1920, 30
XF = 0.4          # durée des fondus (s)
TAIL = 1.6        # carte finale tenue après la fin de la voix
FONT = "/home/user/fonts/Montserrat-900.ttf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))

def cue_times(tl):
    words = [(norm(w["w"]), w["s"]) for c in tl["chunks"] for w in c["words"]]
    seq = [w for w, _ in words]
    out, pos = [], 0
    for s in SHOTS:
        cue = [norm(x) for x in s[4].replace("…", " ").split() if norm(x)]
        for k in range(pos, len(seq)):
            if seq[k:k + len(cue)] == cue:
                out.append(words[k][1]); pos = k + 1; break
        else:
            raise SystemExit(f"cue introuvable : {s[0]} {s[4]}")
    return out

def load(path):
    """Recadrage 9:16 puis, si l'image est plus grande que 1152 px de large, réduction (INTER_AREA).
    Jamais d'agrandissement préalable : les sources font 1152x2048 (ou 1080x1920 pour les plans composés)."""
    im = cv2.imread(path, cv2.IMREAD_COLOR)
    h, w = im.shape[:2]
    tw = min(w, h * 9 / 16); th = tw * 16 / 9
    x0, y0 = (w - tw) / 2, (h - th) / 2
    im = im[int(y0):int(y0 + th), int(x0):int(x0 + tw)]
    assert im.shape[1] >= W, f"{path}: image trop petite ({im.shape[1]}px)"
    if im.shape[1] > 1152:
        im = cv2.resize(im, (1152, 2048), interpolation=cv2.INTER_AREA)
    return im

MOVES = ["in", "out", "left", "right", "up", "in", "down", "out"]

def frame(src, move, p):
    """p dans [0,1] ; easing doux ; transformation affine sub-pixel (aucun arrondi → pas de tremblement)."""
    e = p * p * (3 - 2 * p) * 0.6 + p * 0.4
    sh, sw = src.shape[:2]
    base = W / sw  # échelle pour que la largeur source = sortie
    z0, z1, dx, dy = 1.0, 1.0, 0.0, 0.0
    if move == "in": z0, z1 = 1.0, 1.06
    elif move == "out": z0, z1 = 1.06, 1.0
    else: z0 = z1 = 1.05
    z = (z0 + (z1 - z0) * e) * base
    vis_w, vis_h = W / z, H / z
    mx, my = (sw - vis_w) / 2, (sh - vis_h) / 2
    cx, cy = sw / 2, sh / 2
    if move == "left": cx += mx * (0.8 - 1.6 * e)
    if move == "right": cx += mx * (-0.8 + 1.6 * e)
    if move == "up": cy += my * (0.8 - 1.6 * e)
    if move == "down": cy += my * (-0.8 + 1.6 * e)
    M = np.array([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]], dtype=np.float64)
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_AREA if z < 0.999 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def end_card(text_lines):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, 74)
    y = 330
    for line in text_lines:
        bw = d.textlength(line, font=f)
        d.text(((W - bw) / 2, y), line, font=f, fill=(255, 255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0, 255))
        y += 100
    em = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(em).text((0, 0), "👇", font=ImageFont.truetype(EMOJI, 109), embedded_color=True)
    em = em.crop(em.getbbox()).resize((110, 110), Image.LANCZOS)
    img.alpha_composite(em, ((W - 110) // 2, y + 10))
    a = np.array(img)
    return a[..., :3][..., ::-1].astype(np.float32), (a[..., 3:4] / 255.0).astype(np.float32)

def main(work, imgdir, out):
    tl = json.load(open(work + "/timeline.json"))
    T = tl["duration"] + TAIL
    starts = cue_times(tl); starts[0] = 0.0
    ends = starts[1:] + [T]
    nfr = int(round(T * FPS))
    srcs = {}
    last_chunk = tl["chunks"][-2]  # « Dis-le-moi en commentaire. »
    card_on = last_chunk["start"] - 0.2
    card_rgb, card_a = end_card(["Partie 2 ?", "Je cours chez moi", "ou j'écoute", "la Gardienne ?"])
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "14",
                           "-pix_fmt", "yuv420p", work + "/images_only.mp4"], stdin=subprocess.PIPE)
    for n in range(nfr):
        t = n / FPS
        k = max(i for i in range(len(starts)) if starts[i] <= t + 1e-9)
        def render(i):
            if i not in srcs:
                srcs.clear() if len(srcs) > 3 else None
                srcs[i] = load(f"{imgdir}/{SHOTS[i][0]}.png")
            s0, s1 = starts[i], ends[i] + XF
            return frame(srcs[i], MOVES[i % len(MOVES)], min(1, max(0, (t - s0) / (s1 - s0)))).astype(np.float32)
        img = render(k)
        # fondu enchaîné : l'image suivante se fond par-dessus pendant XF avant son entrée
        if k + 1 < len(starts) and t > starts[k + 1] - XF:
            a = (t - (starts[k + 1] - XF)) / XF
            a = a * a * (3 - 2 * a)
            img = img * (1 - a) + render(k + 1) * a
        if t >= card_on:
            a = min(1, (t - card_on) / 0.5)
            img = img * (1 - card_a * a) + card_rgb * card_a * a
        ff.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
        if n % 300 == 0: print(f"{n}/{nfr}", flush=True)
    ff.stdin.close(); ff.wait()
    # incrustation sous-titres + voix + export final
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", work + "/images_only.mp4", "-i", work + "/voix_raw.wav",
                    "-filter_complex", f"[0:v]ass={work}/sous_titres.ass:fontsdir=/home/user/fonts[v];"
                    f"[1:a]apad=whole_dur={T:.3f},aresample=48000[a]",
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-r", "30", "-ac", "2", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{T:.3f}", out], check=True)
    json.dump([dict(id=SHOTS[i][0], start=round(starts[i], 2), end=round(ends[i], 2)) for i in range(len(SHOTS))],
              open(work + "/montage_plans.json", "w"), indent=1)
    print("ok", out)

if __name__ == "__main__":
    main(*sys.argv[1:4])
