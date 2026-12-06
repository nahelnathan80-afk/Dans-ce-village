"""Voix off d'un plan.

Ordre de priorité :
  1. episodes/<nom>/voix/planXX.mp3 déposé par toi (ElevenLabs depuis le site) ;
  2. ElevenLabs par l'API (voix « Grégory - dynamic ») si la clé est configurée
     dans l'environnement cloud — le MP3 est alors enregistré dans voix/ ;
  3. voix TEMPORAIRE locale gratuite : Piper, sinon espeak-ng → cache/<nom>/voix_temp/.
"""
import json
import shutil
import subprocess
import urllib.request
import urllib.error
from pathlib import Path

from . import config
from .scenario import plain_text

_eleven_ok = None   # mémorise si l'API répond, pour ne pas réessayer 14 fois


def _run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, **kw)


def eleven_tts(texte: str, out_mp3: Path, prev: str = "", nxt: str = "", voice_id=None) -> bool:
    """Synthèse ElevenLabs. La clé est injectée par le proxy de l'environnement
    (en-tête xi-api-key), d'où la valeur fictive ici."""
    global _eleven_ok
    if _eleven_ok is False:
        return False
    body = {
        "text": texte,
        "model_id": config.ELEVEN_MODEL,
        "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True},
    }
    if prev:
        body["previous_text"] = prev
    if nxt:
        body["next_text"] = nxt
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id or config.ELEVEN_VOICE_ID}?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), method="POST",
        headers={"Content-Type": "application/json", "xi-api-key": "proxy-injected", "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        out_mp3.parent.mkdir(parents=True, exist_ok=True)
        out_mp3.write_bytes(data)
        _eleven_ok = True
        return True
    except Exception as e:  # clé absente/invalide, quota, réseau…
        msg = e.read().decode(errors="ignore")[:200] if isinstance(e, urllib.error.HTTPError) else str(e)
        print(f"   [voix] ElevenLabs indisponible ({msg.strip()}) → voix temporaire locale")
        _eleven_ok = False
        return False


def piper_tts(texte: str, out_mp3: Path, modele="fr_FR-tom-medium", locuteur=None, vitesse=1.05) -> bool:
    """Piper (gratuit, local). modele/locuteur/vitesse réglables dans "voix_off"."""
    model = config.MODELS / f"{modele}.onnx"
    exe = shutil.which("piper") or str(Path(__import__("sys").executable).parent / "piper")
    if not model.exists() or not Path(exe).exists():
        return False
    wav = out_mp3.with_suffix(".wav")
    try:
        cmd = [exe, "-m", str(model), "-f", str(wav), "--length-scale", f"{vitesse}", "--sentence-silence", "0.25",
               "--noise-scale", "0.75"]
        if locuteur is not None:
            cmd += ["-s", str(locuteur)]
        _run(cmd, input=texte.encode())
        _run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-ar", "44100", "-b:a", "160k", str(out_mp3)])
        wav.unlink(missing_ok=True)
        return True
    except subprocess.CalledProcessError:
        return False


def xtts_tts(texte: str, out_mp3: Path, voix="Sofia Hellen", vitesse=1.0) -> bool:
    """XTTS-v2 via son propre environnement (/opt/xtts-venv, scripts/setup_xtts.sh)."""
    py = Path("/opt/xtts-venv/bin/python")
    mdir = config.MODELS / "xtts"
    if not py.exists() or not (mdir / "model.pth").exists():
        return False
    # plusieurs prises : on garde celle que whisper comprend le mieux (XTTS varie d'une prise à l'autre)
    import difflib
    import re as _re
    best, best_sc = None, -1.0
    norm = lambda x: _re.sub(r"[^a-zàâçéèêëîïôûùüÿœ0-9 ]", " ", x.lower()).split()
    for k in range(3):
        wav = out_mp3.with_name(f"{out_mp3.stem}_prise{k}.wav")
        _run([str(py), str(config.ROOT / "tools" / "xtts_say.py"), str(mdir), voix, str(wav), texte, str(vitesse)])
        # coupe les silences / bruits de fin (artefacts XTTS)
        cut = wav.with_name(wav.stem + "_c.wav")
        trim = "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.05"
        _run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-af", f"{trim},areverse,{trim},areverse", str(cut)])
        cut.replace(wav)
        try:
            w16 = wav.with_name(wav.stem + "_16k.wav")
            _run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-ar", "16000", "-ac", "1", str(w16)])
            from pywhispercpp.model import Model
            if "w" not in _XTTS_W:
                _XTTS_W["w"] = Model(str(config.MODELS / "ggml-base.bin"), print_progress=False, language="fr")
            hyp = " ".join(x.text for x in _XTTS_W["w"].transcribe(str(w16)))
            w16.unlink(missing_ok=True)
            sc = difflib.SequenceMatcher(None, norm(texte), norm(hyp)).ratio()
        except Exception:
            sc = 0.5
        print(f"   [xtts] prise {k + 1} : {sc:.2f}")
        if sc > best_sc:
            if best is not None:
                best.unlink(missing_ok=True)
            best, best_sc = wav, sc
        else:
            wav.unlink(missing_ok=True)
        if best_sc >= 0.95:
            break
    _run(["ffmpeg", "-y", "-v", "error", "-i", str(best), "-ar", "44100", "-b:a", "192k", str(out_mp3)])
    best.unlink(missing_ok=True)
    return True


_XTTS_W = {}


_KOKORO = {}


def kokoro_tts(texte: str, out_mp3: Path, voix="ff_siwis", vitesse=1.0) -> bool:
    """Kokoro-82M (ONNX, local). Modèle et voix dans .models/kokoro (setup.sh)."""
    d = config.MODELS / "kokoro"
    if not (d / "model.onnx").exists():
        return False
    try:
        import numpy as np
        from kokoro_onnx import Kokoro
    except ImportError:
        return False
    npz = d / "voices.npz"
    if not npz.exists():
        vs = {p.stem: np.fromfile(p, dtype=np.float32).reshape(-1, 1, 256) for p in d.glob("*.bin")}
        np.savez(npz, **vs)
    if "k" not in _KOKORO:
        _KOKORO["k"] = Kokoro(str(d / "model.onnx"), str(npz))
    a, sr = _KOKORO["k"].create(texte, voice=voix, speed=vitesse, lang="fr-fr")
    a = (np.clip(a, -1, 1) * 32767).astype(np.int16)
    _run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-",
          "-ar", "44100", "-b:a", "192k", str(out_mp3)], input=a.tobytes())
    return True


