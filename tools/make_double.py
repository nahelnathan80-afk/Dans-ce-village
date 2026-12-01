"""Transforme une image de Lino en image du double : l'écharpe jaune devient grise (même garçon, trait pour trait).

Usage : python make_double.py IN.png OUT.png [x0 y0 x1 y1]  (zone optionnelle où chercher l'écharpe, en fraction 0-1)
Écrit aussi OUT_mask.png pour vérification.
"""
import sys, cv2, numpy as np

def main(src, dst, box=None, tone="grey"):
    im = cv2.imread(src)
    h, w = im.shape[:2]
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    H, S, V = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    m = ((H >= 14) & (H <= 34) & (S >= 85) & (V >= 50)).astype(np.uint8)
    if box:
        x0, y0, x1, y1 = [float(b) for b in box]
        z = np.zeros_like(m); z[int(y0*h):int(y1*h), int(x0*w):int(x1*w)] = 1; m &= z
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: raise SystemExit("aucune écharpe jaune trouvée")
    big = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    keep = (lab == big).astype(np.uint8)
    # reconstruction géodésique : on étend l'écharpe aux zones jaune-orangé ombrées qui la touchent
    loose = ((H >= 14) & (H <= 36) & (S >= 140) & (V >= 40)).astype(np.uint8)
    if box: loose &= z
    k = np.ones((3, 3), np.uint8)
    for _ in range(400):
        nk = cv2.dilate(keep, k) & loose
        nk |= keep
        if (nk == keep).all(): break
        keep = nk
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    # 2e passe : dans l'enveloppe de l'écharpe (fermeture large), on désature aussi les taches orangées restantes
    hull = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    hull = cv2.erode(hull, np.ones((5, 5), np.uint8))
    resid = hull & ((H >= 5) & (H <= 36) & (S >= 60)).astype(np.uint8)
    keep = keep | resid
    soft = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 2.0)[..., None]
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    g = gray * 0.78 + 18
    grey = np.stack([g * 1.04, g * 1.0, g * 0.96], -1)  # gris cendré légèrement froid (BGR)
    if tone == "cream":  # pour un autre personnage (ex. la mère) : écharpe crème neutre
        g2 = gray * 0.55 + 105
        grey = np.stack([g2 * 0.86, g2 * 0.95, g2 * 1.0], -1)
    out = im.astype(np.float32) * (1 - soft) + grey * soft
    cv2.imwrite(dst, np.clip(out, 0, 255).astype(np.uint8))
    cv2.imwrite(dst.replace(".png", "_mask.png"), (keep * 255))
    print(f"pixels recolorés : {keep.mean()*100:.1f}%")

if __name__ == "__main__":
    args = sys.argv[1:]
    tone = "grey"
    if "--cream" in args: args.remove("--cream"); tone = "cream"
    main(args[0], args[1], args[2:6] if len(args) > 2 else None, tone)
