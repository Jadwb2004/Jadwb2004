"""Spoken Arabic (Lebanese) lines with espeak-ng -> vo_tts/ar/<id>.wav

    python3 make_tts_ar.py        # needs: apt-get install espeak-ng

Uses the fully vowelled text in ar_spoken.py so the dialect is pronounced right.
Your own recordings in vo/ar/ always take priority (see voice_script.md).
"""
import os, subprocess, tempfile
import numpy as np
import soundfile as sf
from dialogue import LINES
from ar_spoken import AR_SPOKEN

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "vo_tts", "ar")

# espeak-ng voice variant, pitch (0-99), words per minute
CAST = {
    "husband": ("m3", 28, 150),
    "wife": ("f3", 62, 160),
    "stranger": ("anxiousAndy", 66, 175),
    "old": ("grandpa", 34, 135),
    "aunt": ("aunty", 58, 160),
    "baker": ("m4", 40, 155),
}
SKIP = {"growl", "pant", "scream", "hen"}
SLOW = {"20_husband_proverb": 0.82}


def synth(text, who, wpm):
    var, pitch, _ = CAST[who]
    with tempfile.TemporaryDirectory() as d:
        raw, soft = os.path.join(d, "r.wav"), os.path.join(d, "s.wav")
        subprocess.run(["espeak-ng", "-v", f"ar+{var}", "-p", str(pitch), "-s", str(int(wpm)), "-a", "170",
                        "-w", raw, text], check=True, capture_output=True)
        # soften the buzzy formant synth: gentle low-pass + a touch of room
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                        "lowpass=f=5500,highpass=f=90,aecho=0.85:0.5:28:0.12,aresample=44100", soft], check=True)
        y, sr = sf.read(soft)
    if y.ndim > 1:
        y = y.mean(axis=1)
    thr = 0.02 * np.abs(y).max()
    nz = np.where(np.abs(y) > thr)[0]
    if len(nz):
        y = y[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.06 * sr)]
    return y, sr


def main():
    os.makedirs(OUT, exist_ok=True)
    for line in LINES:
        if line["kind"] in SKIP:
            continue
        text = AR_SPOKEN[line["id"]]
        whos = ("husband", "wife", "stranger") if line["who"] == "all" else (line["who"],)
        parts = []
        for w in whos:
            wpm = CAST[w][2] * SLOW.get(line["id"], 1.0)
            for _ in range(5):  # speed up until it fits the line's time slot
                y, sr = synth(text, w, wpm)
                if len(y) / sr <= line["max"] * 0.97 or wpm > 320:
                    break
                wpm *= (len(y) / sr) / (line["max"] * 0.93)
            parts.append(y)
        n = max(len(p) for p in parts)
        y = sum(np.pad(p, (0, n - len(p))) for p in parts)
        y = y / (np.abs(y).max() + 1e-9) * 0.95
        sf.write(os.path.join(OUT, line["id"] + ".wav"), y, sr)
        print(f"{line['id']:24s} {len(y) / sr:4.2f}s / max {line['max']}s  {text}")


if __name__ == "__main__":
    main()
