"""Enregistre la voix off → voix/<id>.js (extraits MP3 embarqués, lus hors ligne par index.html).

Moteur principal : Chatterbox multilingue (Resemble AI, licence MIT) — voix naturelles, expressives.
Chaque personnage a sa voix : une courte référence générée avec Piper (voix libres) donne le timbre,
Chatterbox fait le jeu d'acteur. Chaque phrase est réécoutée par reconnaissance vocale (Whisper) :
si un mot manque, on régénère (3 essais) ; en dernier recours, on garde la version Piper.

Usage :
  uv venv -p 3.11 env && uv pip install -p env/bin/python chatterbox-tts piper-tts faster-whisper "setuptools<81"
  node tools/list-units.js > units.json
  env/bin/python tools/gen-voice.py units.json <dossier_des_modeles_piper> [e2 e3 …]
  ENGINE=piper … : version rapide (Piper seul, quelques minutes), en attendant la version Chatterbox
Modèles Piper : https://huggingface.co/rhasspy/piper-voices (fr_FR-siwis/tom/upmc/mls-medium)
"""
import json, sys, os, re, wave, base64, hashlib, subprocess, tempfile, difflib, unicodedata, time
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
units_file, models = sys.argv[1], sys.argv[2]
only = set(sys.argv[3:])
CACHE = os.path.join(ROOT, "tools", ".cache-voix")
REFS = os.path.join(ROOT, "tools", "voix-ref")
os.makedirs(CACHE, exist_ok=True); os.makedirs(REFS, exist_ok=True)

# Distribution : timbre de référence Piper (modèle, locuteur) + jeu Chatterbox (expressivité, guidage)
CAST = {
    "plume":   (("fr_FR-siwis-medium", None), 0.55, 0.5),   # le hibou narrateur
    "lea":     (("fr_FR-upmc-medium", 0), 0.65, 0.45),      # Léa, 19 ans
    "karim":   (("fr_FR-tom-medium", None), 0.65, 0.45),    # Karim
    "agent":   (("fr_FR-mls-medium", 6), 0.45, 0.5),        # l'agent de police
    "client":  (("fr_FR-upmc-medium", 1), 0.6, 0.45),       # le client
    "juge":    (("fr_FR-mls-medium", 25), 0.45, 0.5),       # la juge
    "noe":     (("fr_FR-mls-medium", 90), 0.7, 0.45),       # Noé, 16 ans
    "vendeur": (("fr_FR-mls-medium", 84), 0.55, 0.5),       # le vendeur du camion
    "ines":    (("fr_FR-mls-medium", 43), 0.55, 0.5),       # Inès, tutrice de stage à Bruxelles
    "boulanger": (("fr_FR-mls-medium", 65), 0.6, 0.45),     # le boulanger
}
ENGINE = os.environ.get("ENGINE", "chatterbox")
REF_TEXT = ("Bonjour à tous ! Aujourd'hui, on va parler d'un sujet vraiment passionnant. "
            "Écoute bien, parce que c'est important, et tu vas voir que c'est plus simple qu'il n'y paraît.")

# Corrections de prononciation (le texte affiché ne change pas)
PRON = [
    (r"\bfood trucks?\b", "foude treuk"), (r"Croc'Truck", "Croque treuk"), (r"\bwraps?\b", "rape"),
    (r"(\d+) h (\d+)", r"\1 heures \2"), (r"B\.U\.T\. G\.E\.A\.", "bé u té, gé e a"), (r"\bBUT GEA\b", "bé u té, gé e a"),
    (r"T\.V\.A\.", "té vé a"), (r"\bTVA\b", "té vé a"), (r"S\.A\.S\.", "èss a èss"), (r"\bSAS\b", "èss a èss"),
    (r"S\.A\.R\.L\.", "èss a èr èl"), (r"\bSARL\b", "èss a èr èl"), (r"\bSMIC\b", "smic"),
    (r"\bG, I, O, C\b", "gé, i, o, cé"), (r"\bC, A, F\b", "cé, a, èf"), (r"\bCAF\b", "caf"),
    (r"deux C, deux S", "deux cé, deux èss"), (r"≠", " différent de "), (r"…", "..."),
    (r"\bCEDH\b", "cé e dé ache"), (r"\bCJUE\b", "cé ji u e"), (r"\bUE\b", "u e"), (r"\bONU\b", "o enne u"),
    (r"\bCECA\b", "céka"), (r"\bCEE\b", "cé e e"), (r"\bDDHC\b", "dé dé ache cé"), (r"\bBCE\b", "bé cé e"),
    (r"\bC\. civ\.", "du Code civil"), (r"\bart\. ", "article "), (r"\bVe République", "cinquième République"),
    (r"\b1er\b", "premier"), (r"\b2nd\b", "second"), (r"(\d) %", r"\1 pour cent"), (r"(\d) €", r"\1 euros"),
]
def pron(t):
    for a, b in PRON: t = re.sub(a, b, t)
    return t

