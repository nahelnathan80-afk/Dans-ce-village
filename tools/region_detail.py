"""Retouche locale d'une zone d'image avec SDXL img2img (ajout d'un détail, ex. l'indice du double au fond de la ruelle).

La zone est découpée, agrandie à 1024 px pour que le modèle travaille en haute résolution, régénérée, puis réduite
et recollée avec un bord fondu : le reste de l'image n'est pas touché.
Usage : python region_detail.py IN.png OUT.png x0 y0 size "prompt" [strength] [seed]
"""
import sys, os, numpy as np, torch
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from gen_images import Gen, NEG

def main(src, dst, x0, y0, size, prompt, strength=0.6, seed=77):
    im = Image.open(src).convert("RGB")
    crop = im.crop((x0, y0, x0 + size, y0 + size)).resize((1024, 1024), Image.LANCZOS)
    G = Gen()
    c = G.compel(prompt, negative_prompt=NEG)
    g = torch.Generator().manual_seed(seed)
    out = G.i2i(image=crop, strength=strength, num_inference_steps=max(6, int(round(4 / strength))), generator=g,
                prompt_embeds=c.embeds, pooled_prompt_embeds=c.pooled_embeds,
                negative_prompt_embeds=c.negative_embeds, negative_pooled_prompt_embeds=c.negative_pooled_embeds,
                guidance_scale=2.0).images[0]
    out.save(dst.replace(".png", "_region.png"))
    small = out.resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    m = np.zeros((size, size), np.float32); b = size // 6
    m[b:-b, b:-b] = 1
    mask = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(b / 2))
    im.paste(small, (x0, y0), mask)
    im.save(dst)

if __name__ == "__main__":
    a = sys.argv
    main(a[1], a[2], int(a[3]), int(a[4]), int(a[5]), a[6], float(a[7]) if len(a) > 7 else 0.6, int(a[8]) if len(a) > 8 else 77)
