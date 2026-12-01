"""Plan 31 : écrit le prénom « Lino » à l'encre dorée sur la page de parchemin, les dernières lettres s'effaçant en poussière.

Usage : python name_page.py PAGE.png OUT.png
"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = "/home/user/fonts/DancingScript-Bold.ttf"

def main(src, dst):
    page = Image.open(src).convert("RGB")
    W, H = page.size
    f = ImageFont.truetype(FONT, 330)
    word = "Lino"
    # position centrée
    d0 = ImageDraw.Draw(page)
    bw = d0.textlength(word, font=f)
    x0, y0 = (W - bw) / 2, H * 0.40
    ink = Image.new("L", (W, H), 0)
    dI = ImageDraw.Draw(ink)
    x = x0
    alphas = [1.0, 0.95, 0.55, 0.22]  # L i n o : effacement progressif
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
    inkA = inkA * (noise > fade_zone * 0.75)
    base = np.array(page).astype(np.float32)
    gold_dark = np.array([120, 78, 20], np.float32)
    glow = Image.fromarray((inkA * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
    glowA = np.array(glow).astype(np.float32)[..., None] / 255.0
    out = base * (1 - inkA[..., None] * 0.92) + gold_dark * inkA[..., None] * 0.92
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
