"""Génération locale des images (SDXL DreamShaper Lightning, CPU) + IP-Adapter pour la cohérence des personnages.

Pipeline par image : base 768x1344 -> « hires fix » img2img à 1152x2048 (détails régénérés, pas un simple agrandissement)
-> réduction (INTER_AREA) à 1080x1920.
Usage : python gen_images.py OUT_DIR ID [ID ...]  (IDs des plans de shots.py, ou REF_LINO, REF_MERE, REF_GARDIENNE, REF_DOUBLE)
        options : --seed N  --ref CHAR=path  (référence IP-Adapter)
"""
import sys, os, time, json, argparse
import torch, numpy as np
from PIL import Image
from diffusers import StableDiffusionXLPipeline, StableDiffusionXLImg2ImgPipeline, DPMSolverMultistepScheduler
from compel import CompelForSDXL

torch.set_num_threads(4)
M = "/home/user/models/dsxl"

STYLE = ("3d animated feature film still, pixar style render, stylized cute proportions, expressive big eyes, "
         "soft volumetric lighting, highly detailed, sharp focus, masterpiece")
MOOD = {
    1: "magical cozy fairy tale night, deep blue and violet night sky, twinkling golden stars, warm golden lantern glow",
    2: "night, colder blue moonlight, deep blue and violet tones, fewer warm lights, soft long shadows, quiet uneasy atmosphere",
    3: "cold mysterious night, icy blue and violet tones, dim light, suspenseful quiet atmosphere, eerie but gentle",
}
CH = {
    "LINO": "(9 year old boy)1.2 Lino, curly brown hair, brown eyes, (bright mustard yellow knitted scarf)1.3, (plain dark blue sweater)1.1, (tiny gold star pendant necklace)0.8, brown trousers",
    "MERE": "gentle young mother, kind soft face, brown hair tied back in a low bun, long pale cream nightgown",
    "GARDIENNE": "(very old grandmother, 80 years old, wrinkled kind face)1.4, (long silver white hair in a single long braid)1.3, round wire glasses, (large flowing midnight blue cape embroidered with small golden stars)1.4",
    "DOUBLE": "9 year old boy, curly brown hair, (ash grey knitted scarf)1.4, (plain solid dark navy blue sweater without any pattern)1.4, tiny golden star pendant on a thin chain, brown trousers, (eyes with a tiny cold silver glint of starlight)1.2",
    "AMI": "9 year old boy, short ginger hair, freckles, red wool cap, green coat",
    "CHIEN": "small fluffy brown and white dog with floppy ears",
    "CHAT": "sleek black cat with big round golden eyes",
}
NEG = ("text, letters, words, watermark, signature, logo, blurry, lowres, jpeg artifacts, deformed, disfigured, bad anatomy, "
       "extra fingers, missing fingers, fused fingers, extra limbs, extra arms, mutated hands, bad hands, cross-eyed, "
       "photo, photorealistic, horror, scary, gore, ugly, duplicate, cropped head, (star inside the moon)1.3, (stars on sweater)1.4, (pattern on sweater)1.2, multiple pendants, colorful lanyard, (yellow sleeves)1.3, beige sweater")
NEG_EXTRA = {"DOUBLE": "9 year old boy, curly brown hair, (ash grey knitted scarf)1.4, (plain solid dark navy blue sweater without any pattern)1.4, tiny golden star pendant on a thin chain, brown trousers, (eyes with a tiny cold silver glint of starlight)1.2", "LINO": "(9 year old boy)1.2 Lino, curly brown hair, brown eyes, (bright mustard yellow knitted scarf)1.3, (plain dark blue sweater)1.1, (tiny gold star pendant necklace)0.8, brown trousers"}

REFS = {
    "REF_LINO": (1, ["LINO"], "character portrait, full body, standing, front view, smiling softly, plain dark blue background, studio lighting, character sheet"),
    "REF_MERE": (1, ["MERE"], "character portrait, full body, standing, front view, gentle smile, plain dark blue background, studio lighting, character sheet"),
    "REF_GARDIENNE": (1, ["GARDIENNE"], "character portrait, full body, standing, front view, holding a small brass lantern, plain dark blue background, studio lighting, character sheet"),
    "REF_DOUBLE": (3, ["DOUBLE"], "character portrait, full body, standing, front view, faint calm smile, plain dark blue background, cold lighting, character sheet"),
}

