"""Assemble les phrases + pauses en une piste voix, calcule la timeline globale, écrit .srt et .ass (karaoké doré).

Usage : python assemble_audio.py VOICE_DIR OUT_DIR [durée_cible_s]
"""
import sys, json, re, unicodedata
import numpy as np, soundfile as sf

SR = 24000
GAIN = {"normal": 0, "whispers": -4, "softly": -2, "serious": 0, "nervous": 0}
NBSP = " "

def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))

def display_tokens(text):
    """Tokens d'affichage (avec ponctuation et guillemets, typographie française) alignés sur les mots parlés."""
    raw = text.split()
    toks = []
    for r in raw:
        if not norm(r):  # ponctuation isolée : « » : ? !
            if r == "«" :
                toks.append(["«" + NBSP, None]); continue
            if toks: toks[-1][0] += NBSP + r; continue
        if toks and toks[-1][1] is None:  # guillemet ouvrant en attente
            toks[-1] = [toks[-1][0] + r, r]
        else:
            toks.append([r, r])
    return [t[0] for t in toks]

FUNC = set("le la les l' un une des du de d' à au aux et ou en dans sur sous sa son ses ma mon mes ta ton notre nos "
           "je tu il elle on nous vous ils ne n' me m' se s' te t' qui que qu' ce c' ça j' lui pour par avec sans "
           "jusqu' jusqu'au est-ce a y j'ai m'a n'avait s'est".split())

def split_words(ws):
    """Découpe optimale (programmation dynamique) en groupes de 2 à 4 mots :
    coupe de préférence après la ponctuation, jamais après un petit mot grammatical."""
    n = len(ws)
    if n <= 4: return [ws]
    def cost(i, j):  # groupe ws[i:j]
        size, last = j - i, ws[j - 1]["w"]
        if size < 2 or size > 4: return 1e9
        c = {2: 1.0, 3: 0.0, 4: 0.4}[size]
        lw = last.lower().strip(",.…?!:»«  ")
        if re.search(r"[,.?!…:»]$", last): c -= 1.5
        elif lw in FUNC or lw.endswith("'"): c += 4
        if any(re.search(r"[.?!…:]$", ws[k]["w"]) for k in range(i, j - 1)): c += 3  # ponctuation forte au milieu
        if any(ws[k]["w"].endswith(",") for k in range(i, j - 1)): c += 1
        return c
    best = [0.0] + [1e18] * n; prev = [0] * (n + 1)
    for j in range(2, n + 1):
        for i in range(max(0, j - 4), j - 1):
            v = best[i] + cost(i, j)
            if v < best[j]: best[j], prev[j] = v, i
    out, j = [], n
    while j > 0: out.append(ws[prev[j]:j]); j = prev[j]
    return out[::-1]

def main(vdir, out, target=None):
    chunks = json.load(open(vdir + "/chunks.json"))
    speech = sum(c["dur"] for c in chunks)
    pauses = sum(c["pause"] for c in chunks if not c.get("choc"))
    choc = sum(c["pause"] for c in chunks if c.get("choc"))
    lead = 0.25
    scale = 1.0
    total = lead + speech + pauses + choc
    if target:
        scale = max(0.6, min(2.2, (target - lead - speech - choc) / pauses))
    elif total < 92: scale = (92 - lead - speech - choc) / pauses
    elif total > 118: scale = max(0.6, (118 - lead - speech - choc) / pauses)
    parts = [np.zeros(int(lead * SR), np.float32)]
    t = lead
    timeline = []
    for i, c in enumerate(chunks):
        w, sr = sf.read(vdir + "/" + c["file"], dtype="float32"); assert sr == SR
        w = w * (10 ** (GAIN[c["style"]] / 20))
        fade = int(0.01 * SR); w[:fade] *= np.linspace(0, 1, fade); w[-fade:] *= np.linspace(1, 0, fade)
        pause = c["pause"] if c.get("choc") else c["pause"] * scale
        if c.get("choc"): pause = 1.0 + 0.15  # 1 s de silence total (+ queue de phrase)
        disp = display_tokens(c["text"])
        assert len(disp) == len(c["words"]), (c["text"], disp, [x["w"] for x in c["words"]])
        words = [dict(w=d, s=round(t + x["s"], 3), e=round(t + x["e"], 3)) for d, x in zip(disp, c["words"])]
        timeline.append(dict(i=i, text=c["text"], style=c["style"], start=round(t, 3), end=round(t + len(w) / SR, 3),
                             pause_end=round(t + len(w) / SR + pause, 3), choc=c.get("choc", False), words=words))
        parts += [w, np.zeros(int(pause * SR), np.float32)]
        t += len(w) / SR + pause
    audio = np.concatenate(parts)
    audio = audio / max(1e-6, np.abs(audio).max()) * 0.89
    sf.write(out + "/voix_raw.wav", audio, SR)
    json.dump(dict(duration=round(len(audio) / SR, 3), pause_scale=round(scale, 3), chunks=timeline),
              open(out + "/timeline.json", "w"), ensure_ascii=False, indent=1)
    print(f"durée {len(audio)/SR:.2f}s  parole {speech:.1f}s  échelle pauses {scale:.2f}")

    # --- groupes de 2 à 4 mots ---
    groups = []
    for ch in timeline:
        groups += split_words(ch["words"])
    def ts(x, sep=","):
        h, m, s = int(x // 3600), int(x % 3600 // 60), x % 60
        return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", sep)
    srt = []
    for n, g in enumerate(groups):
        st, en = g[0]["s"], g[-1]["e"] + 0.15
        if n + 1 < len(groups): en = min(en, groups[n + 1][0]["s"])
        srt.append(f"{n+1}\n{ts(st)} --> {ts(en)}\n{' '.join(w['w'] for w in g)}\n")
    open(out + "/sous_titres.srt", "w", encoding="utf-8").write("\n".join(srt))
    json.dump([[dict(w) for w in g] for g in groups], open(out + "/groups.json", "w"), ensure_ascii=False)

def ass(groups, path, fontname="Montserrat Black"):
    def at(x):
        h, m, s = int(x // 3600), int(x % 3600 // 60), x % 60
        return f"{h:d}:{m:02d}:{s:05.2f}"
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,{fontname},84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,7,3,5,140,140,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    GOLD = r"{\c&H2CC8FF&}"; WHITE = r"{\c&HFFFFFF&}"
    ev = []
    for n, g in enumerate(groups):
        gend = g[-1]["e"] + 0.15
        if n + 1 < len(groups): gend = min(gend, groups[n + 1][0]["s"])
        for k, w in enumerate(g):
            st = w["s"] if k else g[0]["s"]
            en = g[k + 1]["s"] if k + 1 < len(g) else gend
            if en - st < 0.02: continue
            txt = " ".join((GOLD + x["w"] + WHITE) if j == k else x["w"] for j, x in enumerate(g))
            txt = txt.replace(NBSP, r"\h")
            ev.append(f"Dialogue: 0,{at(st)},{at(en)},Sub,,0,0,0,,{{\\pos(540,1060)\\q0}}{txt}")
    open(path, "w", encoding="utf-8").write(head + "\n".join(ev) + "\n")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else None)
    ass(json.load(open(sys.argv[2] + "/groups.json")), sys.argv[2] + "/sous_titres.ass")
