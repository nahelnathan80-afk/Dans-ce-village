#!/usr/bin/env python3
"""Génération des images avec l'API Google Gemini (modèle image le plus avancé dispo).

1) refs : fiches de référence des personnages (images/ref_J.png, ref_P.png, ref_O.png)
2) shots : chaque plan, avec les fiches des personnages présents passées en référence

La clé est ajoutée par le proxy de l'environnement (en-tête x-goog-api-key).
Usage :
  gen_images.py EP refs            # les 3 fiches
  gen_images.py EP shots [ids...]  # tous les plans ou seulement certains
  gen_images.py EP models          # liste des modèles image disponibles
Options : --model, --size 4K|2K, --force
"""
import argparse, base64, json, os, re, sys, time
from pathlib import Path

import requests

API = "https://generativelanguage.googleapis.com/v1beta"
HDR = {"x-goog-api-key": os.environ.get("GEMINI_API_KEY", "proxy-injected"),
       "Content-Type": "application/json"}


def list_image_models():
    r = requests.get(f"{API}/models?pageSize=1000", headers=HDR, timeout=60)
    r.raise_for_status()
    names = [m["name"].split("/")[-1] for m in r.json().get("models", [])
             if "generateContent" in m.get("supportedGenerationMethods", [])]
    return [n for n in names if "image" in n and "imagen" not in n]


def best_model():
    ms = list_image_models()

    def score(n):
        v = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)", n)[:1]] or [0]
        return (v[0], "pro" in n, "preview" not in n)
    ms.sort(key=score, reverse=True)
    if not ms:
        sys.exit("aucun modèle image Gemini disponible")
    return ms[0]


def generate(model, prompt, refs, size, out, retries=3):
    parts = [{"text": prompt}]
    for p in refs:
        parts.append({"inline_data": {"mime_type": "image/png",
                                      "data": base64.b64encode(Path(p).read_bytes()).decode()}})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["IMAGE"],
                                 "imageConfig": {"aspectRatio": "9:16", "imageSize": size}}}
    for k in range(retries):
        r = requests.post(f"{API}/models/{model}:generateContent", headers=HDR, json=body, timeout=600)
        if r.status_code == 200:
            for c in r.json().get("candidates", []):
                for part in c.get("content", {}).get("parts", []):
                    d = part.get("inline_data") or part.get("inlineData")
                    if d:
                        Path(out).write_bytes(base64.b64decode(d["data"]))
                        return True
            print("  pas d'image dans la réponse :", json.dumps(r.json())[:300])
        else:
            print(f"  HTTP {r.status_code} : {r.text[:300]}")
            if r.status_code in (400, 401, 403):
                return False
        time.sleep(5 * (k + 1))
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("what", choices=["refs", "shots", "models"])
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--model", default=None)
    ap.add_argument("--size", default="4K")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    if a.what == "models":
        print("\n".join(list_image_models())); return
    ep = Path(a.episode)
    cfg = json.loads((ep / "prompts.json").read_text(encoding="utf-8"))
    img = ep / "images"; img.mkdir(exist_ok=True)
    model = a.model or best_model()
    print("modèle :", model)
    jobs = []
    if a.what == "refs":
        for c in (a.ids or ["J", "P", "O"]):
            prompt = f"{cfg['refs'][c]} {cfg['style']} {cfg['characters'][c]}"
            jobs.append((img / f"ref_{c}.png", prompt, []))
    else:
        for s in cfg["shots"]:
            if a.ids and s["id"] not in a.ids:
                continue
            chars = " ".join(cfg["characters"][c] for c in s["chars"])
            refs = [img / f"ref_{c}.png" for c in s["chars"]]
            missing = [str(r) for r in refs if not r.exists()]
            if missing:
                sys.exit(f"références manquantes : {missing}")
            note = (" Use the attached reference images to keep the characters exactly identical "
                    "(same face, hair, pajamas, same plush design, button on the LEFT eye)." if refs else "")
            prompt = (f"{cfg['style']} {cfg['ambiances'][s['ambiance']]} Shot: {s['desc']} {chars}{note}")
            jobs.append((img / f"{s['id']}.png", prompt, refs))
    for out, prompt, refs in jobs:
        if out.exists() and not a.force:
            print("déjà là :", out.name); continue
        t = time.time()
        ok = generate(model, prompt, refs, a.size, out)
        print(f"{'OK ' if ok else 'ÉCHEC'} {out.name} ({time.time()-t:.0f} s)", flush=True)


if __name__ == "__main__":
    main()