def espeak_tts(texte: str, out_mp3: Path) -> bool:
    if not shutil.which("espeak-ng"):
        return False
    wav = out_mp3.with_suffix(".wav")
    _run(["espeak-ng", "-v", "fr-fr", "-s", "150", "-w", str(wav), texte])
    _run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-ar", "44100", "-b:a", "160k", str(out_mp3)])
    wav.unlink(missing_ok=True)
    return True


def ensure_voice(sc: dict, plan: dict, idx: int) -> tuple[Path | None, str]:
    """Renvoie (chemin du MP3, origine) pour le plan, en le créant si besoin.
    « vitesse_voix » (épisode ou plan, ex. 1.12) accélère la voix sans changer
    sa hauteur (atempo) et resserre les silences de début/fin."""
    path, origine = _ensure_voice(sc, plan, idx)
    vit = float(plan.get("vitesse_voix", sc.get("vitesse_voix", 1.0)))
    if path is None or abs(vit - 1.0) < 1e-3:
        return path, origine
    out = config.CACHE / sc["_nom"] / "voix_vite" / f"{plan['id']}.mp3"
    out.parent.mkdir(parents=True, exist_ok=True)
    key = out.with_suffix(".txt")
    sig = f"{vit}|{Path(path).stat().st_size}|{Path(path).stat().st_mtime_ns}"
    if not (out.exists() and key.exists() and key.read_text() == sig):
        trim = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05"
        af = f"{trim},areverse,{trim},areverse,atempo={vit:.3f}"
        _run(["ffmpeg", "-y", "-v", "error", "-i", str(path), "-af", af, "-ar", "44100", "-b:a", "192k", str(out)])
        key.write_text(sig)
    return out, f"{origine} ×{vit:g}"


def _ensure_voice(sc: dict, plan: dict, idx: int) -> tuple[Path | None, str]:
    v = plan.get("voix")
    if not v:
        return None, "aucune"
    ep_dir = Path(sc["_dir"])
    real = ep_dir / v["fichier"]
    if real.exists():
        return real, "mp3 fourni"
    texte = plain_text(v.get("texte_tts") or v["texte"])     # texte_tts : orthographe « phonétique » optionnelle
    vo = sc.get("voix_off") or {}
    if vo.get("moteur") == "xtts":
        # [ep13] XTTS-v2 (local, gratuit, non commercial) : écrit dans voix/ (versionnée)
        real.parent.mkdir(parents=True, exist_ok=True)
        if xtts_tts(texte, real, vo.get("voix", "Sofia Hellen"), float(vo.get("vitesse_xtts", 1.0))):
            return real, f"XTTS {vo.get('voix', 'Sofia Hellen')}"
    if vo.get("moteur") == "kokoro":
        # [ep10] Kokoro (gratuit, local, plus fluide) : écrit dans voix/ (versionnée)
        real.parent.mkdir(parents=True, exist_ok=True)
        if kokoro_tts(texte, real, vo.get("voix", "ff_siwis"), float(vo.get("vitesse_kokoro", 1.0))):
            return real, f"Kokoro {vo.get('voix', 'ff_siwis')}"
    if vo.get("moteur") == "piper":
        # [ep07] voix Piper choisie : écrite directement dans voix/ (versionnée)
        real.parent.mkdir(parents=True, exist_ok=True)
        if piper_tts(texte, real, vo.get("modele", "fr_FR-tom-medium"), vo.get("locuteur"),
                     float(vo.get("length_scale", 1.0))):
            return real, f"Piper {vo.get('modele', '')}"
    # contexte (phrases voisines) pour une intonation continue chez ElevenLabs
    plans = sc["plans"]
    prev = next((plain_text(p["voix"]["texte"]) for p in reversed(plans[:idx]) if p.get("voix")), "")
    nxt = next((plain_text(p["voix"]["texte"]) for p in plans[idx + 1:] if p.get("voix")), "")
    voice_id = (sc.get("voix_off") or {}).get("elevenlabs_voice_id")
    if (sc.get("voix_off") or {}).get("elevenlabs", True) and eleven_tts(texte, real, prev, nxt, voice_id):
        return real, "ElevenLabs (API)"
    tmp = config.CACHE / sc["_nom"] / "voix_temp" / f"{plan['id']}.mp3"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    key = tmp.with_suffix(".txt")
    if tmp.exists() and key.exists() and key.read_text() == texte:
        return tmp, "temporaire (cache)"
    for fn, name in ((piper_tts, "temporaire Piper"), (espeak_tts, "temporaire espeak-ng")):
        if fn(texte, tmp):
            key.write_text(texte)
            return tmp, name
    raise RuntimeError("Aucun TTS disponible : lance ./scripts/setup.sh")


def duration(path: Path) -> float:
    r = _run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(r.stdout.decode().strip())
