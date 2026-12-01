"""Higher-quality neural Arabic voices (tts_arabic, FastPitch + HiFi-GAN) -> vo_tts/ar/<id>.wav

Replaces the espeak-ng voices from make_tts_ar.py. Setup (models download from Google Drive):

    git clone --depth 1 https://github.com/nipponjo/tts_arabic /tmp/tts_arabic
    pip install --no-deps /tmp/tts_arabic && pip install "gdown>=5.1.0" packaging onnxruntime
    python3 make_tts_ar_neural.py && ./make_video.sh ar
"""
import os
import numpy as np
import soundfile as sf
from tts_arabic import tts
from dialogue import LINES
from ar_spoken import AR_SPOKEN

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "vo_tts", "ar")
SR = 22050
# speaker id (0-3), pitch multiplier, pace
CAST = {
    "husband": (0, 0.85, 1.0),
    "wife": (2, 1.15, 1.05),
    "stranger": (1, 1.25, 1.15),
    "old": (3, 0.9, 0.9),
    "aunt": (2, 1.25, 1.05),
    "baker": (0, 1.0, 1.0),
}
SKIP = {"growl", "pant", "scream", "hen"}
SLOW = {"20_husband_proverb": 0.85}


def trim(y):
    thr = 0.02 * np.abs(y).max()
    nz = np.where(np.abs(y) > thr)[0]
    return y[max(0, nz[0] - int(0.02 * SR)): nz[-1] + int(0.06 * SR)] if len(nz) else y


def main():
    os.makedirs(OUT, exist_ok=True)
    for line in LINES:
        if line["kind"] in SKIP:
            continue
        text = AR_SPOKEN[line["id"]]
        whos = ("husband", "wife", "stranger") if line["who"] == "all" else (line["who"],)
        parts = []
        for w in whos:
            spk, pm, pace = CAST[w]
            pace *= SLOW.get(line["id"], 1.0)
            for _ in range(5):
                y = trim(np.asarray(tts(text, speaker=spk, pace=pace, pitch_mul=pm, play=False), np.float64))
                if len(y) / SR <= line["max"] * 0.97 or pace > 2:
                    break
                pace *= (len(y) / SR) / (line["max"] * 0.93)
            parts.append(y)
        n = max(len(p) for p in parts)
        y = sum(np.pad(p, (0, n - len(p))) for p in parts)
        y = y / (np.abs(y).max() + 1e-9) * 0.95
        sf.write(os.path.join(OUT, line["id"] + ".wav"), y, SR)
        print(f"{line['id']:24s} {len(y) / SR:4.2f}s / max {line['max']}s  {text}")


if __name__ == "__main__":
    main()
