import os, sys
from multiprocessing import Pool
SP="/tmp/claude-0/-home-user-Jadwb2004/48562f5d-75ac-55fe-bbc8-821f3a013e0d/scratchpad/"
for l in ("en","ar"): os.makedirs(SP+"fr_"+l,exist_ok=True)
def job(i):
    import scenes
    en,ar=scenes.frames(i)
    en.save(SP+"fr_en/%05d.jpg"%i,quality=94,subsampling=0)
    ar.save(SP+"fr_ar/%05d.jpg"%i,quality=94,subsampling=0)
if __name__=="__main__":
    with Pool(4) as p: p.map(job,range(1440),chunksize=8)
    print("done")
