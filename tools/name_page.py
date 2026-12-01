"""Plan 31 : écrit le prénom « Lino » à l'encre dorée sur la page de parchemin, les dernières lettres s'effaçant en poussière.

Usage : python name_page.py PAGE.png OUT.png
"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = "/home/user/fonts/DancingScript-Bold.ttf"

def clean(page):
    """Efface les pseudo-écritures générées (traits sombres fins) par inpainting : aucune lettre parasite."""
    import cv2
    a = cv2.cvtColor(np.array(page), cv2.COLOR_RGB2BGR)
    g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.medianBlur(g.astype(np.uint8), 31).astype(np.float32)
    m = ((bg - g) > 18).astype(np.uint8)
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    out = cv2.inpaint(a, m * 255, 9, cv2.INPAINT_TELEA)
    out = cv2.GaussianBlur(out, (0, 0), 0.8)
    return Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)), m.mean()

def main(src, dst):
    page = Image.open(src).convert("RGB")
    page, frac = clean(page)
    page, frac2 = clean(page)
    print(f"traits effacés : {frac*100:.1f}% puis {frac2*100:.1f}%")
    W, H = page.size
    f = ImageFont.truetype(FONT, 330)
    word = "Lino"
    # position centrée
    d0 = ImageDraw.Draw(page)
    bw = d0.textlength(word, font=f)
    x0, y0 = (W - bw) / 2, H * 0.52
    ink = Image.new("L", (W, H), 0)
    dI = ImageDraw.Draw(ink)
    x = x0
    alphas = [1.0, 1.0, 0.9, 0.7]  # L i n o : effacement progressif
    masks = []
    for ch, a in zip(word, alphas):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).text((x, y0), ch, font=f, fill=int(255 * a))
        masks.append((m, a))
        x += dI.textlength(ch, font=f)
    for m, a in masks:
        ink = Image.fromarray(np.maximum(np.array(ink), np.array(m)))
    inkA = np.array(ink).astype(np.float32) / 255.0
    rng = np.random.default_rng(7)
    # érosion granuleuse sur les lettres qui s'effacent (moitié droite du mot)
    xx = np.arange(W)[None, :].repeat(H, 0)
    fade_zone = np.clip((xx - (x0 + bw * 0.45)) / (bw * 0.55), 0, 1)
    noise = rng.random((H, W))
    inkA = inkA * (noise > fade_zone * 0.45)
    base = np.array(page).astype(np.float32)
    gold_dark = np.array([58, 32, 6], np.float32)
    glow = Image.fromarray((inkA * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
    glowA = np.array(glow).astype(np.float32)[..., None] / 255.0
    out = base * (1 - inkA[..., None]) + gold_dark * inkA[..., None]
    out = out + glowA * np.array([255, 200, 90], np.float32) * 0.35
    # poussière dorée qui s'envole des lettres effacées
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    dust = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dust)
    for _ in range(260):
        px = rng.uniform(x0 + bw * 0.5, x0 + bw * 1.15)
        py = y0 + rng.uniform(-0.6, 1.1) * 330 - (px - x0 - bw * 0.5) * rng.uniform(0.2, 0.9)
        r = rng.uniform(1.5, 5.5)
        dd.ellipse((px - r, py - r, px + r, py + r), fill=(255, 215, 120, int(rng.uniform(90, 230))))
    dust = dust.filter(ImageFilter.GaussianBlur(1.2))
    img = Image.alpha_composite(img.convert("RGBA"), dust).convert("RGB")
    img.save(dst)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
