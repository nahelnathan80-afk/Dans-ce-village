"""Enregistre la voix off avec Piper (voix neuronales libres, hors ligne) → voix/<id>.js
Usage :
  python3 -m venv .venv && .venv/bin/pip install piper-tts
  node tools/list-units.js > /tmp/units.json
  .venv/bin/python tools/gen-voice.py /tmp/units.json <dossier_des_modeles_piper>
Modèles : https://huggingface.co/rhasspy/piper-voices (fr_FR-siwis-medium, fr_FR-tom-medium, fr_FR-upmc-medium)
"""
import json, sys, os, re, io, wave, base64, hashlib, subprocess, tempfile
from piper import PiperVoice, SynthesisConfig

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
units_file, models = sys.argv[1], sys.argv[2]
CACHE = os.path.join(ROOT, "tools", ".cache-voix")
os.makedirs(CACHE, exist_ok=True)

# Distribution des voix : (modèle, locuteur, vitesse : >1 = plus lent, expressivité)
CAST = {
    "plume":  ("fr_FR-siwis-medium", None, 1.08, 0.70),
    "lea":    ("fr_FR-upmc-medium", 0, 0.98, 0.75),    # jessica
    "karim":  ("fr_FR-tom-medium", None, 0.95, 0.75),
    "agent":  ("fr_FR-upmc-medium", 1, 1.05, 0.60),    # pierre
    "client": ("fr_FR-upmc-medium", 1, 0.95, 0.75),
    "juge":   ("fr_FR-siwis-medium", None, 1.10, 0.60),
}
# Corrections de prononciation (le texte affiché ne change pas)
PRON = [
    (r"\bfood truck\b", "foude treuk"), (r"Croc'Truck", "Croque treuk"), (r"\bwrap\b", "rape"),
    (r"(\d+) h (\d+)", r"\1 heures \2"), (r"B\.U\.T\. G\.E\.A\.", "bé u té, gé e a"),
    (r"T\.V\.A\.", "té vé a"), (r"S\.A\.S\.", "èss a èss"), (r"S\.A\.R\.L\.", "èss a èr èl"),
    (r"\bG, I, O, C\b", "gé, i, o, cé"), (r"\bC, A, F\b", "cé, a, èf"), (r"\bCAF\b", "caf"),
    (r"deux C, deux S", "deux cé, deux èss"), (r"≠", " différent de "), (r"…", "..."),
]
def pron(t):
    for a, b in PRON: t = re.sub(a, b, t)
    return t

voices = {}
def voice(name):
    if name not in voices: voices[name] = PiperVoice.load(os.path.join(models, name + ".onnx"))
    return voices[name]

# même volume pour tous les personnages + voix un peu plus « radio »
FX = "highpass=f=70,acompressor=threshold=-22dB:ratio=3:attack=5:release=90,loudnorm=I=-16:TP=-1.5:LRA=7"

def synth(who, text):
    model, spk, length, noise = CAST.get(who, CAST["plume"])
    key = hashlib.sha1(json.dumps([model, spk, length, noise, pron(text), "v2"]).encode()).hexdigest()[:16]
    mp3 = os.path.join(CACHE, key + ".mp3")
    if not os.path.exists(mp3):
        v = voice(model); cfg = SynthesisConfig(speaker_id=spk, length_scale=length, noise_scale=noise, noise_w_scale=0.8)
        pcm, rate = b"", 22050
        for k, chunk in enumerate(v.synthesize(pron(text), syn_config=cfg)):   # une phrase par morceau
            rate = chunk.sample_rate
            if k: pcm += b"\0\0" * int(rate * 0.28)                            # petite pause entre les phrases
            pcm += chunk.audio_int16_bytes
        pcm = b"\0\0" * int(rate * 0.05) + pcm + b"\0\0" * int(rate * 0.12)
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            with wave.open(f, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)
            wav = f.name
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", FX, "-ac", "1", "-ar", "22050", "-b:a", "48k", mp3], check=True)
        os.unlink(wav)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3], capture_output=True, text=True).stdout)
    return mp3, dur

units = json.load(open(units_file))
os.makedirs(os.path.join(ROOT, "voix"), exist_ok=True)
for fid, lst in units.items():
    entries, total = {}, 0
    for u in lst:
        mp3, dur = synth(u["who"], u["text"])
        entries[u["k"]] = ["data:audio/mpeg;base64," + base64.b64encode(open(mp3, "rb").read()).decode(), round(dur, 2)]
        total += dur
    out = os.path.join(ROOT, "voix", fid + ".js")
    with open(out, "w") as f:
        f.write("/* Voix studio générées par tools/gen-voice.py (Piper, voix libres) — %d phrases, %.0f s */\n" % (len(entries), total))
        f.write("Object.assign(window.VOIX = window.VOIX || {}, " + json.dumps(entries, separators=(",", ":")) + ");\n")
    print(f"{fid}: {len(entries)} phrases, {total/60:.1f} min, {os.path.getsize(out)/1e6:.1f} Mo")
