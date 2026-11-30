"""Narration locale XTTS-v2 (voix « Damien Black ») phrase par phrase + alignement mot à mot.

Usage : python narrate.py script_corrige.txt OUT_DIR
Produit OUT_DIR/chunks/*.wav, OUT_DIR/chunks.json (texte, style, pause, mots horodatés relatifs).
Les audio tags ne sont jamais lus : ils fixent le style (vitesse/volume) et les pauses.
"""
import re, sys, json, os, difflib, unicodedata
import numpy as np, soundfile as sf, torch, librosa

SPEAKER = "Damien Black"
STYLE = {  # vitesse XTTS, gain dB appliqué au montage
    "normal": dict(speed=1.0, gain=0.0),
    "whispers": dict(speed=0.9, gain=-4.0),
    "softly": dict(speed=0.93, gain=-2.0),
    "serious": dict(speed=0.92, gain=0.0),
    "nervous": dict(speed=1.08, gain=0.0),
}
P_SENT, P_ELL, P_PARA, P_TAG = 0.35, 0.45, 0.65, 0.8

def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))

def parse(path):
    chunks = []
    for para in open(path, encoding="utf-8").read().strip().split("\n\n"):
        style = "normal"
        for tok in re.split(r"(\[[a-z ]+\])", para.strip()):
            tok = tok.strip()
            if not tok: continue
            m = re.fullmatch(r"\[([a-z ]+)\]", tok)
            if m:
                tag = m.group(1)
                if tag == "pause":
                    if chunks: chunks[-1]["pause"] = max(chunks[-1]["pause"], P_TAG)
                else: style = tag
                continue
            # découpe en phrases (… . ? ! éventuellement suivis de »)
            parts = re.findall(r".+?(?:…|[.?!])(?:\s*»)?(?=\s|$)|.+$", tok)
            for p in parts:
                p = p.strip()
                if not p: continue
                pause = P_ELL if p.endswith("…") else P_SENT
                chunks.append(dict(text=p, style=style, pause=pause))
        if chunks: chunks[-1]["pause"] = max(chunks[-1]["pause"], P_PARA)
    # 1 s de silence total après l'extinction de l'étoile
    for c in chunks:
        if c["text"] == "Et elle s'est éteinte.": c["pause"] = 1.0; c["choc"] = True
    chunks[-1]["pause"] = 0.4
    return chunks

def tts_text(t):
    t = t.replace("«", "").replace("»", "").replace("Hautelune", "Haute-lune").replace("…", "...").replace("partie 2", "partie deux")
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\s+([,.?!:])", r"\1", t)
    return t

def main(script, out):
    os.makedirs(out + "/chunks", exist_ok=True)
    from TTS.tts.configs.xtts_config import XttsConfig
    from TTS.tts.models.xtts import Xtts
    from faster_whisper import WhisperModel
    M = "/home/user/models/xtts"
    cfg = XttsConfig(); cfg.load_json(M + "/config.json")
    model = Xtts.init_from_config(cfg); model.load_checkpoint(cfg, checkpoint_dir=M, eval=True)
    torch.set_num_threads(4)
    spk = model.speaker_manager.speakers[SPEAKER]
    wm = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", download_root="/home/user/models/whisper")
    chunks = parse(script)
    for i, c in enumerate(chunks):
        words = c["text"].replace("«", " ").replace("»", " ").split()
        words = [w for w in words if norm(w)]
        target = [norm(w) for w in words]
        best = None
        for attempt in range(6):
            torch.manual_seed(1000 + i * 17 + attempt)
            o = model.inference(tts_text(c["text"]), "fr", spk["gpt_cond_latent"], spk["speaker_embedding"],
                                temperature=0.65, speed=STYLE[c["style"]]["speed"], enable_text_splitting=False)
            wav = np.asarray(o["wav"], dtype=np.float32)
            a16 = librosa.resample(wav, orig_sr=24000, target_sr=16000)
            segs, _ = wm.transcribe(a16, language="fr", word_timestamps=True, beam_size=5,
                                    initial_prompt=c["text"].replace("«", "").replace("»", ""))
            hw = [w for s in segs for w in s.words]
            hyp = [norm(w.word) for w in hw]
            ratio = difflib.SequenceMatcher(None, "".join(target), "".join(hyp)).ratio()
            dur = len(wav) / 24000
            maxdur = 0.12 * len(c["text"]) / STYLE[c["style"]]["speed"] + 1.2
            score = ratio - (0.5 if dur > maxdur else 0)
            print(f"[{i:02d}] try{attempt} ratio={ratio:.2f} dur={dur:.2f}/{maxdur:.1f} | {' '.join(hyp)}", flush=True)
            if best is None or score > best[0]: best = (score, wav, hw, ratio)
            if ratio >= 0.93 and dur <= maxdur: break
        score, wav, hw, ratio = best
        # coupe les silences de début/fin
        nz = np.where(np.abs(wav) > 0.01)[0]
        s0, s1 = max(0, nz[0] - 1200), min(len(wav), nz[-1] + 2400)
        wav = wav[s0:s1]; off = s0 / 24000
        sf.write(f"{out}/chunks/{i:02d}.wav", wav, 24000)
        # alignement mots du script <-> mots Whisper
        hyp = [norm(w.word) for w in hw]
        times = [None] * len(words)
        sm = difflib.SequenceMatcher(None, target, hyp, autojunk=False)
        for a, b, n in sm.get_matching_blocks():
            for k in range(n): times[a + k] = (hw[b + k].start - off, hw[b + k].end - off)
        for op, a1, a2, b1, b2 in sm.get_opcodes():
            if op == "replace" and b2 > b1:  # répartit proportionnellement
                st, en = hw[b1].start - off, hw[b2 - 1].end - off
                L = sum(len(target[k]) for k in range(a1, a2)) or 1; t = st
                for k in range(a1, a2):
                    d = (en - st) * len(target[k]) / L; times[k] = (t, t + d); t += d
        D = len(wav) / 24000
        for k in range(len(words)):  # interpolation des trous
            if times[k] is None:
                prev = times[k - 1][1] if k else 0.0
                nxt = next((times[j][0] for j in range(k + 1, len(words)) if times[j]), D)
                times[k] = (prev, prev + max(0.05, (nxt - prev) / (sum(1 for j in range(k, len(words)) if times[j] is None) or 1)))
        c.update(file=f"chunks/{i:02d}.wav", dur=D, ratio=round(ratio, 3),
                 words=[dict(w=w, s=round(max(0, t[0]), 3), e=round(min(D, t[1]), 3)) for w, t in zip(words, times)])
        json.dump(chunks, open(out + "/chunks.json", "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
