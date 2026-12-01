"""Renders every frame of both language versions into frame folders (4 processes)."""
import os, sys
from multiprocessing import Pool

OUT = os.environ.get("FRAMES_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_frames"))


def job(i):
    import scenes
    for lang in LANGS:
        scenes.frame(i, lang).save(f"{OUT}/{lang}/{i:05d}.jpg", quality=94, subsampling=0)


LANGS = sys.argv[1:] or ["en", "ar"]
if __name__ == "__main__":
    for l in LANGS:
        os.makedirs(f"{OUT}/{l}", exist_ok=True)
    with Pool(os.cpu_count() or 4) as p:
        from timeline import DUR, FPS
        p.map(job, range(int(DUR * FPS)), chunksize=8)
    print("frames done:", LANGS)
