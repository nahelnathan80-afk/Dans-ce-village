#!/usr/bin/env python3
"""Synthèse locale de la voix (Piper) à partir d'un script avec audio tags.

Les tags [whispers] [softly] [serious] [nervous] règlent le débit/volume jusqu'à
la fin du paragraphe ; [pause] ajoute un silence. Chaque phrase est synthétisée
séparément pour contrôler exactement les silences.

Sorties : <out>/voix.wav et <out>/segments.json (texte sans tags + début/fin).
Usage : make_voice.py script.txt out_dir --model voices/fr_FR-tom-medium.onnx
        [--pause-scale 1.0] [--extra-silence "Minuit.=1.0"]
"""
import argparse, json, re, wave
from pathlib import Path

import numpy as np
from piper import PiperVoice, SynthesisConfig

STYLES = {  # length_scale (plus grand = plus lent), volume
    None:       (1.12, 1.00),
    "whispers": (1.22, 0.72),
    "softly":   (1.16, 0.85),
    "serious":  (1.20, 0.97),
    "nervous":  (1.02, 0.95),
}
TAG_RE = re.compile(r"\[(\w+)\]")
SENT_RE = re.compile(r"(?<=[.?!…])(?:\s*»)?\s+(?=[^\s»])")


def split_sentences(text):
    out, start = [], 0
    for m in SENT_RE.finditer(text):
        end = m.end()
        out.append(text[start:end].strip())
        start = end
    if text[start:].strip():
        out.append(text[start:].strip())
    # rattacher un « » » isolé à la phrase précédente
    return out


def pause_for(sentence):
    s = sentence.rstrip(" »")
    if s.endswith("…"):
        return 0.55
    if s.endswith("?"):
        return 0.55
    return 0.45


def parse(script):
    segs = []
    for para in [p.strip() for p in script.split("\n\n") if p.strip()]:
        style = None
        pos = 0
        pieces = []  # (kind, value)
        for m in TAG_RE.finditer(para):
            if para[pos:m.start()].strip():
                pieces.append(("text", para[pos:m.start()].strip()))
            pieces.append(("tag", m.group(1)))
            pos = m.end()
        if para[pos:].strip():
            pieces.append(("text", para[pos:].strip()))
        for kind, val in pieces:
            if kind == "tag":
                if val == "pause":
                    if segs:
                        segs[-1]["pause"] += 0.6
                    else:
                        segs.append({"text": "", "style": None, "pause": 0.6})
                else:
                    style = val
                continue
            for s in split_sentences(val):
                segs.append({"text": s, "style": style, "pause": pause_for(s)})
        if segs:
            segs[-1]["pause"] += 0.35
    return segs


def make_checker(model_name):
    import difflib, unicodedata
    from faster_whisper import WhisperModel
    m = WhisperModel(model_name, device="cpu", compute_type="int8")

    def norm(t):
        t = t.replace("11h59", "onze heures cinquante-neuf").replace("2", "deux")
        t = unicodedata.normalize("NFD", t.lower().replace("œ", "oe"))
        return re.sub(r"[^a-z]", "", "".join(c for c in t if unicodedata.category(c) != "Mn"))

    def check(chunk, sr, text):
        x = np.interp(np.arange(0, len(chunk), sr / 16000), np.arange(len(chunk)), chunk).astype(np.float32)
        x = np.concatenate([np.zeros(8000, np.float32), x / max(1e-3, np.abs(x).max()) * 0.8, np.zeros(8000, np.float32)])
        r, _ = m.transcribe(x, language="fr", beam_size=5, condition_on_previous_text=False)
        heard = " ".join(seg.text.strip() for seg in r)
        return difflib.SequenceMatcher(a=norm(text), b=norm(heard), autojunk=False).ratio(), heard
    return check


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("out")
    ap.add_argument("--model", required=True)
    ap.add_argument("--speaker", type=int, default=None)
    ap.add_argument("--pause-scale", type=float, default=1.0)
    ap.add_argument("--speed", type=float, default=1.0, help="multiplie length_scale")
    ap.add_argument("--extra-silence", action="append", default=[],
                    help="'Texte exact de phrase=secondes' ajoute un silence après")
    ap.add_argument("--say", action="append", default=[],
                    help="'Phrase affichée=texte prononcé' (ponctuation différente pour la prosodie)")
    ap.add_argument("--verify", default=None, help="modèle Whisper pour vérifier chaque phrase (ex. medium)")
    ap.add_argument("--takes", type=int, default=4)
    ap.add_argument("--lead", type=float, default=0.3)
    ap.add_argument("--tail", type=float, default=0.5)
    a = ap.parse_args()

    extra = {}
    for e in a.extra_silence:
        k, v = e.rsplit("=", 1)
        extra[k.strip()] = float(v)

    say = {}
    for e in a.say:
        k, v = e.split("=", 1)
        say[k.strip()] = v.strip()
    checker = make_checker(a.verify) if a.verify else None
    voice = PiperVoice.load(a.model)
    sr = voice.config.sample_rate
    segs = parse(Path(a.script).read_text(encoding="utf-8"))
    audio = [np.zeros(int(a.lead * sr), dtype=np.float32)]
    t = a.lead
    out = []
    for s in segs:
        if s["text"]:
            ls, vol = STYLES.get(s["style"], STYLES[None])
            spoken = say.get(s["text"], s["text"])
            best = None
            for take, jit in enumerate([1.0, 0.97, 1.03, 1.0, 0.95, 1.05][: a.takes]):
                cfg = SynthesisConfig(speaker_id=a.speaker, length_scale=ls * a.speed * jit,
                                      volume=vol, noise_scale=0.6, noise_w_scale=0.75)
                chunk = np.concatenate([c.audio_float_array for c in voice.synthesize(spoken, syn_config=cfg)])
                # rogner les silences de bord produits par le modèle
                idx = np.where(np.abs(chunk) > 0.01)[0]
                if len(idx):
                    chunk = chunk[max(0, idx[0] - int(0.02 * sr)): idx[-1] + int(0.06 * sr)]
                if not checker:
                    best = (1.0, chunk, ""); break
                score, heard = checker(chunk, sr, s["text"])
                if best is None or score > best[0]:
                    best = (score, chunk, heard)
                if score >= 0.93:
                    break
            score, chunk, heard = best
            if checker:
                flag = "  <-- A VERIFIER" if score < 0.85 else ""
                print(f"[{score:.2f}] {s['text']}  |  {heard}{flag}", flush=True)
            dur = len(chunk) / sr
            out.append({"text": s["text"], "style": s["style"], "start": round(t, 3), "end": round(t + dur, 3)})
            audio.append(chunk.astype(np.float32))
            t += dur
        p = s["pause"] * a.pause_scale + extra.get(s["text"], 0.0)
        if s["text"] in extra:
            out[-1]["silence_after"] = extra[s["text"]]
        audio.append(np.zeros(int(p * sr), dtype=np.float32))
        t += int(p * sr) / sr
    audio.append(np.zeros(int(a.tail * sr), dtype=np.float32))
    pcm = np.concatenate(audio)
    pcm = np.clip(pcm, -1, 1)
    od = Path(a.out); od.mkdir(parents=True, exist_ok=True)
    with wave.open(str(od / "voix.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((pcm * 32767).astype(np.int16).tobytes())
    (od / "segments.json").write_text(json.dumps({"sample_rate": sr, "duration": len(pcm) / sr,
                                                  "segments": out}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"durée {len(pcm)/sr:.2f} s, {len(out)} phrases")


if __name__ == "__main__":
    main()