FX = "highpass=f=70,acompressor=threshold=-22dB:ratio=3:attack=5:release=90,loudnorm=I=-16:TP=-1.5:LRA=7"
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse"

def wav_write(path, a, sr):
    a = np.clip(a, -1, 1); pcm = (a * 32767).astype(np.int16).tobytes()
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm)
def ff(args): subprocess.run(["ffmpeg", "-loglevel", "error", "-y"] + args, check=True)
def load_f32(path):
    out = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype=np.float32)

# ---------- Piper (références + secours) ----------
from piper import PiperVoice, SynthesisConfig
_pv = {}
def piper(model, spk, text, length=1.0):
    if model not in _pv: _pv[model] = PiperVoice.load(os.path.join(models, model + ".onnx"))
    cfg = SynthesisConfig(speaker_id=spk, length_scale=length, noise_scale=0.7, noise_w_scale=0.8)
    pcm, rate = b"", 22050
    for k, ch in enumerate(_pv[model].synthesize(text, syn_config=cfg)):
        rate = ch.sample_rate
        if k: pcm += b"\0\0" * int(rate * 0.28)
        pcm += ch.audio_int16_bytes
    return np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768, rate
def ref_for(who):
    p = os.path.join(REFS, who + ".wav")
    if not os.path.exists(p):
        (model, spk), _, _ = CAST[who]
        a, sr = piper(model, spk, REF_TEXT); wav_write(p, a, sr)
    return p

# ---------- Chatterbox + contrôle Whisper ----------
_cb = _asr = None
def cb():
    global _cb
    if _cb is None:
        import torch; torch.set_num_threads(int(os.environ.get("THREADS", "4")))
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        _cb = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
        # accélération CPU : transformeur quantifié en int8 (≈ ×1,5) et décodeur en 5 étapes (au lieu de 10)
        _cb.t3.tfmr = torch.ao.quantization.quantize_dynamic(_cb.t3.tfmr, {torch.nn.Linear}, dtype=torch.qint8)
        import functools; _cb.s3gen.inference = functools.partial(_cb.s3gen.inference, n_cfm_timesteps=5)
    return _cb
_conds = {}
def use_voice(who, exa):   # la référence de chaque personnage n'est analysée qu'une fois
    m = cb()
    if (who, exa) not in _conds:
        m.prepare_conditionals(ref_for(who), exaggeration=exa); _conds[(who, exa)] = m.conds
    m.conds = _conds[(who, exa)]
def asr():
    global _asr
    if _asr is None:
        from faster_whisper import WhisperModel
        _asr = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", "4")))
    return _asr
def words(t):
    t = unicodedata.normalize("NFD", t.lower()); t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", t)
def score(audio, sr, text):
    a16 = np.interp(np.arange(0, len(audio), sr / 16000), np.arange(len(audio)), audio).astype(np.float32)
    segs, _ = asr().transcribe(a16, language="fr", beam_size=1)
    hyp = " ".join(s.text for s in segs)
    return difflib.SequenceMatcher(None, words(text), words(hyp)).ratio(), hyp

def sentences(t):
    parts = [p for p in re.split(r"(?<=[.!?…:])\s+", t.strip()) if p]
    out = []
    for p in parts:   # fusionne les morceaux trop courts
        if out and (len(p) < 14 or len(out[-1]) < 14): out[-1] += " " + p
        else: out.append(p)
    return out

