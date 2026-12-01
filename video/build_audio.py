"""Builds the soundtrack + lip-sync data for one language.

    python3 build_audio.py en      -> mix_en.wav, lip_en.npz
    python3 build_audio.py ar      -> mix_ar.wav, lip_ar.npz

For every line in dialogue.LINES it uses a real recording if one exists at
vo/<lang>/<id>.(wav|mp3|m4a|ogg|aac|flac); otherwise it synthesises a cartoon
"gibberish" placeholder voice for that character.
"""
import os, sys, glob, subprocess, wave
import numpy as np
from scipy.signal import lfilter
from dialogue import LINES, VOICES

SR = 44100
from timeline import DUR as D
N = int(SR * D)
HERE = os.path.dirname(os.path.abspath(__file__))

VOW = {  # F1, F2, F3 (adult male), roundness for the mouth shape
    "a": ((730, 1090, 2440), 0.25),
    "e": ((530, 1840, 2480), 0.0),
    "i": ((300, 2200, 2950), 0.0),
    "o": ((570, 840, 2410), 0.9),
    "u": ((330, 870, 2240), 1.0),
}


def resonator(x, F, BW):
    r = np.exp(-np.pi * BW / SR)
    a = [1.0, -2 * r * np.cos(2 * np.pi * F / SR), r * r]
    return lfilter([1 - r], a, x)


def glottal(f0):
    ph = np.cumsum(f0 / SR)
    p = ph % 1.0
    g = np.where(p < 0.6, 0.5 * (1 - np.cos(np.pi * p / 0.6)), np.cos(np.pi * (p - 0.6) / 0.8))
    g = np.diff(np.concatenate([[0], g]))  # derivative -> buzzy voiced source
    return g * 30


def vowel(v, f0, fs, rough, rng, amp_env=None, breath=0.0):
    n = len(f0)
    src = glottal(f0)
    if rough > 0:
        src = src * (1 + rough * rng.standard_normal(n) * 0.6)
    src = src + rng.standard_normal(n) * (0.05 + breath)
    (F1, F2, F3), _ = VOW[v]
    y = resonator(src, F1 * fs, 90) * 1.0
    y = resonator(y, F2 * fs, 110) * 1.0
    y = y + resonator(src, F3 * fs, 160) * 0.15
    if amp_env is not None:
        y = y * amp_env
    return y


def consonant(kind, n, rng, fs):
    noise = rng.standard_normal(n)
    env = np.exp(-np.linspace(0, 6, n))
    if kind == "s":
        y = resonator(noise, 5200 * fs, 1800) * 0.9
    elif kind == "sh":
        y = resonator(noise, 2800 * fs, 1200) * 0.9
    elif kind == "h":
        y = resonator(noise, 1400 * fs, 1500) * 0.5
    elif kind == "k":
        y = resonator(noise, 2000 * fs, 800) * 1.4
        env = np.exp(-np.linspace(0, 14, n))
    elif kind == "b":
        y = resonator(noise, 400, 400) * 1.4
        env = np.exp(-np.linspace(0, 18, n))
    else:  # m / n nasal murmur
        t = np.arange(n) / SR
        y = np.sin(2 * np.pi * 240 * fs * t) * 0.25
        env = np.minimum(1, np.linspace(0, 3, n))
    return y * env


