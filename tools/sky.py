"""Plans de ciel : l'étoile de Lino est ajoutée par programme, toujours au même endroit (juste à droite de la lune).

Usage : python sky.py SHOTS_DIR   (lit SKY_WIDE.png, SKY_CLOSE.png, SKY_DAWN.png ; écrit 01, 02, 16, 18, 35, 40)
"""
import sys, cv2, numpy as np

def moon(im, top=0.35):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    v = cv2.GaussianBlur(hsv[..., 2], (0, 0), 3)
    h = im.shape[0]
    m = (v > 200).astype(np.uint8); m[int(h * top):] = 0
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    x, y, w, hh, _ = st[i]
    return x, y, w, hh

def star(canvas, cx, cy, r, color, intensity=1.0, spikes=True):
    """Étoile scintillante : coeur + halo gaussien + 4 aigrettes. color en BGR (0-255)."""
    H, W = canvas.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d2 = ((xx - cx) ** 2 + (yy - cy) ** 2)
    glow = np.exp(-d2 / (2 * (r * 2.2) ** 2)) * 0.55 + np.exp(-d2 / (2 * (r * 0.55) ** 2)) * 1.0
    if spikes:
        ax = np.exp(-((yy - cy) ** 2) / (2 * (r * 0.12) ** 2)) * np.exp(-np.abs(xx - cx) / (r * 2.6))
        ay = np.exp(-((xx - cx) ** 2) / (2 * (r * 0.12) ** 2)) * np.exp(-np.abs(yy - cy) / (r * 2.6))
        glow += (ax + ay) * 0.8
    glow = np.clip(glow * intensity, 0, 1.4)[..., None]
    col = np.array(color, np.float32)[None, None]
    core = np.exp(-d2 / (2 * (r * 0.25) ** 2))[..., None] * intensity
    out = canvas + glow * col * 0.85 + core * 255 * 0.6
    return np.clip(out, 0, 255)

def sparkles(canvas, cx, cy, r, color, n=40, seed=3):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        a = rng.uniform(0, 2 * np.pi); d = rng.uniform(r * 0.8, r * 5)
        x, y = cx + np.cos(a) * d + d * 0.6, cy + np.sin(a) * d * 0.6 - d * 0.3
        canvas = star(canvas, x, y, rng.uniform(1.2, 3.0), color, rng.uniform(0.15, 0.5), spikes=False) if 0 <= x < canvas.shape[1] and 0 <= y < canvas.shape[0] else canvas
    return canvas

GOLD = (120, 215, 255)   # BGR
SILVER = (255, 235, 210)

def pos(im, kx=0.75, ky=0.05, top=0.35):
    x, y, w, h = moon(im, top)
    return x + w + max(w, h) * kx, y + h * (0.5 + ky), max(w, h)

def main(d):
    wide = cv2.imread(f"{d}/SKY_WIDE.png").astype(np.float32)
    close = cv2.imread(f"{d}/SKY_CLOSE.png").astype(np.float32)
    dawn = cv2.imread(f"{d}/SKY_DAWN.png")
    W = wide.shape[1]
    # 01 : vue large, petite étoile qui faiblit + indice : une 2e étoile déjà éteinte en haut à gauche
    cx, cy, ms = pos(wide.astype(np.uint8))
    im = star(wide.copy(), cx, cy, W * 0.02, GOLD, 0.75)
    gx, gy = W * 0.14, wide.shape[0] * 0.12
    im = star(im, gx, gy, W * 0.009, (140, 140, 150), 0.45, spikes=False)  # étoile morte : grise, sans éclat
    cv2.imwrite(f"{d}/01.png", im.astype(np.uint8))
    # gros plans
    cx, cy, ms = pos(close.astype(np.uint8), kx=0.22, ky=-0.12, top=0.5)
    r = W * 0.035
    cv2.imwrite(f"{d}/02.png", sparkles(star(close.copy(), cx, cy, r, GOLD, 0.45), cx, cy, r, GOLD).astype(np.uint8))
    cv2.imwrite(f"{d}/16.png", star(star(close.copy(), cx, cy, r * 1.6, GOLD, 0.35, spikes=False), cx, cy, r, GOLD, 1.05).astype(np.uint8))
    im = close.copy()
    im = star(im, cx, cy, r * 0.5, (110, 100, 100), 0.12, spikes=False)  # trace à peine visible : le vide
    cv2.imwrite(f"{d}/18.png", im.astype(np.uint8))
    # 35 : vue dans le télescope, nouvelle étoile froide argentée
    im = star(star(close.copy() * 0.85, cx, cy, r * 1.7, (255, 200, 150), 0.35, spikes=False), cx, cy, r * 1.1, SILVER, 1.15)
    H = im.shape[0]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    R = W * 0.47
    dist = np.sqrt((xx - W / 2) ** 2 + (yy - H * 0.46) ** 2)
    vign = np.clip((R - dist) / (W * 0.04), 0, 1)[..., None]
    ring = (np.exp(-((dist - R) ** 2) / (2 * (W * 0.012) ** 2)))[..., None]
    brass = np.array((60, 120, 170), np.float32)[None, None]
    im = im * vign + ring * brass * 0.9 + (1 - vign) * 8
    cv2.imwrite(f"{d}/35.png", np.clip(im, 0, 255).astype(np.uint8))
    cv2.imwrite(f"{d}/40.png", dawn)
    print("ciel ok")

if __name__ == "__main__":
    main(sys.argv[1])