def synth_sentence(who, disp, spoken):
    _, exa, cfg = CAST.get(who, CAST["plume"])
    best = None
    for attempt in range(3):
        use_voice(who, exa)
        w = cb().generate(spoken, language_id="fr", exaggeration=exa, cfg_weight=cfg, temperature=0.8)
        a = w.squeeze(0).numpy(); sr = cb().sr
        s, h = score(a, sr, disp)
        dur_ok = len(a) / sr < max(3.0, len(spoken) / 7)      # pas de délire interminable
        if best is None or (dur_ok, s) > (best[3], best[0]): best = (s, a, sr, dur_ok, h)
        if s >= 0.8 and dur_ok: break
    return best

stats = {"cb": 0, "piper": 0}
def synth(who, text):
    tag = "cb3" if ENGINE == "chatterbox" else "pp1"
    key = hashlib.sha1(json.dumps([tag, who, CAST.get(who, CAST["plume"]), pron(text)]).encode()).hexdigest()[:16]
    mp3 = os.path.join(CACHE, key + ".mp3")
    if not os.path.exists(mp3) and ENGINE == "piper":   # version rapide
        (model, spk), _, _ = CAST.get(who, CAST["plume"])
        a, sr = piper(model, spk, pron(text), 1.05)
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f: tmp = f.name
        wav_write(tmp, np.concatenate([np.zeros(int(sr * 0.05), np.float32), a, np.zeros(int(sr * 0.12), np.float32)]), sr)
        ff(["-i", tmp, "-af", FX, "-ac", "1", "-ar", "22050", "-b:a", "48k", mp3]); os.unlink(tmp)
    if not os.path.exists(mp3):
        chunks = []
        for sent in sentences(text):
            sp = pron(sent)
            s, a, sr, dur_ok, hyp = synth_sentence(who, sent, sp)
            if s < 0.6 or not dur_ok:      # secours : Piper
                (model, spk), _, _ = CAST.get(who, CAST["plume"])
                a, sr = piper(model, spk, sp, 1.05); stats["piper"] += 1
                print(f"   ⚠️ secours Piper ({s:.2f}) : {sent[:60]} → {hyp[:60]}", flush=True)
            else: stats["cb"] += 1
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f: tmp = f.name
            wav_write(tmp, a, sr); trimmed = tmp + ".t.wav"; ff(["-i", tmp, "-af", TRIM, "-ar", "24000", trimmed])
            chunks.append(load_f32(trimmed)); os.unlink(tmp); os.unlink(trimmed)
        sr = 24000; gap = np.zeros(int(sr * 0.3), np.float32); parts = [np.zeros(int(sr * 0.05), np.float32)]
        for k, c in enumerate(chunks): parts += ([gap] if k else []) + [c]
        full = np.concatenate(parts + [np.zeros(int(sr * 0.15), np.float32)])
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f: tmp = f.name
        wav_write(tmp, full, sr)
        ff(["-i", tmp, "-af", FX, "-ac", "1", "-ar", "22050", "-b:a", "48k", mp3]); os.unlink(tmp)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3], capture_output=True, text=True).stdout)
    return mp3, dur

units = json.load(open(units_file))
os.makedirs(os.path.join(ROOT, "voix"), exist_ok=True)
for fid, lst in units.items():
    if only and fid not in only: continue
    entries, total, t0 = {}, 0, time.time()
    for n, u in enumerate(lst):
        mp3, dur = synth(u["who"], u["text"])
        entries[u["k"]] = ["data:audio/mpeg;base64," + base64.b64encode(open(mp3, "rb").read()).decode(), round(dur, 2)]
        total += dur
        if n % 10 == 9: print(f"  {fid} : {n + 1}/{len(lst)} ({time.time() - t0:.0f} s)", flush=True)
    out = os.path.join(ROOT, "voix", fid + ".js")
    with open(out, "w") as f:
        f.write("/* Voix générées par tools/gen-voice.py (%s, licences libres) — %d phrases, %.0f s */\n" % ("Chatterbox + Piper" if ENGINE == "chatterbox" else "Piper, version rapide", len(entries), total))
        f.write("Object.assign(window.VOIX = window.VOIX || {}, " + json.dumps(entries, separators=(",", ":")) + ");\n")
    print(f"{fid}: {len(entries)} phrases, {total/60:.1f} min, {os.path.getsize(out)/1e6:.1f} Mo · {stats}", flush=True)