def adsr(n, a=0.012, r=0.04):
    e = np.ones(n)
    na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def synth_line(line, seed):
    """returns (audio, shape_track) both at SR, length = dur"""
    v = VOICES.get(line["who"], VOICES["husband"])
    rng = np.random.default_rng(seed)
    dur = line["dur"]
    kind = line["kind"]
    n = int(dur * SR)
    out = np.zeros(n)
    shape = np.zeros(n)
    f0b, fs, rough = v["f0"], v["fs"], v["rough"]
    vib = v.get("vib", 0.0)
    t_all = np.arange(n) / SR

    def place(y, i0, sh):
        i1 = min(n, i0 + len(y))
        out[i0:i1] += y[: i1 - i0]
        shape[i0:i1] = sh

    if kind in ("talk", "yell", "whimper"):
        rate = v["rate"] * (1.15 if kind == "yell" else 1.0)
        ns = max(1, int(round(dur * 6.0 * rate)))
        lens = rng.uniform(0.75, 1.25, ns)
        lens = lens / lens.sum() * dur
        pos = 0.0
        question = "?" in line["en"]
        vowels = list("aeiou")
        stutter_cons = rng.choice(["b", "k", "m"])
        for s in range(ns):
            L = int(lens[s] * SR)
            frac = s / max(1, ns - 1)
            pitch = f0b * (1.08 - 0.18 * frac)
            if question and s >= ns - 2:
                pitch *= 1.25 + 0.15 * (s - ns + 2)
            amp = 1.0
            vv = rng.choice(vowels, p=[0.32, 0.22, 0.16, 0.18, 0.12])
            if kind == "yell":
                pitch *= 1.45
                amp = 1.5
                if rng.random() < 0.5:
                    vv = "a"
            if kind == "whimper":
                pitch *= 1.15
            if s % 3 == 0:
                amp *= 1.2
                pitch *= 1.08
            nc = int(min(L * 0.35, 0.05 * SR))
            cons = rng.choice(["s", "k", "b", "m", "h", "sh", "m", "b"])
            if kind == "whimper" and s < 3:
                cons = stutter_cons
            nv = L - nc
            tt = np.arange(nv) / SR
            f0 = pitch * (1 + vib * np.sin(2 * np.pi * 6 * tt)) * (1 + 0.03 * np.sin(2 * np.pi * 3 * tt))
            if kind == "whimper":
                f0 = f0 * (1 + 0.08 * np.sin(2 * np.pi * 11 * tt))
            env = adsr(nv)
            if kind == "whimper":
                env = env * (0.7 + 0.3 * np.sin(2 * np.pi * 12 * tt))
            yv = vowel(vv, f0, fs, rough + (0.2 if kind == "yell" else 0), rng, env)
            yc = consonant(cons, nc, rng, fs) if nc > 10 else np.zeros(0)
            seg = np.concatenate([yc * 0.16, yv]) * amp
            i0 = int(pos * SR)
            place(seg, i0, VOW[vv][1])
            # mouth closed-ish during the consonant
            shape[i0:i0 + nc] = -1
            pos += lens[s]
    elif kind == "growl":
        f0 = 62 + 8 * np.sin(2 * np.pi * 1.3 * t_all)
        am = 0.6 + 0.4 * np.sin(2 * np.pi * 28 * t_all)
        y = vowel("u", f0, fs * 0.95, 0.9, rng, adsr(n, 0.08, 0.2) * am)
        y2 = vowel("a", f0 * 1.01, fs, 0.9, rng, adsr(n, 0.2, 0.2) * am)
        place(y * 0.7 + y2 * 0.6, 0, 0.6)
    elif kind == "scream":
        f0 = f0b * 2.4 * (1 + 0.35 * np.sin(np.pi * t_all / dur)) * (1 + 0.05 * np.sin(2 * np.pi * 7 * t_all))
        y = vowel("a", f0, fs * 1.15, 0.15, rng, adsr(n, 0.03, 0.25)) * 1.6
        place(y, 0, 0.3)
    elif kind == "sigh":
        half = n // 2
        f0 = f0b * np.linspace(1.15, 0.85, half)
        y1 = vowel("a", f0, fs, 0.1, rng, adsr(half, 0.04, 0.08), breath=0.5)
        f0 = f0b * np.linspace(1.05, 0.7, n - half)
        y2 = vowel("a", f0, fs, 0.1, rng, adsr(n - half, 0.04, 0.3) * np.linspace(1, 0.4, n - half), breath=0.7)
        place(np.concatenate([consonant("h", int(0.06 * SR), rng, fs) * 0.5, y1]), 0, 0.3)
        place(y2, half, 0.4)
    elif kind == "pant":
        k = 3
        for j in range(k):
            L = n // k
            seg = consonant("h", int(L * 0.7), rng, fs) * 1.6
            f0 = np.full(int(L * 0.7), f0b * 1.1)
            seg = seg + vowel("a", f0, fs, 0.3, rng, adsr(len(f0), 0.01, 0.1), breath=1.0) * 0.4
            place(seg, j * L, 0.5)
    elif kind == "ohh":
        f0 = f0b * (1.0 + 0.45 * np.sin(np.pi * t_all / dur))
        y = vowel("o", f0, fs, 0.1, rng, adsr(n, 0.03, 0.2)) * 1.2
        place(y, 0, 1.0)
    elif kind == "hen":
        for j, (st, L, pm) in enumerate(((0.0, 0.09, 1.0), (0.12, 0.09, 1.05), (0.26, 0.42, 1.25))):
            m = int(L * SR)
            f0 = f0b * pm * np.linspace(1.0, 1.2 if j == 2 else 0.95, m)
            y = vowel("a", f0, fs, 0.6, rng, adsr(m, 0.005, 0.06)) * (1.5 if j == 2 else 0.9)
            place(y, int(st * SR), 0.3)
    return out, shape


