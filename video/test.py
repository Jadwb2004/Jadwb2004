import sys, time
from PIL import Image
import scenes
ts=[float(x) for x in sys.argv[2:]]
ims=[]
t0=time.time()
for t in ts:
    en,ar=scenes.frames(int(t*24))
    ims.append(en if sys.argv[1]=='en' else ar)
print('per frame', (time.time()-t0)/len(ts))
sh=Image.new('RGB',(360*len(ims),640))
for i,im in enumerate(ims): sh.paste(im.resize((360,640)),(i*360,0))
sh.save('/tmp/claude-0/-home-user-Jadwb2004/48562f5d-75ac-55fe-bbc8-821f3a013e0d/scratchpad/sheet_%s.png'%sys.argv[1])