SKIES = {
    "SKY_WIDE": "wide shot, stylized 3d animated night sky, deep blue and violet gradient sky, scattered tiny twinkling golden stars, "
                "(one single thin golden crescent moon)1.4 high in the sky slightly left of center, empty dark sky around the moon, "
                "snowy mountain peaks at the bottom, cozy village roofs with warm lights far below, painterly clouds",
    "SKY_CLOSE": "(one single golden crescent moon)1.4, medium size, in the upper left part of a deep blue and violet night sky, "
                 "empty dark sky on the right of the moon, a few tiny distant stars, soft violet clouds at the bottom, stylized 3d animated film look",
    "SKY_DAWN": "wide shot, mountain horizon at the end of the night, the very first faint pale glow of dawn behind dark snowy peaks, "
                "upper sky still deep violet with a few fading stars, a sleeping mountain village with pointed roofs below, cold blue tones",
}

# Descriptions simplifiées pour le modèle local (une seule action claire, pas de mains en gros plan)
SD_OVERRIDE = {
    "12": (["MERE"], "cozy bedroom at night, the gentle mother sits on the edge of a small bed and pulls the blanket up over a sleeping (boy)1.3 with curly brown hair, a window shows the crescent moon and stars"),
    "13": ([], "extreme close-up of a small glowing golden star-shaped pendant resting on a mustard yellow knitted scarf, warm bedtime candle light, shallow depth of field"),
    "17": (["LINO"], "close-up of the (boy)1.3 at his window at night, worried wide eyes, pale flickering light on his face"),
    "20": (["MERE"], "medium shot, the mother lying in her bed under the covers just waking up, eyes half open, blinking, a candle on the nightstand, dark bedroom, cold moonlight"),
    "23": (["MERE"], "medium shot, the mother sitting up in her bed clutching her blanket to her chest, looking warily toward the open bedroom door, cold blue moonlight, dark bedroom"),
    "24": (["LINO"], "wide shot, the (boy)1.3 standing alone in the middle of an empty cobblestone street at night, dim lanterns, "
                     "(far away at the very end of the street, a tiny distant child silhouette with a grey scarf turning a corner)1.2"),
    "25": (["AMI"], "medium shot, the boy walking past in a cobblestone street at night, looking straight ahead with an indifferent blank expression, ignoring someone, cold moonlight"),
    "26": (["CHIEN"], "close-up of the dog in a cobblestone street at night, ears pulled back, wary, (growling, showing a few teeth)1.2, not wearing anything, cold moonlight"),
    "28": (["GARDIENNE"], "low angle view up a spiral stone staircase inside an old tower, the old woman stands at the top holding a lantern, waiting calmly; "
                          "(a sleek black cat with big round golden eyes sits at her feet staring directly at the viewer)1.3"),
    "31": ([], "extreme close-up of a blank page of an enormous ancient open book, (empty aged parchment, no writing)1.3, warm golden candlelight, floating golden dust particles, shallow depth of field"),
    "34": (["LINO"], "wide shot inside an observatory dome at night, a huge brass telescope pointed through the open roof slit at the starry sky, "
                     "the (boy)1.3 standing on tiptoe looking into the telescope eyepiece; (a black cat with golden eyes on a wooden shelf staring at the boy)1.2"),
    "42": (["LINO"], "(view from behind, back view)1.4, the (boy)1.3 seen from behind standing alone on the top balcony of an old stone tower, "
                     "a small figure facing the immense cold violet night sky with a crescent moon, (no hat)1.2, final lonely quiet scene"),
}

def sd_prompt(acte, chars, desc):
    who = ". ".join(CH[c] for c in chars)
    return f"{desc}. {who}. {STYLE}, {MOOD[acte]}"