def load_recording(path, max_s):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    y = np.frombuffer(raw, np.float32).astype(np.float64)
    # trim leading/trailing silence
    thr = 0.02 * np.abs(y).max() if len(y) else 0
    nz = np.where(np.abs(y) > thr)[0]
    if len(nz):
        y = y[max(0, nz[0] - int(0.02 * SR)): nz[-1] + int(0.05 * SR)]
    if len(y) > max_s * SR:
        print(f"  ! {os.path.basename(path)} is {len(y)/SR:.2f}s; trimming to {max_s}s (see voice_script.md)")
        y = y[: int(max_s * SR)]
        y[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
    return y / (np.abs(y).max() + 1e-9) * 0.9


def find_recording(lang, lid):
    # your own recordings win; then generated TTS (make_tts.py); else placeholder voice
    for folder in ("vo", "vo_tts"):
        for ext in ("wav", "mp3", "m4a", "ogg", "aac", "flac"):
            p = os.path.join(HERE, folder, lang, f"{lid}.{ext}")
            if os.path.exists(p):
                return p
    return None


def music_track():
    out = np.zeros(N)
    t = np.arange(N) / SR

    def note(f, start, dur, vol, kind="tri"):
        i0 = int(start * SR)
        L = min(int(dur * SR), N - i0)
        if L <= 0:
            return
        tt = np.arange(L) / SR
        ph = 2 * np.pi * f * tt
        w = (2 / np.pi) * np.arcsin(np.sin(ph)) if kind == "tri" else np.sin(ph)
        env = np.minimum(1, tt * 80) * np.exp(-tt * 5 / dur)
        out[i0:i0 + L] += w * env * vol

    scale = [293.66, 311.13, 369.99, 392.0, 440.0, 466.16, 554.37, 587.33]  # D hijaz
    beat = 60 / 132
    mel = [0, 2, 3, 4, 3, 2, 1, 0, 4, 5, 6, 7, 6, 5, 4, 3, 2, 3, 4, 2, 3, 1, 0, 0, 4, 4, 5, 4, 3, 2, 1, 0]
    rs = np.random.RandomState(1)
    for bar in range(int(D / beat)):
        s = bar * beat
        note(scale[mel[bar % len(mel)]], s, beat * 0.9, 0.16)
        if bar % 2 == 0:
            note(scale[mel[bar % len(mel)]] * 0.5, s, beat * 0.45, 0.10, "sin")
        bass = [146.83, 146.83, 196.0, 220.0][(bar // 4) % 4]
        note(bass, s, beat * 0.5, 0.22 if bar % 2 == 0 else 0.12, "sin")
        i0 = int(s * SR)
        L = int(0.04 * SR)
        k = rs.randn(L) * np.exp(-np.arange(L) / (0.008 * SR))  # darbuka-ish tick
        out[i0:i0 + L] += k * (0.10 if bar % 2 else 0.05)
    return out


def sfx_track():
    out = np.zeros(N)

    def sweep(start, f0, f1, dur, vol):
        i0 = int(start * SR)
        L = int(dur * SR)
        tt = np.arange(L) / SR
        f = f0 + (f1 - f0) * tt / dur
        out[i0:i0 + L] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 4 / dur) * vol

    def thud(start, vol=0.5):
        i0 = int(start * SR)
        L = int(0.25 * SR)
        tt = np.arange(L) / SR
        out[i0:i0 + L] += np.sin(2 * np.pi * (90 - 120 * tt) * tt) * np.exp(-tt * 18) * vol

    def whoosh(start, dur=0.45, vol=0.35):
        i0 = int(start * SR)
        L = int(dur * SR)
        n = np.random.RandomState(int(start * 10)).randn(L)
        env = np.sin(np.linspace(0, np.pi, L)) ** 2
        y = np.zeros(L)
        for j, F in enumerate(np.linspace(600, 3000, 6)):
            seg = slice(j * L // 6, (j + 1) * L // 6)
            y[seg] = resonator(n, F, 900)[seg]
        out[i0:i0 + L] += y * env * vol

    from timeline import old_to_new, LOCATION_CUTS

    def at(t_old):  # effects are pinned to the animation; skipped if that moment was cut
        return old_to_new(t_old)

    for t_old, fn in ((4.3, lambda t: sweep(t, 900, 200, 0.5, 0.3)),   # shock sting
                      (4.45, lambda t: thud(t, 0.6)),                    # bag hits the floor
                      (13.25, lambda t: sweep(t, 1000, 250, 0.5, 0.3)),
                      (26.25, lambda t: thud(t, 0.45)),                  # jump landing
                      (33.3, lambda t: sweep(t, 520, 140, 0.45, 0.28))): # skid
        t = at(t_old)
        if t is not None:
            fn(t)
    for k in range(10):                      # lentils scatter
        t = at(12.2 + k * 0.05)
        if t is not None:
            sweep(t, 2400 + k * 90, 1200, 0.06, 0.12)
    for k in range(3):                       # aha "ding" as the bulbs light up
        t = at(47.5 + k * 1.2)
        if t is not None:
            sweep(t, 600, 1400, 0.35, 0.22)
            sweep(t + 0.05, 1200, 2800, 0.25, 0.12)
    for k in range(5):
        t = at(54.4 + k * 0.4)
        if t is not None:
            sweep(t, 500 + k * 150, 900 + k * 150, 0.3, 0.22)
    for st in LOCATION_CUTS:                 # scene transitions
        whoosh(st - 0.25, 0.5, 0.3)
    st = 11.1                                # footsteps during the chase
    while st < 15.9:
        thud(st, 0.12)
        st += 1 / 7.5
    return out


def smooth_env(x, win):
    k = np.ones(win) / win
    return np.convolve(x, k, mode="same")


def build(lang):
    voices = {}
    shapes = {}
    active = {}
    used = []
    total_voice = np.zeros(N)
    for idx, line in enumerate(LINES):
        who = line["who"]
        rec = find_recording(lang, line["id"]) if line["kind"] != "hen" else None
        if rec:
            y = load_recording(rec, line["max"])
            sh = np.zeros(len(y))
            used.append(line["id"])
        elif who == "all":
            parts = []
            for j, w in enumerate(("husband", "wife", "stranger")):
                l2 = dict(line, who=w, kind="ohh")
                y, sh = synth_line(l2, 100 + j)
                f0 = VOICES[w]["f0"]
                parts.append(y)
                voices.setdefault(w, np.zeros(N))
                i0 = int(line["start"] * SR)
                voices[w][i0:i0 + len(y)] += y
                shapes.setdefault(w, np.zeros(N))
                shapes[w][i0:i0 + len(sh)] = 0.2
                active.setdefault(w, np.zeros(N, bool))
                active[w][i0:i0 + len(y)] = True
            continue
        else:
            y, sh = synth_line(line, idx * 7 + (0 if lang == "en" else 3))
            y = y / (np.abs(y).max() + 1e-9) * 0.9
        i0 = int(line["start"] * SR)
        L = min(len(y), N - i0)
        voices.setdefault(who, np.zeros(N))
        shapes.setdefault(who, np.zeros(N))
        voices[who][i0:i0 + L] += y[:L]
        shapes[who][i0:i0 + L] = sh[:L]
        active.setdefault(who, np.zeros(N, bool))
        active[who][i0:i0 + L] = True

    # mixing
    vmix = np.zeros(N)
    for w, y in voices.items():
        vmix += y * (0.55 if w == "hen" else 0.8)
    venv = smooth_env(np.abs(vmix), int(0.15 * SR))
    venv = venv / (venv.max() + 1e-9)
    duck = 1 - 0.6 * np.clip(venv * 3, 0, 1)
    music = music_track() * 0.55 * duck
    sfx = sfx_track()
    mix = vmix + music + sfx
    t = np.arange(N) / SR
    mix *= np.minimum(1, (D - t) / 1.5)
    mix = np.tanh(mix / (np.abs(mix).max() + 1e-9) * 1.4) * 0.85
    with wave.open(os.path.join(HERE, f"mix_{lang}.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())

    # lip-sync data at 100 Hz
    lip = {}
    hop = SR // 100
    for w, y in voices.items():
        if w == "hen":
            continue
        e = np.sqrt(smooth_env(y * y, int(0.03 * SR)))[::hop]
        # per-line normalisation so quiet and loud lines both move the mouth
        for line in LINES:
            if line["who"] not in (w, "all"):
                continue
            a = int(line["start"] * 100)
            b = int((line["start"] + line["max"]) * 100)
            seg = e[a:b]
            if len(seg) and seg.max() > 0:
                e[a:b] = seg / seg.max()
        e = np.clip(e * 1.15, 0, 1)
        lip[w] = e.astype(np.float32)
        lip[w + "_shape"] = shapes[w][::hop].astype(np.float32)
        lip[w + "_active"] = active[w][::hop]
    np.savez_compressed(os.path.join(HERE, f"lip_{lang}.npz"), **lip)
    print(f"[{lang}] mix_{lang}.wav written; real recordings used: {used or 'none (placeholder voices)'}")


if __name__ == "__main__":
    for lang in (sys.argv[1:] or ["en", "ar"]):
        build(lang)
