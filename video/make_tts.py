"""Generate real spoken lines with the Kokoro neural TTS (English) into vo_tts/en/<id>.wav.

    python3 make_tts.py            # needs _models/kokoro-v1.0.onnx + voices-v1.0.bin (GitHub releases)

build_audio.py prefers your own recordings in vo/<lang>/, then these TTS files, then the
cartoon placeholder voice. Non-verbal beats (growl, panting, scream, hen) stay synthesised.
"""
import os, subprocess, tempfile
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from dialogue import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "vo_tts", "en")

# voice, base speed, pitch factor (cartoon character colour)
CAST = {
    "husband": ("am_onyx", 1.0, 0.90),
    "wife": ("af_heart", 1.05, 1.06),
    "stranger": ("am_puck", 1.12, 1.14),
    "old": ("bm_lewis", 0.95, 0.92),
    "aunt": ("bf_emma", 1.05, 1.05),
    "baker": ("am_eric", 1.0, 0.95),
}
SKIP = {"growl", "pant", "scream", "hen"}
SPOKEN = {  # text tweaks that make the TTS deliver the line better
    "19_husband_ahem": "Ahem.",
    "21_old_ohh": "Ohhh!", "22_aunt_ohh": "Ohhh!", "23_baker_ohh": "Ohhh!",
    "24_all_cheer": "Yaaay!",
}


def pitch(y, sr, p):
    if abs(p - 1) < 1e-3:
        return y
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, "a.wav"), os.path.join(d, "b.wav")
        sf.write(a, y, sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af",
                        f"asetrate={int(sr * p)},aresample={sr},atempo={1 / p:.5f}", b], check=True)
        out, _ = sf.read(b)
    return out


def trim(y, sr):
    thr = 0.02 * np.abs(y).max()
    nz = np.where(np.abs(y) > thr)[0]
    return y[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.06 * sr)] if len(nz) else y


SLOW = {"20_husband_proverb": 0.8}  # deliver the proverb slowly, like a wise elder


def say(k, text, who, max_s, lid=None):
    voice, speed, p = CAST[who]
    speed *= SLOW.get(lid, 1.0)
    for _ in range(4):
        y, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
        y = trim(pitch(np.asarray(y, np.float64), sr, p), sr)
        dur = len(y) / sr
        if dur <= max_s * 0.97 or speed >= 1.6:
            break
        speed = min(1.6, speed * dur / (max_s * 0.93))
    return y, sr, speed


def main():
    os.makedirs(OUT, exist_ok=True)
    k = Kokoro(os.path.join(HERE, "_models/kokoro-v1.0.onnx"), os.path.join(HERE, "_models/voices-v1.0.bin"))
    for line in LINES:
        if line["kind"] in SKIP:
            continue
        text = SPOKEN.get(line["id"], line["en"])
        if line["who"] == "all":  # three voices together
            parts = [say(k, text, w, line["max"]) for w in ("husband", "wife", "stranger")]
            sr = parts[0][1]
            n = max(len(p[0]) for p in parts)
            y = sum(np.pad(p[0], (0, n - len(p[0]))) for p in parts) / 2.2
        else:
            y, sr, sp = say(k, text, line["who"], line["max"], line["id"])
        y = y / (np.abs(y).max() + 1e-9) * 0.95
        sf.write(os.path.join(OUT, line["id"] + ".wav"), y, sr)
        print(f"{line['id']:24s} {len(y) / sr:4.2f}s / max {line['max']}s  {text}")


if __name__ == "__main__":
    main()