class Gen:
    def __init__(self):
        self.base = StableDiffusionXLPipeline.from_pretrained(M, torch_dtype=torch.bfloat16, variant="fp16", use_safetensors=True)
        self.base.vae.config.force_upcast = False
        self.base.vae.enable_tiling()
        self.base.scheduler = DPMSolverMultistepScheduler.from_config(self.base.scheduler.config, algorithm_type="sde-dpmsolver++", use_karras_sigmas=True)
        self.i2i = StableDiffusionXLImg2ImgPipeline(**self.base.components)
        self.compel = CompelForSDXL(self.base)
        self.ip = False

    def load_ip(self):
        if self.ip: return
        from transformers import CLIPVisionModelWithProjection
        enc = CLIPVisionModelWithProjection.from_pretrained("/home/user/models/ipa/models/image_encoder", torch_dtype=torch.bfloat16)
        self.base.image_encoder = enc
        self.base.load_ip_adapter("/home/user/models/ipa", subfolder="sdxl_models", weight_name="ip-adapter-plus_sdxl_vit-h.safetensors",
                                  image_encoder_folder=None)
        self.i2i = StableDiffusionXLImg2ImgPipeline(**self.base.components)
        self.ip = True

    def run(self, prompt, seed, out, refs=None, ip_scale=0.45, steps=6, hires_strength=0.42, neg_extra=""):
        t = time.time()
        c = self.compel(prompt, negative_prompt=NEG + neg_extra)
        kw = dict(prompt_embeds=c.embeds, pooled_prompt_embeds=c.pooled_embeds,
                  negative_prompt_embeds=c.negative_embeds, negative_pooled_prompt_embeds=c.negative_pooled_embeds,
                  guidance_scale=2.0)
        if refs:
            self.load_ip(); self.base.set_ip_adapter_scale(ip_scale)
            kw["ip_adapter_image"] = refs if len(refs) == 1 else [refs]
        elif self.ip:
            self.base.set_ip_adapter_scale(0.0)
            kw["ip_adapter_image"] = Image.new("RGB", (224, 224))
        g = torch.Generator().manual_seed(seed)
        img = self.base(width=768, height=1344, num_inference_steps=steps, generator=g, **kw).images[0]
        img.save(out.replace(".png", "_base.png"))
        up = img.resize((1152, 2048), Image.LANCZOS)
        g = torch.Generator().manual_seed(seed + 1)
        if refs: self.base.set_ip_adapter_scale(ip_scale * 0.3)
        hi = self.i2i(image=up, strength=hires_strength, num_inference_steps=max(steps, int(round(3 / hires_strength))),
                      generator=g, **kw).images[0]
        hi.save(out.replace(".png", "_2k.png"))
        hi.resize((1080, 1920), Image.LANCZOS).save(out)
        print(f"{os.path.basename(out)} seed={seed} {time.time()-t:.0f}s", flush=True)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("ids", nargs="+")
    ap.add_argument("--seed", type=int, default=None); ap.add_argument("--noip", action="store_true"); ap.add_argument("--ip", type=float, default=0.25)
    a = ap.parse_args()
    sys.path.insert(0, os.path.dirname(__file__))
    from shots import SHOTS
    os.makedirs(a.out, exist_ok=True)
    G = Gen()
    refdir = "/home/user/Dans-ce-village/etoiles_episode_01/images/references"
    for id_ in a.ids:
        id_, _, sfx = id_.partition(":")
        seed = a.seed if a.seed is not None else (abs(hash(id_)) % 10**6 if False else 1234 + sum(map(ord, id_)) * 7)
        if sfx: seed += int(sfx) * 1000
        if id_ in SKIES:
            G.run(f"{SKIES[id_]}. {STYLE}", seed, f"{a.out}/{id_}.png" if not sfx else f"{a.out}/{id_}_{sfx}.png",
                  neg_extra=", (milky way)1.4, astrophotography, nebula, animal, cat, person, character, sun, (stars near the moon)1.2, (full moon)1.3, (two moons)1.4, ring, eclipse")
            continue
        if id_ in REFS:
            acte, chars, desc = REFS[id_]
            G.run(sd_prompt(acte, chars, desc), seed, f"{a.out}/{id_}.png" if not sfx else f"{a.out}/{id_}_{sfx}.png",
                  neg_extra="".join(NEG_EXTRA.get(c, "") for c in chars))
            continue
        s = next(x for x in SHOTS if x[0] == id_)
        sid, acte, plan, chars, cue, desc, _ = s
        if sid in SD_OVERRIDE: chars, desc = SD_OVERRIDE[sid]
        double = "DOUBLE" in chars
        if double:  # généré comme Lino puis écharpe recolorée en gris (même garçon trait pour trait)
            chars = ["LINO" if c == "DOUBLE" else c for c in chars]
            desc = desc.replace("the double", "the boy").replace("The double", "The boy")
        planw = {"large": "wide shot", "moyen": "medium shot", "gros plan": "close-up shot"}[plan]
        prompt = sd_prompt(acte, chars, f"{planw}, {desc}")
        main_chars = [c for c in chars if c in ("LINO", "MERE", "GARDIENNE", "DOUBLE")]
        refs = None
        if not a.noip and len(main_chars) == 1 and os.path.exists(f"{refdir}/REF_{main_chars[0]}.png"):
            refs = [Image.open(f"{refdir}/REF_{main_chars[0]}.png").convert("RGB")]
        neg = "" if "DOUBLE" in chars and "LINO" in chars else "".join(NEG_EXTRA.get(c, "") for c in chars)
        if not chars and not any(k in desc for k in ("children", "child")): neg += ", (animal, cat, dog, person, character)1.3"
        outp = f"{a.out}/{sid}.png" if not sfx else f"{a.out}/{sid}_{sfx}.png"
        G.run(prompt, seed, outp, refs=refs, neg_extra=neg, ip_scale=a.ip)
        if double:
            import shutil, subprocess
            shutil.copy(outp, outp.replace(".png", "_lino.png"))
            subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "make_double.py"), outp.replace(".png", "_lino.png"), outp])
