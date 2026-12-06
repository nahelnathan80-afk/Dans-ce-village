"""Synthèse XTTS-v2 locale (licence CPML acceptée par l'utilisateur : usage non commercial).
Usage : xtts_say.py <modèle_dir> <locuteur|liste> <sortie.wav> <texte> [vitesse]"""
import sys
import time
import wave

import numpy as np
import torch
from TTS.tts.configs.xtts_config import XttsConfig
from TTS.tts.models.xtts import Xtts

mdir, spk, out, texte = sys.argv[1:5]
vit = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
cfg = XttsConfig()
cfg.load_json(f"{mdir}/config.json")
m = Xtts.init_from_config(cfg)
m.load_checkpoint(cfg, checkpoint_dir=mdir, eval=True)
if spk == "liste":
    print(list(m.speaker_manager.speakers.keys()))
    sys.exit()
d = m.speaker_manager.speakers[spk]
t0 = time.time()
r = m.inference(texte, "fr", d["gpt_cond_latent"], d["speaker_embedding"], temperature=0.65, speed=vit,
                enable_text_splitting=True)
a = (np.clip(np.asarray(r["wav"]), -1, 1) * 32767).astype(np.int16)
with wave.open(out, "wb") as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(24000)
    f.writeframes(a.tobytes())
print(f"ok {len(a) / 24000:.2f}s en {time.time() - t0:.1f}s")
