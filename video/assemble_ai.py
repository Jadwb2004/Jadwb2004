"""Assemble AI-generated shots into the finished 30 s vertical video.

    python3 assemble_ai.py en [--clip-audio] [--clips DIR]
    python3 assemble_ai.py ar

Expects ai_clips/s1..s5 (lengths: timeline.SEGMENTS) (any video format/aspect; s1a, s1b... are joined in order).
Adds: 9:16 crop, timing fit, caption boxes, our animated proverb card (scene 6), audio.
"""
import argparse, glob, os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FPS = 24
W, H = 720, 1280
from timeline import SEGMENTS, DUR
SCENE_LEN = [b - a for a, b, _, _ in SEGMENTS[:5]]  # s1..s5 ; s6 (the card) is rendered
CARD_START = SEGMENTS[5][0]


def run(cmd):
    subprocess.run(cmd, check=True)


def probe_dur(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                         capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def has_audio(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()
    return bool(out)


def scene_clips(d, n):
    exts = ("mp4", "mov", "webm", "mkv", "m4v")
    files = [f for f in sorted(glob.glob(os.path.join(d, f"s{n}*"))) if f.rsplit(".", 1)[-1].lower() in exts]
    exact = [f for f in files if os.path.basename(f).rsplit(".", 1)[0] == f"s{n}"]
    parts = [f for f in files if len(os.path.basename(f).rsplit(".", 1)[0]) == len(f"s{n}") + 1]
    return exact[:1] or parts


def build_scene(clips, dur, tmp, n, keep_audio):
    """normalise -> concat -> fit to `dur` seconds. returns (video_path, audio_path|None)"""
    norm = []
    for k, c in enumerate(clips):
        o = os.path.join(tmp, f"n{n}_{k}.mp4")
        a = ["-map", "0:v:0"] + (["-map", "0:a:0", "-c:a", "aac", "-ar", "44100", "-ac", "1"] if has_audio(c) else [])
        if not has_audio(c):
            # add silent audio so concat works
            run(["ffmpeg", "-y", "-v", "error", "-i", c, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
                 "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1",
                 "-map", "0:v:0", "-map", "1:a:0", "-shortest", "-c:v", "libx264", "-crf", "16", "-preset", "fast",
                 "-c:a", "aac", "-ar", "44100", "-ac", "1", o])
        else:
            run(["ffmpeg", "-y", "-v", "error", "-i", c,
                 "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1"] + a +
                ["-c:v", "libx264", "-crf", "16", "-preset", "fast", o])
        norm.append(o)
    lst = os.path.join(tmp, f"l{n}.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in norm)
    cat = os.path.join(tmp, f"c{n}.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", cat])
    L = probe_dur(cat)
    factor = 1.0
    if L < dur:
        factor = max(L / dur, 0.8)  # slow down at most 20 %, then hold the last frame
    vf = f"setpts=PTS/{factor:.5f},tpad=stop_mode=clone:stop_duration={dur},trim=duration={dur},setpts=PTS-STARTPTS"
    af = f"atempo={factor:.5f},apad,atrim=duration={dur}"
    out_v = os.path.join(tmp, f"s{n}.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-i", cat, "-vf", vf, "-af", af, "-c:v", "libx264", "-crf", "16",
         "-preset", "fast", "-c:a", "aac", "-ar", "44100", "-ac", "1", out_v])
    print(f"  s{n}: {len(clips)} clip(s), {L:.1f}s -> {dur}s" + (f" (slowed x{1/factor:.2f})" if factor < 1 else ""))
    return out_v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lang", choices=["en", "ar"])
    ap.add_argument("--clip-audio", action="store_true", help="keep the dialogue/sound from the AI clips")
    ap.add_argument("--clips", default=os.path.join(HERE, "ai_clips"))
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    out = a.out or os.path.join(HERE, f"lebanese_proverb_ai_{a.lang}.mp4")

    import scenes
    from scenes import make_caption, CAPS
    from gfx import clamp, ease_out_back

    missing = [n for n in range(1, 6) if not scene_clips(a.clips, n)]
    if missing:
        sys.exit(f"missing clips for scene(s) {missing} in {a.clips} (expected s1.mp4 ... s5.mp4)")

    tmp = tempfile.mkdtemp(prefix="ai_asm_")
    print("normalising clips…")
    segs = [build_scene(scene_clips(a.clips, n), SCENE_LEN[n - 1], tmp, n, a.clip_audio) for n in range(1, 6)]

    # scene 6: our animated proverb card (already has its caption)
    fdir = os.path.join(tmp, "s6")
    os.makedirs(fdir)
    for i in range(int(CARD_START * FPS), int(DUR * FPS)):
        scenes.frame(i, a.lang).save(os.path.join(fdir, f"{i:05d}.png"), compress_level=1)
    s6 = os.path.join(tmp, "s6.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-start_number", str(int(CARD_START * FPS)), "-i",
         os.path.join(fdir, "%05d.png"), "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-shortest",
         "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100",
         "-ac", "1", s6])
    segs.append(s6)
    lst = os.path.join(tmp, "all.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in segs)
    joined = os.path.join(tmp, "joined.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-crf", "16",
         "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", joined])

    # captions (same animated boxes as the cartoon version) burned in frame by frame
    print("adding captions…")
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", joined, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    capv = os.path.join(tmp, "cap.mp4")
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                            "-pix_fmt", "yuv420p", capv], stdin=subprocess.PIPE)
    i = 0
    small = {}
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        t = i / FPS
        img = Image.frombuffer("RGB", (W, H), buf, "raw", "RGB", 0, 1).copy()
        if t < CARD_START:
            for (s, e, en, ar) in CAPS:
                if s <= t < e:
                    text = ar if a.lang == "ar" else en
                    layer = make_caption(text, a.lang)
                    p = clamp((t - s) / 0.35)
                    sc = (0.8 + 0.2 * ease_out_back(p)) if p < 1 else 1.0
                    key = (text, round(sc, 3))
                    if key not in small:
                        small[key] = layer.resize((int(layer.width * sc / 2), int(layer.height * sc / 2)), Image.LANCZOS)
                    lay = small[key]
                    op = clamp(p * 1.6)
                    m = lay.getchannel("A")
                    if op < 1:
                        m = m.point(lambda v: int(v * op))
                    img.paste(lay, ((W - lay.width) // 2, 7), m)
                    break
        enc.stdin.write(img.tobytes())
        i += 1
    enc.stdin.close()
    enc.wait()
    dec.wait()

    # audio
    if a.clip_audio:
        import build_audio as ba
        mus = ba.music_track() * 0.35
        mp = os.path.join(tmp, "music.wav")
        with wave.open(mp, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(ba.SR)
            w.writeframes((np.clip(mus, -1, 1) * 32767).astype(np.int16).tobytes())
        run(["ffmpeg", "-y", "-v", "error", "-i", capv, "-i", joined, "-i", mp, "-filter_complex",
             "[1:a][2:a]amix=inputs=2:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out])
    else:
        mix = os.path.join(HERE, f"mix_{a.lang}.wav")
        if not os.path.exists(mix):
            run([sys.executable, os.path.join(HERE, "build_audio.py"), a.lang])
        run(["ffmpeg", "-y", "-v", "error", "-i", capv, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
             "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out])
    print("wrote", out)


if __name__ == "__main__":
    main()
