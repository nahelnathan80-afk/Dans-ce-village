#!/usr/bin/env python3
"""Voix ElevenLabs avec timestamps + minutage mot par mot (texte = script).

1) génère toute la voix en un seul appel (/with-timestamps), garde le MP3 brut
2) reconstruit les mots du script (sans tags) avec leur début/fin
3) ajuste uniquement les silences (--target secondes) et insère un silence
   après une phrase (--insert-silence "phrase exacte=1.0")
Sorties : <out>/voix_brute.mp3, alignment.json, voix.wav, words.json
Usage : eleven_voice.py script.txt out_dir --voice ID [--model eleven_v4]
        [--target 112] [--insert-silence "Et elle s'est éteinte.=1.0"] [--reuse]
"""
import argparse, base64, difflib, json, re, subprocess, sys, wave
from pathlib import Path

import numpy as np
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from align_words import display_tokens  # noqa: E402

TAG_RE = re.compile(r"\[[a-z ]+\]\s*")


def tts(text, voice, model, out_dir):
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128"
    body = {"text": text, "model_id": model, "language_code": "fr",
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}
    r = requests.post(url, json=body, headers={"xi-api-key": "proxy-injected"}, timeout=600)
    if r.status_code != 200:
        sys.exit(f"ElevenLabs {r.status_code}: {r.text[:400]}")
    d = r.json()
    (out_dir / "voix_brute.mp3").write_bytes(base64.b64decode(d["audio_base64"]))
    d.pop("audio_base64")
    (out_dir / "alignment.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return d


def char_times(text, al):
    """Temps (début, fin) de chaque caractère du texte envoyé."""
    chars = al["characters"]
    st, en = al["character_start_times_seconds"], al["character_end_times_seconds"]
    times = [None] * len(text)
    if "".join(chars) == text:
        return list(zip(st, en))
    sm = difflib.SequenceMatcher(a=text, b="".join(chars), autojunk=False)
    for b in sm.get_matching_blocks():
        for k in range(b.size):
            times[b.a + k] = (st[b.b + k], en[b.b + k])
    return times


def script_words(text, times):
    """Mots affichables (sans tags) + temps, en suivant leur position dans le texte."""
    out = []
    for para in re.finditer(r"[^\n]+", text):
        p0 = para.start()
        clean, pos_map = [], []
        s = para.group(0)
        i = 0
        while i < len(s):
            m = TAG_RE.match(s, i)
            if m:
                i = m.end(); continue
            clean.append(s[i]); pos_map.append(p0 + i); i += 1
        clean = "".join(clean)
        cur = 0
        for tok in display_tokens(clean):
            parts = tok.replace(" ", " ").split(" ")
            first = clean.find(parts[0], cur)
            last_end = first
            c2 = first
            for pt in parts:
                c2 = clean.find(pt, c2)
                last_end = c2 + len(pt)
                c2 = last_end
            cur = last_end
            ts = [times[pos_map[k]] for k in range(first, last_end) if times[pos_map[k]]]
            letters = [times[pos_map[k]] for k in range(first, last_end)
                       if times[pos_map[k]] and clean[k].isalnum()] or ts
            out.append({"word": tok, "start": round(letters[0][0], 3), "end": round(letters[-1][1], 3)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("out")
    ap.add_argument("--voice", required=True)
    ap.add_argument("--model", default="eleven_v4")
    ap.add_argument("--target", type=float, default=None, help="durée voisée visée (s)")
    ap.add_argument("--insert-silence", action="append", default=[])
    ap.add_argument("--reuse", action="store_true", help="ne pas rappeler l'API")
    a = ap.parse_args()
    od = Path(a.out); od.mkdir(parents=True, exist_ok=True)
    text = Path(a.script).read_text(encoding="utf-8").strip()
    text = re.sub(r"\n{2,}", "\n\n", text)
    al = json.loads((od / "alignment.json").read_text()) if a.reuse else tts(text, a.voice, a.model, od)
    al = al.get("alignment") or al
    times = char_times(text, al)
    words = script_words(text, times)

    raw = od / "voix_brute.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(od / "voix_brute.mp3"),
                    "-ar", "44100", "-ac", "1", str(raw)], check=True)
    with wave.open(str(raw)) as w:
        sr = w.getframerate()
        pcm = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    dur = len(pcm) / sr

    extra = {}
    for e in a.insert_silence:
        k, v = e.rsplit("=", 1)
        extra[k.strip()] = float(v)
    # index du dernier mot de chaque phrase à rallonger
    flat = [w["word"].replace(" ", " ") for w in words]
    ins = {}
    for sent, sec in extra.items():
        toks = sent.split()
        for i in range(len(flat) - len(toks) + 1):
            if flat[i:i + len(toks)] == toks:
                ins[i + len(toks) - 1] = sec
        if not any(True for _ in ins):
            sys.exit(f"phrase introuvable : {sent}")

    gaps = [(i, words[i + 1]["start"] - words[i]["end"]) for i in range(len(words) - 1)]
    MIN = 0.30
    big = [(i, g) for i, g in gaps if g > MIN]
    k = 1.0
    if a.target:
        cur = dur + sum(ins.values())
        flex = sum(g - MIN for _, g in big)
        k = max(0.25, min(2.5, 1 + (a.target - cur) / flex)) if flex else 1.0
    print(f"durée brute {dur:.2f} s, silences longs {len(big)}, facteur pauses {k:.2f}")

    # reconstruction : on coupe/étire le milieu de chaque grand silence
    out, shifts, pos, acc = [], [], 0, 0.0
    edits = {}
    for i, g in big:
        edits[i] = MIN + (g - MIN) * k - g
    for i, sec in ins.items():
        edits[i] = edits.get(i, 0.0) + sec
    for i in sorted(edits):
        mid = int(((words[i]["end"] + words[i + 1]["start"]) / 2) * sr) if i + 1 < len(words) else len(pcm)
        out.append(pcm[pos:mid])
        delta = int(edits[i] * sr)
        if delta >= 0:
            out.append(np.zeros(delta, np.float32)); pos = mid
        else:
            pos = mid - delta  # on saute -delta échantillons de silence
        acc += delta / sr
        shifts.append((i, acc))
    out.append(pcm[pos:])
    res = np.concatenate(out)
    res = np.concatenate([np.zeros(int(0.15 * sr), np.float32), res])  # petite marge au début
    sh = 0.15
    j = 0
    for i, w in enumerate(words):
        while j < len(shifts) and shifts[j][0] < i:
            sh = 0.15 + shifts[j][1]; j += 1
        w["start"] = round(w["start"] + sh, 3); w["end"] = round(w["end"] + sh, 3)
    with wave.open(str(od / "voix.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(res, -1, 1) * 32767).astype(np.int16).tobytes())
    (od / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"voix finale {len(res)/sr:.2f} s, {len(words)} mots")


if __name__ == "__main__":
    main()
