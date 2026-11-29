#!/usr/bin/env python3
"""Minutage mot par mot : le TEXTE vient du script, seul le TEMPS vient de Whisper.

Pour chaque phrase de segments.json, on transcrit l'extrait audio avec
faster-whisper (word_timestamps) puis on aligne les mots du script sur les mots
reconnus (difflib). Les mots non appariés sont interpolés dans la phrase.
Sortie : words.json + rapport des phrases mal prononcées (contrôle qualité).
Usage : align_words.py voix_work_dir [--model medium]
"""
import argparse, difflib, json, re, unicodedata, wave
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w.replace("œ", "oe"))


def display_tokens(text):
    """Mots affichables : la ponctuation isolée («, », :, ?) est collée au voisin,
    avec espace insécable (typographie française)."""
    raw = text.split()
    toks = []
    pending_open = ""
    for r in raw:
        if r == "«":
            pending_open = "« "
            continue
        if r in ("»", ":", "?", "!", ";") and toks:
            toks[-1] += " " + r
            continue
        toks.append(pending_open + r)
        pending_open = ""
    return toks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("--model", default="medium")
    a = ap.parse_args()
    wd = Path(a.workdir)
    seg = json.loads((wd / "segments.json").read_text(encoding="utf-8"))
    with wave.open(str(wd / "voix.wav")) as w:
        sr = w.getframerate()
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    # resample 16 kHz pour whisper
    idx = np.arange(0, len(pcm), sr / 16000)
    pcm16 = np.interp(idx, np.arange(len(pcm)), pcm).astype(np.float32)
    model = WhisperModel(a.model, device="cpu", compute_type="int8")

    words_out, report = [], []
    for s in seg["segments"]:
        toks = display_tokens(s["text"])
        a0, a1 = s["start"] - 0.05, s["end"] + 0.05
        clip = pcm16[int(max(0, a0) * 16000): int(a1 * 16000)]
        res, _ = model.transcribe(clip, language="fr", word_timestamps=True, beam_size=5,
                                  vad_filter=False, condition_on_previous_text=False)
        hyp = [w for r in res for w in (r.words or [])]
        # alignement au niveau des caractères (Whisper découpe « j'ai » en « j » + « 'ai »)
        tchars, towner = [], []
        for i, t in enumerate(toks):
            for c in norm(t):
                tchars.append(c); towner.append(i)
        hchars, howner = [], []
        for j, w in enumerate(hyp):
            for c in norm(w.word):
                hchars.append(c); howner.append(j)
        times = [None] * len(toks)
        sm = difflib.SequenceMatcher(a=tchars, b=hchars, autojunk=False)
        hits = {}
        for blk in sm.get_matching_blocks():
            for k in range(blk.size):
                hits.setdefault(towner[blk.a + k], set()).add(howner[blk.b + k])
        base = max(a0, 0)
        for i, js in hits.items():
            if len(js) and sum(len(norm(toks[i])) for _ in [0]) > 0:
                times[i] = (base + min(hyp[j].start for j in js), base + max(hyp[j].end for j in js))
        # interpolation des trous, bornée à la phrase
        n = len(toks)
        known = [(i, t) for i, t in enumerate(times) if t]
        if not known:
            L = sum(len(t) for t in toks)
            c = s["start"]
            for i, t in enumerate(toks):
                d = (s["end"] - s["start"]) * len(t) / L
                times[i] = (c, c + d); c += d
        else:
            for i in range(n):
                if times[i]:
                    continue
                prev = max([k for k, _ in known if k < i], default=None)
                nxt = min([k for k, _ in known if k > i], default=None)
                lo = times[prev][1] if prev is not None else s["start"]
                hi = times[nxt][0] if nxt is not None else s["end"]
                j0 = prev + 1 if prev is not None else 0
                j1 = nxt if nxt is not None else n
                span = toks[j0:j1]
                L = sum(len(t) for t in span) or 1
                off = sum(len(t) for t in toks[j0:i])
                times[i] = (lo + (hi - lo) * off / L, lo + (hi - lo) * (off + len(toks[i])) / L)
        for t, (st, en) in zip(toks, times):
            st = min(max(st, s["start"]), s["end"]); en = min(max(en, st + 0.05), s["end"] + 0.05)
            words_out.append({"word": t, "start": round(st, 3), "end": round(en, 3)})
        ratio = sm.ratio()
        report.append({"text": s["text"], "heard": " ".join(w.word.strip() for w in hyp), "match": round(ratio, 2)})
    # monotonie
    for i in range(1, len(words_out)):
        if words_out[i]["start"] < words_out[i - 1]["start"]:
            words_out[i]["start"] = words_out[i - 1]["start"]
    (wd / "words.json").write_text(json.dumps(words_out, ensure_ascii=False, indent=1), encoding="utf-8")
    (wd / "alignment_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    bad = [r for r in report if r["match"] < 0.85]
    print(f"{len(words_out)} mots ; phrases à vérifier : {len(bad)}")
    for r in bad:
        print(f"  [{r['match']}] script: {r['text']}\n         entendu: {r['heard']}")


if __name__ == "__main__":
    main()
